import threading
import time
from datetime import datetime

import win32evtlog
from rx import create

from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional

@dataclass
class EventData:
    wks:str
    category: str
    sid: Optional[str] = None
    event_id: int = 0
    time_generated: str = "Unknown"
    source_name: str = ""
    event_type: int = 0
    message: List[str] = None
    event_category: int = 0
    event_record_number: int = 0
    record: int = 0
    user: str = "Unknown"
    path: str = "Unknown"
    operation: str = "Unknown"

    def __post_init__(self):
        if self.message is None:
            self.message = []

    def __str__(self):
        return (f"EventData(category={self.category}, sid={self.sid}, event_id={self.event_id}, "
                f"time_generated={self.time_generated}, source_name={self.source_name}, "
                f"event_type={self.event_type}, message={self.message}, "
                f"event_category={self.event_category}, event_record_number={self.event_record_number}, "
                f"record={self.record}, user={self.user}, path={self.path}, operation={self.operation})")

    def __repr__(self):
        return (f"EventData(category={self.category}, sid={self.sid}, event_id={self.event_id}, "
                f"time_generated={self.time_generated}, source_name={self.source_name}, "
                f"event_type={self.event_type}, message={self.message}, "
                f"event_category={self.event_category}, event_record_number={self.event_record_number}, "
                f"record={self.record}, user={self.user}, path={self.path}, operation={self.operation})")


class EventReader:
    event_log_summary = {
        "Logon/Logoff": {
            4624: "Successful logon",
            4625: "Failed logon attempt",
            4634: "Logoff",
            4648: "Logon with explicit credentials",
            4672: "Admin or special privilege logon"
        },
        "File/Object Access": {
            4656: "Handle requested to an object",
            4663: "Object (file/folder) accessed",
            4660: "Object deleted",
            4670: "Permissions on object changed"
        },
        "User Accounts": {
            4720: "User account created",
            4722: "User account enabled",
            4723: "Password change attempted",
            4724: "Password reset by admin",
            4725: "User account disabled",
            4726: "User account deleted"
        },
        "Privilege Use": {
            4673: "Privileged service was called",
            4674: "Privilege used to access object"
        },
        "Policy/System Changes": {
            4719: "System audit policy changed",
            4902: "Audit policy changed (per category)",
            1102: "Security log cleared"
        },
        "Process Creation": {
            4688: "A new process was created"
        },
        "PowerShell Scripts": {
            4103: "PowerShell module logging",
            4104: "PowerShell script block execution"
        },
        "Network Access": {
            5140: "Shared object accessed (e.g., over SMB)",
            5145: "Network file share accessed"
        }
    }

    @staticmethod
    def get_standard_logs():
        return [
            "System",
            "Application",
            "Security",
            "Setup",
            "ForwardedEvents"
        ]

    def read_windows_events(self, log_type="System"):
        handle = win32evtlog.OpenEventLog(None, log_type)
        total_records = win32evtlog.GetNumberOfEventLogRecords(handle)
        print(f"Total records in {log_type} log: {total_records}")
        events = []
        flags = win32evtlog.EVENTLOG_SEQUENTIAL_READ | win32evtlog.EVENTLOG_BACKWARDS_READ

        try:
            while True:
                events_batch = win32evtlog.ReadEventLog(handle, flags, 0)
                if not events_batch:
                    break

                for event in events_batch:
                    # Filter events based on the event_log_summary dictionary
                    for category, event_ids in self.event_log_summary.items():
                        #if event.EventID in event_ids.keys():
                            event_dict = {
                                'Category': category,
                                'EventID': event.EventID,
                                'TimeGenerated': event.TimeGenerated.Format(),
                                'SourceName': event.SourceName,
                                'EventType': event.EventType,
                                'EventCategory': event.EventCategory,
                                'Message': event.StringInserts
                            }




                            events.append(event_dict)
                            break  # Exit inner loop once matching EventID is found

            return events

        except win32evtlog.error as e:
            print(f"Error reading event log: {e}")
            return []
        finally:
            win32evtlog.CloseEventLog(handle)

    @staticmethod
    def poll_events(log_name="System", polling_interval=1):
        """
        Custom observable for polling Windows event logs reactively.
        """
        stop_polling = threading.Event()

        def observable_poll(observer, _):
            handle = win32evtlog.OpenEventLog(None, log_name)
            flags = win32evtlog.EVENTLOG_BACKWARDS_READ | win32evtlog.EVENTLOG_SEQUENTIAL_READ

            try:
                while not stop_polling.is_set():
                    events = win32evtlog.ReadEventLog(handle, flags, 0)
                    if events:

                        for event in events:
                            # Add events to the stream only if they are in the event_log_summary dictionary
                            for category, event_ids in EventReader.event_log_summary.items():
                                if event.EventID in event_ids.keys():


                                    event_data = EventData(
                                        wks=event.ComputerName,
                                        category=category,
                                        sid=getattr(event, 'Sid', None),
                                        event_id=event.EventID,
                                        time_generated=event.TimeGenerated.strftime('%Y/%m/%d %H:%M:%S') if event.TimeGenerated else "Unknown",
                                        source_name=event.SourceName,
                                        event_type=event.EventType,
                                        message=event.StringInserts if event.StringInserts else [],
                                        event_category=event.EventCategory,
                                        event_record_number=event.RecordNumber,
                                        record=event.RecordNumber,
                                        user=str(event.Sid),
                                        path=event.StringInserts[5] if event.StringInserts and len(event.StringInserts) > 5 else "Unknown",
                                        operation=event.StringInserts[3] if event.StringInserts and len(event.StringInserts) > 3 else "Unknown"
                                    )
                                    # Emit the event
                                    observer.on_next(event_data)
                                    break  # Exit inner loop once matching EventID is found
                    stop_polling.wait(polling_interval)  # Poll with interrupt handling


            except Exception as e:
                print(f"Exception occurred during event polling: {str(e)}")

                observer.on_error(e)
            finally:
                win32evtlog.CloseEventLog(handle)
                observer.on_completed()

        return create(observable_poll)



