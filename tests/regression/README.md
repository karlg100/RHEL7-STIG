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
