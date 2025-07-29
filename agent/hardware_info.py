from dataclasses import dataclass
from typing import List, Optional
import psutil
from datetime import datetime

@dataclass
class ProcessInfo:
    pid: int
    name: str
    status: str
    cpu_percent: float
    memory_percent: float
    memory_used: int  # in bytes
    create_time: datetime
    username: Optional[str]
    cmdline: List[str]

    def to_mb(self) -> 'ProcessInfoMB':
        return ProcessInfoMB(
            pid=self.pid,
            name=self.name,
            status=self.status,
            cpu_percent=self.cpu_percent,
            memory_percent=self.memory_percent,
            memory_used=round(self.memory_used / (1024*1024), 2),  # Convert to MB
            create_time=self.create_time,
            username=self.username,
            cmdline=self.cmdline
        )

@dataclass
class ProcessInfoMB(ProcessInfo):
    """Same as ProcessInfo but memory values are in MB"""
    pass

@dataclass
class ProcessesSummary:
    total_processes: int
    running: int
    sleeping: int
    stopped: int
    zombie: int
    processes: List[ProcessInfo]


from dataclasses import dataclass

@dataclass
class OSInfo:
    name: str
    version: str
    architecture: str
    computer_name: str


from datetime import datetime
from typing import Dict, List, Optional, Any
import platform
import psutil




@dataclass
class CPUFrequency:
    current: float
    min: float
    max: float


@dataclass
class CPUInfo:
    physical_cores: int
    total_cores: int
    cpu_freq: Optional[CPUFrequency]
    cpu_percent: List[float]


@dataclass
class MemoryInfo:
    total: int
    available: int
    used: int
    free: int
    percent: float

    def to_gb(self) -> 'MemoryInfoGB':
        return MemoryInfoGB(
            total=round(self.total / (1024**3), 2),
            available=round(self.available / (1024**3), 2),
            used=round(self.used / (1024**3), 2),
            free=round(self.free / (1024**3), 2),
            percent=self.percent
        )


@dataclass
class MemoryInfoGB(MemoryInfo):
    """Same as MemoryInfo but values are in GB"""
    pass


@dataclass
class DiskPartition:
    device: str
    mountpoint: str
    filesystem: str
    total: int
    used: int
    free: int
    percent: float

    def to_gb(self) -> 'DiskPartitionGB':
        return DiskPartitionGB(
            device=self.device,
            mountpoint=self.mountpoint,
            filesystem=self.filesystem,
            total=round(self.total / (1024**3), 2),
            used=round(self.used / (1024**3), 2),
            free=round(self.free / (1024**3), 2),
            percent=self.percent
        )


@dataclass
class DiskPartitionGB(DiskPartition):
    """Same as DiskPartition but values are in GB"""
    pass


@dataclass
class NetworkAddress:
    family: str
    address: str
    netmask: Optional[str]
    broadcast: Optional[str]


@dataclass
class NetworkInterface:
    name: str
    addresses: List[NetworkAddress]

# Add to your existing SystemInfo dataclass:
@dataclass
class SystemInfo:
    os_info: OSInfo
    cpu_info: CPUInfo
    memory_info: MemoryInfo
    disk_partitions: List[DiskPartition]
    network_interfaces: List[NetworkInterface]
    boot_time: datetime
    processes: ProcessesSummary


