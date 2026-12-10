#!/usr/bin/env python3
"""Run each architecture with fresh Ansible facts against a disposable container."""
import argparse
import json
from pathlib import Path
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument("container")
args = parser.parse_args()
scenarios = [
    {"fixture_machine": "aarch64", "fixture_expected": "ARM64"},
    {"fixture_machine": "arm64", "fixture_expected": "ARM64"},
    {"fixture_machine": "x86_64", "fixture_expected": "AMD64"},
    {"fixture_machine": "unsupported", "fixture_failure": True},
    {"fixture_machine": "unsupported", "audit_pkg_arch_name": "ARM64", "fixture_expected": "ARM64"},
    {"fixture_machine": "unsupported", "fixture_method": "copy"},
]
for scenario in scenarios:
    print("SCENARIO", json.dumps(scenario), flush=True)
    command = ["ansible-playbook", "-i", args.container + ",", "-c", "containers.podman.podman",
               "-e", "ansible_python_interpreter=/usr/bin/python", "-e", json.dumps(scenario),
               str(Path(__file__).with_name("scenario.yml"))]
    result = subprocess.run(command, check=False)
    if result.returncode:
        raise SystemExit(result.returncode)
print("All six architecture scenarios passed.")
