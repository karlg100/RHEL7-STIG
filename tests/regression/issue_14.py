"""Verify media defaults and mandatory locks using native dconf/GSettings."""
from role_test import RoleTest

t = RoleTest(__file__)
variables = {'rhel7stig_dconf_available': True, 'rhel7stig_has_dconf_command': True}
control = ['RHEL-07-020111']
t.exec('mkdir', '-p', '/etc/dconf/db/local.d/locks', '/etc/dconf/profile')
t.exec('rm', '-f', '/etc/dconf/profile/user')
t.write('/etc/dconf/db/local.d/00-No-Automount', '[org/gnome/desktop/media-handling]\nautomount=true\n')
t.exec('rm', '-f', '/etc/dconf/db/local.d/locks/00-No-Automount')
old = t.read('/etc/dconf/db/local.d/00-No-Automount')
t.unchanged(t.run('Disabled media control preserves configuration', control,
    dict(variables, rhel_07_020111=False)))
assert t.read('/etc/dconf/db/local.d/00-No-Automount') == old
assert t.exec('test', '-e', '/etc/dconf/profile/user', check=False).returncode != 0
t.run('Set and lock media handling', control, variables)
t.exec('dconf', 'update')
for key, expected in [('automount', 'false'), ('automount-open', 'false'), ('autorun-never', 'true')]:
    prefix = ['env', 'DCONF_PROFILE=user', 'dbus-run-session', '--', 'gsettings']
    assert t.exec(*prefix, 'get', 'org.gnome.desktop.media-handling', key).stdout.strip() == expected
    assert t.exec(*prefix, 'writable', 'org.gnome.desktop.media-handling', key).stdout.strip() == 'false'
    opposite = 'false' if expected == 'true' else 'true'
    assert t.exec(*prefix, 'set', 'org.gnome.desktop.media-handling', key, opposite, check=False).returncode != 0
    assert t.exec(*prefix, 'get', 'org.gnome.desktop.media-handling', key).stdout.strip() == expected
t.unchanged(t.run('Repeat media control', control, variables))
print('PASS: native effective defaults, enforced locks, disabled control and idempotence')
