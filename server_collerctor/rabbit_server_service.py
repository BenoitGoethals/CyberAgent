import pika

from typing import List, Any
from agent.event_reader import EventData


class RabbitServerService:
    # Class-level constants for configuration
    HOST = '192.168.0.30'
    PORT = 5672
    USERNAME = 'admin'
    PASSWORD = 'ranger14'
    QUEUE_EVENTS = 'events_queue'
    QUEUE_LOGS = 'logs_queue'
    QUEUE_DEVICE_INFO = 'device_info_queue'

    def __init__(self):
        self.connection = None
        self.channel = None
        self.setup_connection()

    def setup_connection(self) -> None:
        """Sets up the connection to RabbitMQ."""
        credentials = pika.PlainCredentials(self.USERNAME, self.PASSWORD)
        params = pika.ConnectionParameters(self.HOST, self.PORT, '/', credentials)
        self.connection = pika.BlockingConnection(params)
        self.channel = self.connection.channel()
        self._declare_queues()
        print("Connection to RabbitMQ established.")

    def _declare_queues(self) -> None:
        """Declare required queues if not already present."""
        for queue in (self.QUEUE_EVENTS, self.QUEUE_LOGS, self.QUEUE_DEVICE_INFO):
            self.channel.queue_declare(queue=queue, durable=True)

    def get_logs(self) -> List[Any]:
        """Fetch logs from the logs queue."""
        return self._get_messages(self.QUEUE_LOGS)

    def get_event_data(self) -> List[EventData]:
        """Fetch event data from the events queue, deserialize, and return EventData objects."""
        raw_messages = self._get_messages(self.QUEUE_EVENTS)
        return raw_messages

    def get_hardware_info(self) -> List[Any]:
        """Fetch hardware info from the device info queue."""
        return self._get_messages(self.QUEUE_DEVICE_INFO)

    def _get_messages(self, queue_name: str) -> List[Any]:
        """Fetches all messages from the specified RabbitMQ queue."""
        messages = []
        while True:
            method_frame, properties, body = self.channel.basic_get(queue_name, auto_ack=True)
            if method_frame is None:
                break
            messages.append(body)
        return messages




if __name__ == "__main__":
    rabbit_server_service = RabbitServerService()
    print(rabbit_server_service.get_logs())
    # Replace 'your_deserialize_fn' with actual deserialization function in your code
    print(rabbit_server_service.get_event_data())
    print(rabbit_server_service.get_hardware_info())
