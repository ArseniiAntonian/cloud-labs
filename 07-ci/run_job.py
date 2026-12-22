"""Run one GitLab job's script in the already provisioned GitHub runner."""

import subprocess
import sys
from pathlib import Path

import yaml

job = sys.argv[1]
pipeline = yaml.safe_load(Path(".gitlab-ci.yml").read_text())
for command in pipeline[job]["script"]:
    print("+", command, flush=True)
    subprocess.run(["bash", "-eo", "pipefail", "-c", command], check=True)
