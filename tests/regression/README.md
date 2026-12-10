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
