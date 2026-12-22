import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "06-rabbitmq"))
from consumer import calculate, consume


class ConsumerTests(unittest.TestCase):
    def test_routes(self):
        for key, expected in [("add", 9), ("multiply", 18), ("divide", 2)]:
            with self.subTest(operation=key):
                self.assertEqual(calculate(key, {"a": 6, "b": 3}), expected)

    def test_ack_after_success(self):
        channel = Mock()
        method = Mock(delivery_tag=1, routing_key="add")
        consume(channel, method, None, b'{"a": 2, "b": 4, "id": "test"}')
        channel.basic_ack.assert_called_once_with(delivery_tag=1)
        channel.basic_reject.assert_not_called()

    def test_reject_without_requeue(self):
        for body in [
            b"oops",
            b"[]",
            b'{"a": 1, "b": 0, "id": "z"}',
            b'{"a": true, "b": 1}',
            b'{"a": 1, "b": NaN}',
        ]:
            with self.subTest(body=body):
                channel = Mock()
                method = Mock(delivery_tag=2, routing_key="divide")
                consume(channel, method, None, body)
                channel.basic_reject.assert_called_once_with(
                    delivery_tag=2, requeue=False
                )
                channel.basic_ack.assert_not_called()
