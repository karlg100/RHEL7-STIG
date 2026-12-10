# Blank-password warning regression

Run `python3 tests/regression/issue_21/test.py --container DISPOSABLE_CONTAINER` from the role checkout. The controller needs Ansible, PyYAML and the Podman connection collection; the unmounted disposable CentOS 7 container needs Python and shadow-utils. This test modifies accounts inside that container.

The test extracts and executes the actual RHEL-07-010291 block. It checks both disruption modes, repeat runs, disabled-control behavior and an account whose password field has been locked. It verifies that warning-only processing does not alter shadow data. The original task fails the first warning assertion in disruptive mode.

Validation uses CentOS 7.9 userspace and Ansible core 2.16.3. This tests reporting and account-file preservation, not login acceptance or full-role compliance.
