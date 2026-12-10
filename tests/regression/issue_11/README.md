# Unrestricted sudo grant regression

Run `python3 tests/regression/issue_11/test.py --container DISPOSABLE_CONTAINER`. Use an unmounted disposable CentOS 7 container with Python and native sudo/visudo; the controller needs Ansible, PyYAML and the Podman connection collection. The fixture edits `/etc/sudoers.d/regression` inside the container.

The test executes the actual RHEL-07-010341 block and covers both unrestricted grant forms, flexible whitespace, comments, user-specific and command-scoped grants, both disable gates and repeat-run idempotence. Native `visudo` validates the fixture and corrected file. The original patterns leave unrestricted grants behind.

Validated with CentOS 7.9 userspace and Ansible core 2.16.3. This does not certify interactive sudo policy or full-host access behavior.
