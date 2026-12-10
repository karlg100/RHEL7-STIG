# User umask regression

Run `python3 tests/regression/issue_2/test.py --container DISPOSABLE_CONTAINER`. Requirements are Ansible, PyYAML, the Podman connection collection and an unmounted disposable CentOS 7 container with Python.

The actual RHEL-07-021040 task removes active user-level umask statements, following the DISA fix, so a compliant inherited umask is preserved. It does not establish the system-wide default. The regression covers multiple overrides, comments, files without overrides, permissions/ownership, disabled controls, check mode and an unchanged repeat run. The original task fails the permission-preservation assertion after applying mode 0077.

Validated using CentOS 7.9 userspace and Ansible core 2.16.3. This is focused file-content testing, not full-role or login acceptance.
