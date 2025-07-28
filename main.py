# This is a sample Python script.
import multiprocessing
import time

from event_reader import EventReader, EventData
from gpo_audit import GPOAudit
from hardware_info import HardwareInfo
from log_collector import LogCollector
from rabbitService import RabbitService


# Press Shift+F10 to execute it or replace it with your code.
# Press Double Shift to search everywhere for classes, files, tool windows, actions, and settings.

rabbit = RabbitService()
rabbit.setup_connection()

def read_events():

    ev = EventReader()
    # print(ev.read_windows_events("Security"))
    # Get standard logs
    logs = ev.get_standard_logs()
    # Subscribe to the 'System' log
    #  for log in logs:
    observable = ev.poll_events(log_name='Security', polling_interval=5)

    def on_next(event:EventData):

        print(f"Received event: {event}")
        with open(r"C:\temp\service-log.txt", "a") as f:
            f.write(f"Event: {event}\n")
        with open(r"C:\temp\service-log2.txt", "a") as f:
            f.write(f"Event: {event}\n")
        with open(r"C:\temp\service-log3.txt", "a") as f:
            f.write(f"Event: {event}\n")
        rabbit.send_event(event)

    def on_error(error):
        print(f"Error: {error}")

    def on_completed():
        print("Completed!")

    # Subscribe with observer functions
    subscription = observable.subscribe(
        on_next=on_next,
        on_error=on_error,
        on_completed=on_completed
    )
    console_input = input("Press Enter to stop polling events...\n")
    # Keep the script running to observe events


# Press the green button in the gutter to run the script.
def read_logs():
   loger= LogCollector("C:/temp/logs.txt")
   loger.log_paths = ["C:/temp/service-log.txt","C:/temp/service-log2.txt","C:/temp/service-log3.txt"]
   while True:
       time.sleep(1)
       logs = loger.collect_logs()
       if logs:
           for log in logs:
               rabbit.send_log(log)



def read_hardware_info():
    # This function will run indefinitely, collecting hardware info every 5 seconds
    while True:
        info = HardwareInfo.get_system_info()
        print(f"Hardware Info: {info}")
        with open(r"C:\temp\hardware-info.txt", "w") as f:
            f.write(str(info))
        rabbit.send_device_info(info)


def main():


    # Create separate processes for each function
    events_process = multiprocessing.Process(target=read_events)
    logs_process = multiprocessing.Process(target=read_logs)
    hardware_info_process = multiprocessing.Process(target=read_hardware_info)
    # Start both processes
    events_process.start()
    logs_process.start()
    hardware_info_process.start()
    # Optionally: Wait for both to finish
    events_process.join()
    logs_process.join()
    hardware_info_process.join()


if __name__ == '__main__':


    """
        gpo = GPOAudit
        if not GPOAudit.is_admin():
            print("❌ You must run this script as Administrator.")
        else:
            GPOAudit.enable_all_audit_subcategories()
            GPOAudit.enable_commandline_tracking()
            GPOAudit.enable_powershell_logging()
            GPOAudit.enable_object_access_auditing()
            GPOAudit.add_file_audit("C:\\Windows\\System32\\winevt\\Logs")
            GPOAudit.add_file_audit("C:\\temp\\log")
    
            print("\n🎉 Maximal audit & logging configuration applied.")
    
        # List all available logs
    """

    main()

# See PyCharm help at https://www.jetbrains.com/help/pycharm/
