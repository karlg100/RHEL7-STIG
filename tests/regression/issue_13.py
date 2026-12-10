"""Compile the actual GDM keyfile and read the effective greeter setting.

This validates dconf/GSettings without starting a graphical login session.
"""
from role_test import RoleTest

t = RoleTest(__file__)
variables = {'rhel7stig_dconf_available': True, 'rhel7stig_has_dconf_command': True, 'rhel_07_010063': True}
control = ['RHEL-07-010063']
t.exec('rm', '-rf', '/etc/dconf/db/gdm.d', '/etc/dconf/profile/gdm')
t.exec('mkdir', '-p', '/etc/dconf/db/local.d', '/etc/dconf/profile')
t.write('/etc/dconf/db/local.d/00-login-screen', "['org/gnome/login-screen']\ndisable-user-list=true\n")
old = t.read('/etc/dconf/db/local.d/00-login-screen')
t.unchanged(t.run('Disabled user-list control leaves files unchanged', control,
    dict(variables, rhel_07_010063=False)))
assert t.read('/etc/dconf/db/local.d/00-login-screen') == old
assert t.exec('test', '-e', '/etc/dconf/profile/gdm', check=False).returncode != 0
t.run('Configure GDM and repair legacy keyfile', control, variables)
t.exec('dconf', 'update')
value = t.exec('env', 'DCONF_PROFILE=gdm', 'dbus-run-session', '--', 'gsettings', 'get',
               'org.gnome.login-screen', 'disable-user-list').stdout.strip()
assert value == 'true', value
t.unchanged(t.run('Repeat GDM control', control, variables))
print('PASS: disabled control, upgrade, native dconf compilation, GDM value and idempotence')