# Add to your HardwareInfo class:
class HardwareInfo:
    @staticmethod
    def _get_processes_info() -> ProcessesSummary:
        processes_list = []
        status_count = {'running': 0, 'sleeping': 0, 'stopped': 0, 'zombie': 0}
        
        for proc in psutil.process_iter(['pid', 'name', 'status', 'cpu_percent', 
                                       'memory_percent', 'memory_info', 'create_time',
                                       'username', 'cmdline']):
            try:
                # Get process info
                proc_info = proc.info
                # Update status count
                status = proc_info['status'].lower()
                if status in status_count:
                    status_count[status] += 1
                
                # Create ProcessInfo object
                process = ProcessInfo(
                    pid=proc_info['pid'],
                    name=proc_info['name'],
                    status=proc_info['status'],
                    cpu_percent=proc.cpu_percent() or 0.0,
                    memory_percent=proc_info['memory_percent'] or 0.0,
                    memory_used=proc.memory_info().rss,  # Resident Set Size
                    create_time=datetime.fromtimestamp(proc_info['create_time']) if proc_info['create_time'] else datetime.now(),
                    username=proc_info['username'],
                    cmdline=proc_info['cmdline'] if proc_info['cmdline'] else []
                )
                processes_list.append(process)
                
            except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                continue
            
        # Sort processes by memory usage (descending)
        processes_list.sort(key=lambda x: x.memory_percent, reverse=True)
        
        return ProcessesSummary(
            total_processes=len(processes_list),
            running=status_count['running'],
            sleeping=status_count['sleeping'],
            stopped=status_count['stopped'],
            zombie=status_count['zombie'],
            processes=processes_list
        )

    @staticmethod
    def get_system_info() -> SystemInfo:
        return SystemInfo(
            os_info=HardwareInfo._get_os_info(),
            cpu_info=HardwareInfo._get_cpu_info(),
            memory_info=HardwareInfo._get_memory_info(),
            disk_partitions=HardwareInfo._get_disk_info(),
            network_interfaces=HardwareInfo._get_network_info(),
            boot_time=HardwareInfo._get_boot_time(),
            processes=HardwareInfo._get_processes_info()
        )

    @staticmethod
    def _get_os_info() -> OSInfo:
        return OSInfo(
            name=platform.system(),
            version=platform.release(),
            architecture=platform.machine(),
            computer_name=platform.node()
        )

    @staticmethod
    def _get_cpu_info() -> CPUInfo:
        cpu_freq = psutil.cpu_freq()
        return CPUInfo(
            physical_cores=psutil.cpu_count(logical=False),
            total_cores=psutil.cpu_count(logical=True),
            cpu_freq=CPUFrequency(
                current=cpu_freq.current,
                min=cpu_freq.min,
                max=cpu_freq.max
            ) if cpu_freq else None,
            cpu_percent=psutil.cpu_percent(interval=1, percpu=True)
        )

    @staticmethod
    def _get_memory_info() -> MemoryInfo:
        mem = psutil.virtual_memory()
        return MemoryInfo(
            total=mem.total,
            available=mem.available,
            used=mem.used,
            free=mem.free,
            percent=mem.percent
        )

    @staticmethod
    def _get_disk_info() -> List[DiskPartition]:
        partitions = []
        for part in psutil.disk_partitions():
            try:
                usage = psutil.disk_usage(part.mountpoint)
                partitions.append(DiskPartition(
                    device=part.device,
                    mountpoint=part.mountpoint,
                    filesystem=part.fstype,
                    total=usage.total,
                    used=usage.used,
                    free=usage.free,
                    percent=usage.percent
                ))
            except Exception:
                continue
        return partitions

    @staticmethod
    def _get_network_info() -> List[NetworkInterface]:
        interfaces = []
        for name, addrs in psutil.net_if_addrs().items():
            addresses = []
            for addr in addrs:
                addresses.append(NetworkAddress(
                    family=addr.family.name,
                    address=addr.address,
                    netmask=addr.netmask,
                    broadcast=addr.broadcast
                ))
            interfaces.append(NetworkInterface(name=name, addresses=addresses))
        return interfaces

    @staticmethod
    def _get_boot_time() -> datetime:
        return datetime.fromtimestamp(psutil.boot_time())

    @staticmethod
    def get_top_processes(limit: int = 10, sort_by: str = 'memory') -> List[ProcessInfo]:
        """
        Get top processes sorted by memory or CPU usage
        
        Args:
            limit: Number of processes to return
            sort_by: 'memory' or 'cpu'
        """
        processes = HardwareInfo._get_processes_info().processes
        if sort_by == 'cpu':
            processes.sort(key=lambda x: x.cpu_percent, reverse=True)
        return processes[:limit]

    def get_cpu_usage(self, duration=1.0):
        """
        Get CPU usage averaged over the specified duration
        """
        cpu_percentages = []
        samples = int(duration * 2)  # Take 2 samples per second
        for _ in range(samples):
            cpu_percentages.append(psutil.cpu_percent(interval=0.5))
        return sum(cpu_percentages) / len(cpu_percentages)

# Usage example:
if __name__ == "__main__":
    # Get all system info including processes
    system_info = HardwareInfo.get_system_info()
    
    # Print memory information in GB
    memory_gb = system_info.memory_info.to_gb()
    print(f"Memory Total: {memory_gb.total} GB")
    print(f"Memory Used: {memory_gb.used} GB")
    
    # Print disk information in GB
    for partition in system_info.disk_partitions:
        part_gb = partition.to_gb()
        print(f"\nDisk {part_gb.device}:")
        print(f"Total: {part_gb.total} GB")
        print(f"Used: {part_gb.used} GB")
        print(f"Free: {part_gb.free} GB")

    # Print processes summary
    proc_summary = system_info.processes
    print(f"\nProcess Summary:")
    print(f"Total Processes: {proc_summary.total_processes}")
    print(f"Running: {proc_summary.running}")
    print(f"Sleeping: {proc_summary.sleeping}")
    print(f"Stopped: {proc_summary.stopped}")
    print(f"Zombie: {proc_summary.zombie}")
    
    # Print top 10 processes by memory usage
    print("\nTop 10 Processes by Memory Usage:")
    for proc in proc_summary.processes[:10]:
        proc_mb = proc.to_mb()
        print(f"\nPID: {proc_mb.pid}")
        print(f"Name: {proc_mb.name}")
        print(f"Memory: {proc_mb.memory_used:.1f} MB ({proc_mb.memory_percent:.1f}%)")
        print(f"CPU: {proc_mb.cpu_percent:.1f}%")
        print(f"Status: {proc_mb.status}")
        print(f"User: {proc_mb.username}")
        
    # Get top CPU consuming processes
    print("\nTop 5 CPU-consuming processes:")
    top_cpu = HardwareInfo.get_top_processes(limit=5, sort_by='cpu')
    for proc in top_cpu:
        print(f"{proc.name}: {proc.cpu_percent:.1f}% CPU")