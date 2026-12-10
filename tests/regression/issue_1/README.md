# Custom PAM activation regression

Run `python3 tests/regression/issue_1/test.py --container DISPOSABLE_CONTAINER` with Ansible, PyYAML, the Podman connection collection and an unmounted disposable CentOS 7 container containing Python. The fixture replaces only that container's `password-auth` and `system-auth` families.

The actual RHEL-07-010199 block and repository templates are executed. Cases include stock authconfig links, regular entry points, repeated migration, disabled controls, check mode, foreign symlinks and conflicting existing backing files. Backend content and permissions are preserved; unexpected layouts fail before template or link changes. The original task fails to redirect stock links.

Validated with CentOS 7.9 userspace and Ansible core 2.16.3. This verifies configuration activation and preservation only. Real login, lockout and authconfig regeneration behavior still require representative system testing.
