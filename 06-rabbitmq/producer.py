import json
from itertools import cycle
from uuid import uuid4

import pika
from broker import open_channel

cases = [("add", 12, 3), ("multiply", 7, 6), ("divide", 18, 3), ("divide", 9, 0)]


def main():
    connection, channel = open_channel()
    channel.confirm_delivery()
    for operation, a, b in cycle(cases):
        job = {"id": uuid4().hex, "a": a, "b": b}
        channel.basic_publish(
            exchange="calc",
            routing_key=operation,
            body=json.dumps(job),
            properties=pika.BasicProperties(
                delivery_mode=2, content_type="application/json"
            ),
            mandatory=True,
        )
        print("published", operation, job)
        connection.sleep(2)


if __name__ == "__main__":
    main()
