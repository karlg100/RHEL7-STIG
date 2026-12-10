# User umask regression

Run `python3 tests/regression/issue_2/test.py --container DISPOSABLE_CONTAINER`.
Use Ansible, PyYAML, the Podman connection collection and a disposable CentOS 7
container with Python and no host mounts. `--role /path/to/role` selects another
revision for regression comparison.

The actual RHEL-07-021040 task neutralizes leading umask commands with
`/usr/bin/true`, preserving shell structure and a compliant inherited umask. It
does not establish the system-wide default. Native Bash parsing and execution
cover conditional and loop bodies, line continuations and semicolon-separated
trailing commands. Tests also cover multiple overrides, comments, unchanged
files, permissions/ownership, disabled controls, check mode and repeat runs.

Validated with CentOS 7.9 userspace and ansible-core 2.16.3. This checks selected
file-content remediation, not full-role behavior or live login acceptance.
