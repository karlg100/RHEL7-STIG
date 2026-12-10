This regression executes the role's actual dconf preliminary block, availability
variables, disabled consumer tasks and one configuration task/handler. It tests
skipped and absent probe results, all-disabled controls, individual control flags,
actual Ansible tag filtering, availability overrides and unchanged repeat runs.

Use a disposable CentOS 7 container without host mounts or privileged mode,
labelled `rhel7-stig.regression=true`, and an Ansible controller compatible with
its Python 2.7 interpreter (tested with ansible-core 2.16.3). The controller needs
PyYAML and the containers.podman connection plugin. Run:

```sh
python3 tests/regression/issue30.py --role /path/to/role --container CONTAINER
```

Run once without the dconf RPM and once with the native package installed.
Package presence is detected by real RPM queries. When installed, the existing
handler uses native dconf to compile the test database; no command substitutes
are used. This does not validate a graphical login session or settings covered
by other independent dconf controls. Remove the exact test container afterward.
