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
