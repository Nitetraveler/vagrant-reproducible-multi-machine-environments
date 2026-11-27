# Complete Lab Reproduction Guide

Author: Tariq Hussain

## 1. Prerequisites

- Ubuntu 24.04 LTS
- Vagrant 2.4.3
- Docker Engine with non-root access
- Python 3.12
- Ansible Core 2.17.7
- curl, jq, Git, bsdtar and OpenSSH

Use a dedicated lab instance.

The Docker provider avoids the requirement for nested
virtualization.

## 2. Environment Setup

Clone the repository into the expected workspace:

    git clone https://github.com/Nitetraveler/vagrant-reproducible-multi-machine-environments.git ~/vagrant-lab
    cd ~/vagrant-lab

Install the supporting packages:

    sudo apt-get update
    sudo apt-get install -y python3-venv python3-pip \
        curl jq git libarchive-tools openssh-client

Create the Ansible environment:

    python3 -m venv .venv
    source .venv/bin/activate
    pip install ansible-core==2.17.7

Configure the provider:

    export VAGRANT_DEFAULT_PROVIDER=docker
    export VAGRANT_CHECKPOINT_DISABLE=1

Verify Docker and Vagrant:

    docker info
    vagrant --version
    ansible-playbook --version

## 3. Task 1 - Base Image and Lifecycle

Generate a new lab-specific SSH key pair.

The original private key is intentionally excluded.

    cd ~/vagrant-lab/image
    rm -f vagrant_lab_key.pub
    ssh-keygen -t ed25519 -N '' -f vagrant_lab_key

Build the base image:

    docker build \
        --build-arg BOX_VERSION=1.0.0 \
        -t devops-lab/vagrant-ubuntu:1.0.0 .

Test the first machine:

    cd ~/vagrant-lab/first
    vagrant validate
    vagrant up
    vagrant ssh -c "hostname; whoami; cat /etc/box-release"
    vagrant halt
    vagrant up
    vagrant destroy -f

## 4. Task 2 - Versioned Boxes

    cd ~/vagrant-lab/boxes
    ./publish-box.sh 1.0.0
    vagrant box add "file://$HOME/vagrant-lab/boxes/catalog.json"
    vagrant box list

The publishing script regenerates local box archives,
metadata and checksums.

Do not publish generated archives containing private keys
to a public GitHub repository.

## 5. Task 3 - Provisioned Web Server

    cd ~/vagrant-lab/web
    vagrant validate
    vagrant up
    curl --noproxy '*' http://127.0.0.1:8080/healthz
    curl --noproxy '*' http://127.0.0.1:8080/meta/info.txt

Verify synced content, named provisioners and reboot recovery.

## 6. Task 4 - Shell-Provisioned Cluster

    cd ~/vagrant-lab/cluster
    cp Vagrantfile Vagrantfile.final
    cp Vagrantfile.shell Vagrantfile
    vagrant validate
    vagrant up

Test load balancing:

    for i in $(seq 1 20); do
        curl --noproxy '*' -fs http://127.0.0.1:8090/
    done

Test failover:

    vagrant halt app2
    curl --noproxy '*' -fs http://127.0.0.1:8090/
    vagrant up app2

## 7. Task 5 - Ansible Provisioning

    cd ~/vagrant-lab/cluster
    source ../.venv/bin/activate
    cp Vagrantfile.v2 Vagrantfile
    vagrant provision app1 --provision-with app
    vagrant provision app2 --provision-with app

Repeat provisioning to verify idempotence:

    vagrant provision app1 --provision-with app
    vagrant provision app2 --provision-with app

Expected: changed=0, unreachable=0, failed=0.

Verify both applications run version 2.0.

## 8. Task 6 - YAML-Driven Fleet

    cd ~/vagrant-lab/boxes
    ./publish-box.sh 1.1.0 jq
    vagrant box update --box devops/ubuntu2404

    cd ~/vagrant-lab/fleet
    vagrant up
    vagrant status
    vagrant up scratch
    vagrant destroy -f scratch

Verify version pinning and fleet-events.log.

## 9. Task 7 - Troubleshooting

The repository preserves broken and repaired configurations.

See docs/troubleshooting.md and the task7 evidence logs
for the five diagnostic and recovery drills.

To deploy the repaired configuration:

    cd ~/vagrant-lab/troubleshoot
    cp Vagrantfile.good Vagrantfile
    vagrant validate
    vagrant up
    curl --noproxy '*' http://127.0.0.1:8095/

## 10. Original Validation

Before performing the challenge:

    cd ~/vagrant-lab
    ./check-lab.sh

The original validator expects application version 2.0.

## 11. Challenge - HTTP Box Publishing

    cd ~/vagrant-lab/boxes
    ./publish-box.sh --http 1.2.0 jq nginx

Start the localhost-only catalog server:

    docker run -d --name lab-box-http \
        --user "$(id -u):$(id -g)" \
        --entrypoint nginx \
        --cap-drop ALL \
        --security-opt no-new-privileges:true \
        --sysctl net.ipv4.ip_unprivileged_port_start=0 \
        -p 127.0.0.1:8200:80 \
        -v "$PWD:/srv/boxes:ro" \
        -v "$PWD/catalog-nginx.conf:/etc/nginx/conf.d/default.conf:ro" \
        --tmpfs /var/cache/nginx:uid="$(id -u)",gid="$(id -g)" \
        --tmpfs /var/run:uid="$(id -u)",gid="$(id -g)" \
        nginx:1.27-alpine -g 'daemon off;'

Verify the HTTP catalog:

    curl --noproxy '*' -fs http://127.0.0.1:8200/catalog.json

Install the HTTP box:

    vagrant box add http://127.0.0.1:8200/catalog.json \
        --provider docker --box-version 1.2.0

## 12. Challenge - Rolling Upgrade

    cd ~/vagrant-lab/cluster
    cp Vagrantfile.final Vagrantfile

Start continuous HTTP monitoring in a second terminal:

    cd ~/vagrant-lab/cluster
    for i in $(seq 1 600); do
        curl --noproxy '*' -s --max-time 5 \
            -o /dev/null -w '%{http_code}\n' \
            http://127.0.0.1:8090/
        sleep 0.1
    done > reproduced-status.txt

While monitoring is active, execute:

    ./rolling.sh

Verify both nodes run version 3.0.

Inspect reproduced-status.txt for any non-200 responses.
Ensure monitoring covers the entire upgrade.

The original measured run recorded 210 successful requests,
zero failures and a 26-second upgrade.

## 13. Final Validation

    cd ~/vagrant-lab
    ./check-lab-challenge-aware.sh

Expected: 27 passed, 0 failed.

## 14. Evidence Integrity

On a fresh checkout, before regenerating local artifacts:

    sha256sum -c evidence/SHA256SUMS

Regenerated catalogs and execution logs can legitimately
differ from the original submitted evidence.

## 15. Cleanup

Complete grading and GitHub verification before destroying
the infrastructure.

Destroy Vagrant machines, remove the HTTP catalog container,
remove lab boxes, remove lab images and revoke temporary
GitHub credentials.

Preserve required source code and grading evidence.
