from dataclasses import dataclass
from typing import Optional, List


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