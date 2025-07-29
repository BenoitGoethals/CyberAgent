import pickle
from typing import List, Any

import pika

from hardware_model import SystemInfo
from models import EventData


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

    def setup_connection(self) -> None:
        """Sets up the connection to RabbitMQ."""
        credentials = pika.PlainCredentials(self.USERNAME, self.PASSWORD)
        parameters = pika.ConnectionParameters(
            host=self.HOST,
            port=self.PORT,
            credentials=credentials
        )
        self.connection = pika.BlockingConnection(parameters)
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
        """Fetch event data from the events queue."""
        return self._get_messages(self.QUEUE_EVENTS)

    def get_hardware_info(self) -> List[SystemInfo]:
        """Fetch hardware info from the device info queue."""
        ret = self._get_messages(self.QUEUE_DEVICE_INFO)
        print(ret)
        return ret

    def _get_messages(self, queue_name: str) -> List[Any]:
        """
        Fetches all messages from the specified RabbitMQ queue.

        Args:
            queue_name: The name of the queue to fetch messages from

        Returns:
            List of deserialized messages
        """
        messages = []
        
        try:
            while True:
                method_frame, header_frame, body = self.channel.basic_get(
                    queue=queue_name,
                    auto_ack=False
                )
                
                if method_frame is None:
                    # No more messages in the queue
                    break

                try:
                    # Deserialize the message body using pickle
                    deserialized_data = pickle.loads(body)
                    messages.append(deserialized_data)
                    
                    # Acknowledge the message
                    self.channel.basic_ack(method_frame.delivery_tag)
                except Exception as e:
                    # Reject the message if we can't process it
                    self.channel.basic_reject(method_frame.delivery_tag, requeue=False)
                    print(f"Error processing message: {e}")

        except Exception as e:
            print(f"Error while getting messages: {e}")

        return messages

    def close(self):
        """Close the connection."""
        if self.connection and not self.connection.is_closed:
            self.connection.close()


if __name__ == "__main__":
    # Example usage
    rabbit_server_service = RabbitServerService()
    rabbit_server_service.setup_connection()
    
    try:
        logs = rabbit_server_service.get_logs()
        print(f"Logs: {logs}")
        
        # Uncomment to test other queues
        events = rabbit_server_service.get_event_data()
        print(f"Events: {events}")
        
        hardware_info = rabbit_server_service.get_hardware_info()
        print(f"Hardware info: {hardware_info}")
    finally:
        rabbit_server_service.close()