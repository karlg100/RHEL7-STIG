# Daemon configuration activation regression

Run `python3 tests/regression/issue_16/test.py --container DISPOSABLE_CONTAINER` from the role checkout. The controller needs Ansible, PyYAML and the Podman connection collection. Use an unmounted disposable CentOS 7 container with Python, initscripts, audit, audispd-plugins, rsyslog and SSSD. The test replaces init scripts and adds a deterministic SSSD status probe only inside that container; do not use a real host or a container with host mounts.

The actual configuration tasks and repository handlers run. Native `rsyslogd -N1` and `sssd --genconf` validate the written configuration, while container-only init scripts record activation instead of starting daemons. Cases cover isolated changes for each affected setting, unchanged repeat runs, disabled controls, container/chroot/legacy-CI guards, and invalid configuration preventing activation.

RHEL 7 auditd has no standalone configuration-test option. Its supported service wrapper remains the activation path; the regression verifies notification and command selection, not auditd parsing or kernel audit operation. SSSD `--genconf` refreshes its configuration database before restart, using the installed SSSD parser without adding a dependency on sssd-tools.

Validated with CentOS 7.9 userspace, rsyslog 8.24, SSSD 1.16.5 and Ansible core 2.16.3. Container recorders do not establish effective running daemon settings, audit delivery, LDAP connectivity or authentication acceptance. Those require representative system testing.
