"""Render the actual smartcard template and parse it with native pam_pkcs11.

No card or authentication session is used; hardware/login testing remains separate.
"""
from pathlib import Path
from role_test import RoleTest

t = RoleTest(__file__)
t.exec('mkdir', '-p', '/etc/pam_pkcs11')
t.write('/tmp/pkcs11_config_check.py', Path(__file__).with_name('pkcs11_config_check.py').read_text())
t.write('/etc/pam_pkcs11/pam_pkcs11.conf', '# unchanged when disabled\n')
t.unchanged(t.run('Disabled smartcard control', ['RHEL-07-010500'],
    {'rhel_07_010500': False, 'rhel7stig_gui': True, 'rhel7stig_smartcard': True}))
assert t.read('/etc/pam_pkcs11/pam_pkcs11.conf') == '# unchanged when disabled\n'
for driver, library in [('cackey', '/usr/lib64/libcackey.so'), ('coolkey', 'libcoolkeypk11.so')]:
    variables = {'rhel7stig_smartcarddriver': driver}
    t.run('Render driver ' + driver, [], variables,
          template=('pam_pkcs11.conf.j2', '/etc/pam_pkcs11/pam_pkcs11.conf'))
    text = t.read('/etc/pam_pkcs11/pam_pkcs11.conf')
    block = text.split('pkcs11_module ' + driver + ' {', 1)[1].split('}', 1)[0]
    assert block.count('module = ') == 1
    assert 'module = ' + library + ';' in block
    result = t.exec('/usr/bin/python2.7', '/tmp/pkcs11_config_check.py',
                    '/etc/pam_pkcs11/pam_pkcs11.conf', driver, library)
    print(result.stdout, flush=True)
    t.unchanged(t.run('Repeat driver ' + driver, [], variables,
          template=('pam_pkcs11.conf.j2', '/etc/pam_pkcs11/pam_pkcs11.conf')))
print('PASS: both drivers render once, native configuration parsing and idempotence')
