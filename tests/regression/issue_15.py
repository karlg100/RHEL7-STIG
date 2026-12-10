"""Use native SSSD parsing and OpenSSL with isolated service activation recorders.

SSSD active-state discovery and service activation use container-only fixtures.
The actual role validation/restart handlers run; native parsers are not replaced.
No LDAP connection, certificate handshake or authentication is exercised.
"""
import configparser
import io
from role_test import RoleTest

t = RoleTest(__file__)
control = ['RHEL-07-040200']
t.write('/opt/regression-bin/systemctl', '#!/bin/sh\nif [ "$1 $2" = "status sssd.service" ]; then echo " Active: active (running)"; else exec /usr/bin/systemctl "$@"; fi\n', '0755')
environment = {'PATH': '/opt/regression-bin:/usr/sbin:/usr/bin:/sbin:/bin'}
service_variables = {'ansible_service_mgr': 'sysvinit',
                     'ansible_facts': {'service_mgr': 'sysvinit'},
                     'rhel7stig_system_is_container': False,
                     'rhel7stig_system_is_chroot': False,
                     'rhel7stig_skip_for_travis': False}
recorder = '#!/bin/sh\ncase "$1" in\nstatus) exit 0 ;;\nrestart|start|stop|reload) printf "%s\\n" "$1" >> /tmp/sssd-activations; exit 0 ;;\nesac\nexit 0\n'
t.write('/etc/init.d/sssd', recorder, '0755')

def run(name, variables=None, **options):
    return t.run(name, control, dict(service_variables, **(variables or {})),
                 environment=environment, **options)

def activations():
    return t.read('/tmp/sssd-activations').splitlines()

seed = '[sssd]\nservices = nss,pam\ndomains = example.test\n[domain/example.test]\nid_provider = ldap\nldap_uri = ldap://127.0.0.1\nldap_search_base = dc=example,dc=test\n'

def reset():
    t.write('/etc/sssd/sssd.conf', seed, '0600')
    t.write('/tmp/sssd-activations', '')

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
run('Default CA bundle')
assert activations() == ['stop', 'start']
verify('/etc/pki/tls/certs/ca-bundle.crt')
t.write('/tmp/sssd-activations', '')
t.unchanged(run('Repeat default CA bundle'))
assert activations() == []
t.exec('openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '1',
       '-subj', '/CN=Regression CA', '-keyout', '/tmp/regression-ca.key', '-out', '/tmp/regression-ca.pem')
reset()
run('Overridden CA bundle', {'rhel_07_040200_cabundle_path': '/tmp/regression-ca.pem'})
assert activations() == ['stop', 'start']
verify('/tmp/regression-ca.pem')
t.exec('openssl', 'verify', '-CAfile', '/tmp/regression-ca.pem', '/tmp/regression-ca.pem')
for path in ['relative-ca.pem', '/tmp/does-not-exist-ca.pem']:
    reset()
    run('Reject invalid CA path', {'rhel_07_040200_cabundle_path': path}, expect_failure=True)
    assert activations() == []
    assert t.read('/etc/sssd/sssd.conf') == seed
reset()
t.unchanged(run('Disabled LDAP controls',
    {'rhel_07_040180': False, 'rhel_07_040190': False, 'rhel_07_040200': False}))
assert activations() == []
assert t.read('/etc/sssd/sssd.conf') == seed
print('PASS: native SSSD parsing, recorded activation, CA loading, custom path, rejection and disabled cases')
