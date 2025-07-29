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
