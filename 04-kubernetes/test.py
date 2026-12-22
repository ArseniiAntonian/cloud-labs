import json
from urllib.request import urlopen

path = "/courses/cloud?week=4"
pods = set()
for _ in range(60):
    with urlopen("http://127.0.0.1:18084" + path, timeout=5) as response:
        result = json.load(response)
    assert result["path"] == path, result
    pods.add(result["pod"])
    if len(pods) == 3:
        break
print("Backends reached via frontend from outside the cluster:", sorted(pods))
assert len(pods) == 3, pods
