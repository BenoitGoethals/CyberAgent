import win32serviceutil
import win32service
import win32event
import servicemanager
import time

class AgentService(win32serviceutil.ServiceFramework):
    _svc_name_ = "CyberAgentService"
    _svc_display_name_ = "CyberAgentService Python Windows Service"
    _svc_description_ = "A Python service that runs continuously and logs its status."
    _svc_type_ = win32service.SERVICE_AUTO_START


    def __init__(self, args):
        win32serviceutil.ServiceFramework.__init__(self, args)
        self.hWaitStop = win32event.CreateEvent(None, 0, 0, None)
        self.running = True

    def SvcStop(self):
        self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING)
        self.running = False
        win32event.SetEvent(self.hWaitStop)

    def SvcDoRun(self):
        servicemanager.LogMsg(
            servicemanager.EVENTLOG_INFORMATION_TYPE,
            servicemanager.PYS_SERVICE_STARTED,
            (self._svc_name_, "")
        )
        self.main()

    def main(self):
        """Main method that runs the service logic."""
        servicemanager.LogInfoMsg("CyberAgentService is starting...")
        with open(r"C:\temp\service-log.txt", "a") as f:
            f.write("Service started successfully.\n")
        try:
            while self.running:
                time.sleep(5)
                with open(r"C:\temp\service-log.txt", "a") as f:
                    f.write("Service is running...\n")
        except Exception as e:
            with open(r"C:\temp\service-error.txt", "a") as f:
                f.write(f"Error: {e}\n")
            raise


if __name__ == '__main__':
    win32serviceutil.HandleCommandLine(AgentService)