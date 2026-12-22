import json
import subprocess
import time
from urllib.error import URLError
from urllib.request import urlopen

inventory = subprocess.check_output(
    [
        "kubectl",
        "--context",
        "kind-campus-lab",
        "-n",
        "campus",
        "get",
        "pods",
        "-l",
        "app=backend",
        "-o",
        "json",
    ]
)
expected = {
    item["metadata"]["name"]
    for item in json.loads(inventory)["items"]
    if not item["metadata"].get("deletionTimestamp")
}
assert len(expected) == 3, expected
path = "/courses/cloud?week=4"
pods = set()
for _ in range(60):
    try:
        with urlopen("http://127.0.0.1:18084" + path, timeout=3) as response:
            result = json.load(response)
    except (URLError, TimeoutError):
        time.sleep(0.5)
        continue
    assert result["path"] == path, result
    if result["pod"] in expected:
        pods.add(result["pod"])
    if pods == expected:
        break
print("Backends reached via frontend from outside the cluster:", sorted(pods))
assert pods == expected, expected - pods
