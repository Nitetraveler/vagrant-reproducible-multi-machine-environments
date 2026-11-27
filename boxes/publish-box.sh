#!/usr/bin/env bash
set -euo pipefail

MODE="file"

if [[ "${1:-}" == "--http" ]]; then
    MODE="http"
    shift
fi

VERSION="${1:?Usage: publish-box.sh [--http] VERSION [EXTRA_PACKAGES...]}"
shift

EXTRA="$*"

LAB="$(cd "$(dirname "$0")/.." && pwd)"
BOXES="$LAB/boxes"
IMAGE="devops-lab/vagrant-ubuntu:${VERSION}"
BUILD="$BOXES/build-${VERSION}"
BOXFILE="$BOXES/devops-ubuntu2404-docker-${VERSION}.box"

docker build -q \
    -t "$IMAGE" \
    --build-arg BOX_VERSION="$VERSION" \
    --build-arg EXTRA_PACKAGES="$EXTRA" \
    "$LAB/image"

mkdir -p "$BUILD"
chmod 700 "$BUILD"

install -m 600 "$LAB/image/vagrant_lab_key" \
    "$BUILD/vagrant_private_key"

printf '{"provider": "docker"}\n' > "$BUILD/metadata.json"

cat > "$BUILD/Vagrantfile" <<RUBY
Vagrant.configure("2") do |config|
  config.ssh.private_key_path = File.expand_path("../vagrant_private_key", __FILE__)
  config.ssh.insert_key = false
  config.vm.provider "docker" do |d|
    d.image = "$IMAGE"
    d.has_ssh = true
  end
end
RUBY

tar -C "$BUILD" -czf "$BOXFILE" \
    metadata.json Vagrantfile vagrant_private_key

chmod 600 "$BOXFILE"

python3 - "$BOXES" "$MODE" <<'PY'
import hashlib
import json
import re
import sys
from pathlib import Path

boxes = Path(sys.argv[1])
mode = sys.argv[2]

versions = []

for box in boxes.glob("devops-ubuntu2404-docker-*.box"):
    version = re.search(r"docker-(.+)\.box$", box.name).group(1)

    if mode == "http":
        url = f"http://127.0.0.1:8200/{box.name}"
    else:
        url = box.resolve().as_uri()

    versions.append({
        "version": version,
        "providers": [{
            "name": "docker",
            "url": url,
            "checksum_type": "sha256",
            "checksum": hashlib.sha256(box.read_bytes()).hexdigest(),
            "architecture": "amd64",
            "default_architecture": True
        }]
    })

versions.sort(key=lambda v: tuple(map(int, v["version"].split("."))))

catalog = {
    "name": "devops/ubuntu2404-http" if mode == "http"
            else "devops/ubuntu2404",
    "description": "Internal Ubuntu 24.04 base box (docker provider)",
    "versions": versions
}

destination = boxes / (
    "catalog-http.json" if mode == "http" else "catalog.json"
)

destination.write_text(json.dumps(catalog, indent=2) + "\n")

print(f"Published catalog: {destination}")
print("Versions:", ", ".join(v["version"] for v in versions))
PY
