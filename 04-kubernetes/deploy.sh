#!/bin/sh
set -eu
cd "$(dirname "$0")"
name=campus-lab
if ! kind get clusters | grep -Fxq "$name"; then
    kind create cluster --name "$name" --config kind.yaml --wait 120s
fi
archive=$(mktemp)
trap 'rm -f "$archive"' EXIT
docker buildx build --provenance=false -t campus-backend:lab \
    --output "type=docker,dest=$archive" backend
kind load image-archive "$archive" --name "$name"
kube() { kubectl --context kind-campus-lab "$@"; }
kube create namespace campus --dry-run=client -o yaml | kube apply -f -
existing=$(kube -n campus get deployment backend frontend --ignore-not-found -o name)
kube -n campus apply -f manifests/
for deployment in $existing; do
    kube -n campus rollout restart "$deployment"
done
kube -n campus rollout status deployment/backend --timeout=150s
kube -n campus rollout status deployment/frontend --timeout=150s
kube -n campus get pods,services -o wide
python3 test.py