## Class for each log object
class InsertionStrings:

  __logon_type_description = {
    '2':	"2 - Interactive (Authentication performed normally, user/password entered at system screen by keyboard.)",
    '3':	"3 - Network (A user or computer connected to this computer over the local network, like shared folder or printer)",
    '4':	"4 - Batch (Scheduled task)",
    '5':	"5 - Service (Service startup)",
    '7':	"7 - Unlock (Computer was previously locked and now was unlocked Ctrl+Alt+Del)",
    '8':	"8 - NetworkCleartext (This logon type indicates a network logon like logon type 3 but where the password was sent over the network in the clear text)",
    '9':	"9 - NewCredentials (If you use the RunAs command to start a program under a different user account)",
    '10': "10 - RemoteInteractive (Terminal Services, Remote Desktop or Remote Assistance)",
    '11': "11 - CachedInteractive (If your computer is part of a domain, windows cached the credentials in case you attempt to logon when you are not connected to the organization’s network)",
  }

  def __init__ (self, subject_security_id, subject_account_name, subject_account_domain, logon_type, logon_account_name, logon_account_domain, process_information_name, network_workstation_name, network_address_origin, network_port):
    self.subject_security_id = subject_security_id
    self.subject_account_name =  subject_account_name
    self.subject_account_domain = subject_account_domain
    self.logon_type = self.__logon_type_description[logon_type] if (logon_type in self.__logon_type_description) else logon_type
    self.logon_account_name = logon_account_name
    self.logon_account_domain = logon_account_domain
    self.process_information_name = process_information_name
    self.network_workstation_name = network_workstation_name
    self.network_address_origin = network_address_origin
    self.network_port = network_port

  def __repr__(self):
    return ("\n{{"
            "\n  Security ID: {0}"
            "\n  Account Name: {1}"
            "\n  Account Domain: {2}"
            "\n  Logon Type: {3}"
            "\n  Logon Acc Name: {4}"
            "\n  Logon Domain: {5}"
            "\n  Process Name: {6}"
            "\n  Source Workstation Name: {7}"
            "\n  Source Network Address: {8}"
            "\n  Source Port: {9}"
            "\n}}").format(self.subject_security_id,
                        self.subject_account_name,
                        self.subject_account_domain,
                        self.logon_type,
                        self.logon_account_name,
                        self.logon_account_domain,
                        self.process_information_name,
                        self.network_workstation_name,
                        self.network_address_origin,
                        self.network_port)