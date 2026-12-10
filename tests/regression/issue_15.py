"""Use native SSSD config checking and OpenSSL to validate configured CA files.

Only systemctl status is replaced by a fixture: SSSD is not running here.
No LDAP connection, certificate handshake or authentication is exercised.
"""
import configparser
import io
from role_test import RoleTest

t = RoleTest(__file__)
control = ['RHEL-07-040200']
t.write('/opt/regression-bin/systemctl', '#!/bin/sh\nif [ "$1 $2" = "status sssd.service" ]; then echo " Active: active (running)"; else exec /usr/bin/systemctl "$@"; fi\n', '0755')
environment = {'PATH': '/opt/regression-bin:/usr/sbin:/usr/bin:/sbin:/bin'}
seed = '[sssd]\nservices = nss,pam\ndomains = example.test\n[domain/example.test]\nid_provider = ldap\nldap_uri = ldap://127.0.0.1\nldap_search_base = dc=example,dc=test\n'

def reset():
    t.write('/etc/sssd/sssd.conf', seed, '0600')

def verify(expected):
    parser = configparser.RawConfigParser()
    parser.read_file(io.StringIO(t.read('/etc/sssd/sssd.conf')))
    path = parser.get('domain/example.test', 'ldap_tls_cacert')
    assert path == expected, path
    t.exec('test', '-f', path)
    t.exec('openssl', 'crl2pkcs7', '-nocrl', '-certfile', path, '-out', '/tmp/test-ca.p7b')
    result = t.exec('sssctl', 'config-check', check=False)
    assert result.returncode == 0, result.stdout + result.stderr

reset()
t.run('Default CA bundle', control, environment=environment)
verify('/etc/pki/tls/certs/ca-bundle.crt')
t.unchanged(t.run('Repeat default CA bundle', control, environment=environment))
t.exec('openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '1',
       '-subj', '/CN=Regression CA', '-keyout', '/tmp/regression-ca.key', '-out', '/tmp/regression-ca.pem')
reset()
t.run('Overridden CA bundle', control, {'rhel_07_040200_cabundle_path': '/tmp/regression-ca.pem'}, environment=environment)
verify('/tmp/regression-ca.pem')
t.exec('openssl', 'verify', '-CAfile', '/tmp/regression-ca.pem', '/tmp/regression-ca.pem')
for path in ['relative-ca.pem', '/tmp/does-not-exist-ca.pem']:
    reset()
    t.run('Reject invalid CA path', control, {'rhel_07_040200_cabundle_path': path},
          environment=environment, expect_failure=True)
    assert t.read('/etc/sssd/sssd.conf') == seed
reset()
t.unchanged(t.run('Disabled LDAP controls', control,
    {'rhel_07_040180': False, 'rhel_07_040190': False, 'rhel_07_040200': False}, environment=environment))
assert t.read('/etc/sssd/sssd.conf') == seed
print('PASS: native SSSD parsing, CA loading, custom path, rejection and disabled cases')
