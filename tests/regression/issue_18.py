"""Exercise wireless control flow with native RPM and NetworkManager tools.

Wireless discovery is a fixture because a container has no physical radio.
The NetworkManager daemon and nmcli are real and confined to the container.
This does not validate a hardware rfkill switch or real wireless adapter.
"""
from role_test import RoleTest

t = RoleTest(__file__)
control = ['RHEL-07-041010']
t.write('/opt/regression-bin/find', '#!/bin/sh\ncase "$1" in /sys/class/net/*) if [ "$TEST_WIRELESS" = error ]; then exit 1; fi; if [ "$TEST_WIRELESS" = yes ]; then echo /sys/class/net/test0/wireless; fi ;; *) exec /usr/bin/find "$@" ;; esac\n', '0755')
environment = {'PATH': '/opt/regression-bin:/usr/sbin:/usr/bin:/sbin:/bin', 'TEST_WIRELESS': 'no'}
t.exec('yum', '-y', 'remove', 'NetworkManager')
t.unchanged(t.run('No hardware and no NetworkManager require no action', control, environment=environment))
assert t.exec('rpm', '-q', 'NetworkManager', check=False).returncode != 0
environment['TEST_WIRELESS'] = 'error'
t.run('Discovery errors cannot pass as absent hardware', control, environment=environment, expect_failure=True)
assert t.exec('rpm', '-q', 'NetworkManager', check=False).returncode != 0
environment['TEST_WIRELESS'] = 'yes'
t.unchanged(t.run('Disabled wireless control does not install tooling', control,
    {'rhel_07_041010': False}, environment=environment))
assert t.exec('rpm', '-q', 'NetworkManager', check=False).returncode != 0
# Installation must now be reachable. An absent daemon must fail visibly.
output, unused = t.run('Missing daemon reports inability to enforce', control,
                      environment=environment, expect_failure=True)
assert t.exec('rpm', '-q', 'NetworkManager', check=False).returncode == 0
assert 'nmcli radio wifi' in output or 'NetworkManager is not running' in output
# Start only the namespaced test daemons; do not use host services.
t.exec('sh', '-c', 'mkdir -p /run/dbus; dbus-daemon --system --fork 2>/dev/null || true; /usr/sbin/NetworkManager --no-daemon >/tmp/nm-test.log 2>&1 &')
t.exec('sh', '-c', 'i=0; while [ "$i" -lt 30 ]; do nmcli radio wifi >/dev/null 2>&1 && exit 0; i=$((i+1)); sleep 1; done; exit 1')
t.exec('nmcli', 'radio', 'wifi', 'on')
t.run('Native NetworkManager disables Wi-Fi', control, environment=environment)
assert t.exec('nmcli', 'radio', 'wifi').stdout.strip() == 'disabled'
t.unchanged(t.run('Already-disabled Wi-Fi remains unchanged', control, environment=environment))
print('PASS: absent/present tooling, no hardware, disabled control, explicit failure and native radio state')
