#!/bin/sh
set -eu
cd "$(dirname "$0")"
name=campus-lab
if ! kind get clusters | grep -Fxq "$name"; then
    kind create cluster --name "$name" --config kind.yaml --wait 120s
fi
docker build -t campus-backend:lab backend
docker pull nginx:alpine
kind load docker-image campus-backend:lab nginx:alpine --name "$name"
kube() { kubectl --context kind-campus-lab "$@"; }
kube create namespace campus --dry-run=client -o yaml | kube apply -f -
kube -n campus apply -f manifests/
kube -n campus rollout restart deployment/backend deployment/frontend
kube -n campus rollout status deployment/backend --timeout=150s
kube -n campus rollout status deployment/frontend --timeout=150s
kube -n campus get pods,services -o wide
python3 test.py
