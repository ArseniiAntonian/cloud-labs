import json
import socket
import sys
import unittest
from pathlib import Path
from threading import Thread
from urllib.request import urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "04-kubernetes/backend"))
from app import Handler, ThreadingHTTPServer


class BackendTest(unittest.TestCase):
    def test_forwarded_path(self):
        with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
            worker = Thread(target=server.serve_forever)
            worker.start()
            try:
                path = "/labs?week=4"
                with urlopen(
                    f"http://127.0.0.1:{server.server_port}{path}", timeout=3
                ) as reply:
                    self.assertEqual(
                        json.load(reply), {"path": path, "pod": socket.gethostname()}
                    )
            finally:
                server.shutdown()
                worker.join()
