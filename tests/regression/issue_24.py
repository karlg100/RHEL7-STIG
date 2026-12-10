"""Validate actual ntpd configuration edits and invoke the native parser.

The service restart is a no-op fixture; ntpd is run separately without host
clock capability. Network synchronization and service activation are not tested.
"""
import re
from ntp_role_test import RoleTest

t = RoleTest(__file__)
control = ['RHEL-07-040500']
variables = {'rhel7stig_time_service': 'ntpd'}
handlers = [{'name': 'restart ntpd', 'ansible.builtin.command': '/bin/true', 'changed_when': False}]
seed = ('# existing approved sources\nserver 127.0.0.1 iburst maxpoll 17 prefer # primary\n'
        'server 127.0.0.2 iburst # secondary\npeer 127.0.0.3 minpoll 6 maxpoll 12\n'
        '# server 127.0.0.4 maxpoll 17\nmaxpoll 10\n')
t.exec('yum', '-y', 'install', 'ntp')
t.exec('yum', '-y', 'remove', 'chrony')
t.write('/tmp/ntp-invalid.conf', 'this_is_not_an_ntp_directive\n')
invalid = t.exec('timeout', '3', 'ntpd', '-n', '-d', '-g', '-q',
                 '-c', '/tmp/ntp-invalid.conf', check=False)
invalid_log = invalid.stdout + invalid.stderr
print('Native parser negative control:\n' + invalid_log, flush=True)
assert 'syntax error' in invalid_log.lower() or 'parse error' in invalid_log.lower(), invalid_log

def verify(limit):
    config = t.read('/etc/ntp.conf')
    assert t.exec('stat', '-c', '%a', '/etc/ntp.conf').stdout.strip() == '600'
    active = [line for line in config.splitlines() if line.startswith(('server ', 'peer '))]
    assert len(active) == 3
    for line in active:
        assert re.findall(r'\bmaxpoll\s+(\d+)', line.split('#')[0]) == [str(limit)], line
    assert not re.search(r'(?m)^maxpoll\s', config)
    assert '# server 127.0.0.4 maxpoll 17' in config
    assert 'prefer # primary' in config
    result = t.exec('timeout', '3', 'ntpd', '-n', '-d', '-g', '-q', '-c', '/etc/ntp.conf', check=False)
    log = result.stdout + result.stderr
    print('Native parser output:\n' + log, flush=True)
    assert 'syntax error' not in log.lower(), log
    assert 'parse error' not in log.lower(), log
    assert 'ntpd' in log.lower(), log

t.write('/etc/ntp.conf', seed)
t.unchanged(t.run('Disabled NTP control preserves configuration', control,
    dict(variables, rhel_07_040500=False), handlers=handlers))
assert t.read('/etc/ntp.conf') == seed
t.run('Correct native NTP source options', control, variables, handlers=handlers)
verify(10)
t.unchanged(t.run('Repeat NTP remediation', control, variables, handlers=handlers))
t.unchanged(t.run('Accept an integer encoded as a string', control,
    dict(variables, rhel7stig_ntpd_maxpoll='10'), handlers=handlers))
verify(10)
for invalid_limit in (10.5, '10.5', 'ten', '10\n', 17):
    previous = t.read('/etc/ntp.conf')
    try:
        result = t.run('Reject invalid polling exponent: ' + repr(invalid_limit), control,
            dict(variables, rhel7stig_ntpd_maxpoll=invalid_limit), handlers=handlers,
            expect_failure=True)
    except AssertionError:
        parsed = t.exec('timeout', '3', 'ntpd', '-n', '-d', '-g', '-q',
                        '-c', '/etc/ntp.conf', check=False)
        print('Native parser after unexpectedly accepted input:\n' +
              parsed.stdout + parsed.stderr, flush=True)
        raise
    assert 'rhel7stig_ntpd_maxpoll must be' in result[0]
    assert t.read('/etc/ntp.conf') == previous, 'Invalid input changed the configuration'
t.run('Apply a selected compliant limit', control, dict(variables, rhel7stig_ntpd_maxpoll=16), handlers=handlers)
verify(16)
t.unchanged(t.run('Repeat selected limit', control, dict(variables, rhel7stig_ntpd_maxpoll=16), handlers=handlers))
print('PASS: native parser, strict integer validation, source preservation, override, disabled control and idempotence')
