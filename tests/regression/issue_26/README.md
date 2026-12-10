# Audit architecture regression

On a controller with Ansible and the Podman connection plugin, run:

```sh
python3 tests/regression/issue_26/run.py "$CONTAINER"
```

Use a disposable EL7 container. The test executes the actual audit setup task file, including checksum-checked file transfers, with injected machine facts. It covers both ARM64 spellings, x86_64, unsupported architectures, an explicit override, and copying on an unsupported architecture. Each case uses a fresh Ansible process so facts cannot leak between scenarios. The original role fails the first aarch64 case.

A text fixture substitutes for Goss; this checks architecture selection and transfer behavior, not execution of ARM binaries on x86 or audit correctness.
