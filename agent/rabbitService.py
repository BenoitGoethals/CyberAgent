import pickle

import pika

from event_reader import EventData
from hardware_info import SystemInfo, HardwareInfo


class RabbitService:


    def setup_connection(self):
        """
        Sets up the connection to RabbitMQ.
        This method should be implemented to establish a connection to RabbitMQ.
        """
        # Here you would implement the logic to set up the connection to RabbitMQ.
        # For example, using pika library:
        self.connection = pika.BlockingConnection(pika.ConnectionParameters('192.168.0.30', 5672, '/', pika.PlainCredentials('admin', 'ranger14')))
        self.channel = self.connection.channel()
        self.channel.queue_declare(queue='events_queue', durable=True)
        self.channel.queue_declare(queue='logs_queue', durable=True)
        self.channel.queue_declare(queue='device_info_queue', durable=True)
        print("Connection to RabbitMQ established.")

    def send_log(self, log_message: str):
        """
        Sends a log message to RabbitMQ.
        :param log_message: The log message to send.
        """
        log_message = HardwareInfo.get_system_info().os_info.computer_name + " " + log_message
        serialized_message = pickle.dumps(log_message)
        self.channel.basic_publish(exchange='', routing_key='logs_queue', body=serialized_message)
        print(f"Log message sent: {log_message}")

    def send_device_info(self, device_info: SystemInfo):
        """
        Sends device information to RabbitMQ.
        :param device_info: A dictionary containing device information.
        """
        serialized_info = pickle.dumps(device_info)
        self.channel.basic_publish(exchange='', routing_key='device_info_queue', body=serialized_info)
        print(f"Device info sent: {device_info}")

    def send_event(self, message: EventData):
        """
        Sends an event to RabbitMQ.
        :param message: The event data to send.
        """
        serialized_event = pickle.dumps(message)
        self.channel.basic_publish(exchange='', routing_key='events_queue', body=serialized_event)
        print(f"Message sent: {message}")

    def close_connection(self):
        self.connection.close()