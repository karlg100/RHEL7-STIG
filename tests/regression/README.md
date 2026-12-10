These focused regressions require a disposable CentOS 7 container with Python 2.7,
a Podman connection plugin, PyYAML, and an Ansible controller compatible with that
interpreter (tested with ansible-core 2.16.3). Label the container
`rhel7-stig.regression=true` and run the issue script with `--role /path/to/role`
and `--container CONTAINER` from the controller. The scripts refuse unlabelled
containers and modify only the selected container. Use no host mounts or privileged
mode. Remove the exact test container when finished.

The scripts select actual task/handler data from the supplied role revision.
Controlled executable fixtures record GRUB, AIDE and mount interactions where
applicable. They test paths, notifications, arguments, failure handling and
idempotence; they do not validate UEFI boot, kernel mounts, FIPS activation or
production authentication. The same script can test a prior role revision to
reproduce its regression.

## Audit-variable rendering

This regression renders the complete role audit-variable template with Ansible
inside a disposable CentOS 7 container. It parses the resulting YAML and checks
defaults, selected policy overrides, an empty account list, repeat runs and the
actual audit-template task's disabled gate. It does not run Goss or claim that
external audit checks or whole-system remediation have passed.

Use Python 3 and PyYAML on the controller, the containers.podman connection plugin,
and an Ansible version compatible with target Python 2.7 (tested with ansible-core
2.16.3). Start a disposable, unprivileged container without host mounts and label
it `rhel7-stig.regression=true`. Then run:

```sh
python3 tests/regression/issue25.py --role /path/to/role --container CONTAINER
```

Only the labelled container is modified. Remove that exact container afterward.
The same script accepts a prior role revision to reproduce the regression.

## Dconf discovery and activation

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
