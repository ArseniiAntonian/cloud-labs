import json
import math
import operator

from broker import OPERATIONS, open_channel

FUNCTIONS = {"add": operator.add, "multiply": operator.mul, "divide": operator.truediv}


def calculate(operation, job):
    a, b = job["a"], job["b"]
    if not all(
        type(value) in (float, int) and math.isfinite(value) for value in (a, b)
    ):
        raise ValueError("Expected finite numbers")
    result = FUNCTIONS[operation](a, b)
    if not math.isfinite(result):
        raise ValueError("Non-finite result")
    return result


def consume(channel, method, properties, body):
    operation = method.routing_key
    try:
        job = json.loads(body)
        result = calculate(operation, job)
        print(f"success {operation} result={result} id={job['id']}")
    except (ArithmeticError, KeyError, ValueError, TypeError) as error:
        print(f"rejected {operation} reason={error}")
        channel.basic_reject(delivery_tag=method.delivery_tag, requeue=False)
    else:
        channel.basic_ack(delivery_tag=method.delivery_tag)


if __name__ == "__main__":
    connection, channel = open_channel()
    channel.basic_qos(prefetch_count=1)
    for operation in OPERATIONS:
        channel.basic_consume(queue=f"calc.{operation}", on_message_callback=consume)
    channel.start_consuming()
