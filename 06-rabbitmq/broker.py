import os

import pika

OPERATIONS = ("add", "multiply", "divide")


def open_channel():
    connection = pika.BlockingConnection(
        pika.ConnectionParameters(
            host=os.environ["BROKER_HOST"],
            credentials=pika.PlainCredentials("campus", os.environ["BROKER_PASSWORD"]),
            connection_attempts=10,
            retry_delay=2,
        )
    )
    channel = connection.channel()
    channel.exchange_declare(exchange="calc", exchange_type="direct", durable=True)
    channel.exchange_declare(exchange="errors", exchange_type="direct", durable=True)
    channel.queue_declare(queue="calc.dlq", durable=True)
    channel.queue_bind(queue="calc.dlq", exchange="errors", routing_key="failed")
    for operation in OPERATIONS:
        queue = f"calc.{operation}"
        channel.queue_declare(
            queue=queue,
            durable=True,
            arguments={
                "x-dead-letter-exchange": "errors",
                "x-dead-letter-routing-key": "failed",
            },
        )
        channel.queue_bind(queue=queue, exchange="calc", routing_key=operation)
    return connection, channel
