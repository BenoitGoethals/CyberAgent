class RabbitServerService:

    def __init__(self, rabbitmq_client):
        self.rabbitmq_client = rabbitmq_client

    def get_server_info(self):
        """Fetches RabbitMQ server information."""
        return self.rabbitmq_client.get_server_info()

    def get_queues(self):
        """Fetches all queues from the RabbitMQ server."""
        return self.rabbitmq_client.get_queues()

    def get_exchanges(self):
        """Fetches all exchanges from the RabbitMQ server."""
        return self.rabbitmq_client.get_exchanges()