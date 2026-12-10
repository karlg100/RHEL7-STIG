"""Exercise actual dconf discovery, disabled gates and native compilation."""
import re

from container_case import Case

c = Case()
discovery = [t for t in c.source('tasks/prelim.yml') if t.get('name') == 'PRELIM | dconf']
assert len(discovery) == 1
consumers = [t for name in ('tasks/fix-cat1.yml', 'tasks/fix-cat2.yml')
             for t in c.source(name) if 'rhel7stig_dconf_available' in t.get('when', [])]
flags = {k: False for k in c.source('defaults/main.yml') if re.fullmatch(r'rhel_07_\d+', k)}
base = dict(flags, rhel7stig_gui=False, rhel7stig_always_configure_dconf=False)
package = c.exec('rpm', '-q', 'dconf', check=False)
assert package.returncode in (0, 1), package.stderr
installed = package.returncode == 0
print('Native dconf installed:', installed)
failures = []


def check(label, callback):
    try:
        callback()
    except AssertionError as error:
        failures.append(label + ': ' + str(error))
    else:
        print('PASS CASE:', label)


def assertion(expressions):
    return {'name': 'Check discovery outcome', 'ansible.builtin.assert': {'that': expressions},
            'tags': ['always']}


def all_disabled():
    c.unchanged(c.run(discovery + consumers + [assertion([
        'not rhel7stig_dconf_available', 'not rhel7stig_has_dconf_command'])], base))


check('all dconf controls disabled', all_disabled)
check('disabled gates do not evaluate unavailable dependencies', lambda: c.unchanged(c.run(
    consumers, dict(base, rhel7stig_dconf_available='{{ deliberately_undefined_dependency }}'))))

for probe in (None, {'skipped': True}, {'rc': 1}):
    values = dict(base)
    if probe is not None:
        values['rhel7stig_dconf_audit'] = probe
    check('safe unavailable probe ' + str(probe), lambda values=values: c.unchanged(c.run(
        [assertion(['not rhel7stig_dconf_available', 'not rhel7stig_has_dconf_command'])], values)))

for control in ('010063', '020111', '020231'):
    values = dict(base, **{'rhel_07_' + control: True})
    tasks = discovery + [assertion([
        'rhel7stig_dconf_audit.rc is defined',
        'rhel7stig_dconf_audit.rc == ' + ('0' if installed else '1'),
        'rhel7stig_dconf_available == ' + str(installed).lower(),
        'rhel7stig_has_dconf_command == ' + str(installed).lower()])]
    check('individual selection ' + control, lambda tasks=tasks, values=values: c.unchanged(c.run(tasks, values)))
    for _ in range(2):
        check('native tag selection ' + control, lambda tasks=tasks, values=values, control=control: c.unchanged(
            c.run(tasks, values, tags=['RHEL-07-' + control])))
    tag = 'gui' if control == '020231' else 'dconf'
    check('generic tag selection ' + tag + ' for ' + control, lambda tasks=tasks, values=values, tag=tag: c.unchanged(
        c.run(tasks, values, tags=[tag])))

# An explicit configuration override writes settings even if the command is
# absent. The real handler runs native dconf update only when it is available.
def configured_consumer():
    values = dict(base, rhel_07_020231=True, rhel7stig_always_configure_dconf=True)
    target = '/etc/dconf/db/local.d/00-disable-ctrl-alt-del'
    c.exec('rm', '-f', target)
    tasks = discovery + c.controls('tasks/fix-cat1.yml', 'RHEL-07-020231')
    c.run(tasks, values, tags=['RHEL-07-020231'])
    assert "logout=''" in c.read(target)
    if installed:
        assert c.exists('/etc/dconf/db/local'), 'Native dconf update did not compile the database'
    c.unchanged(c.run(tasks, values, tags=['RHEL-07-020231']))


check('configuration override and actual consumer/handler', configured_consumer)
check('GUI availability override', lambda: c.unchanged(c.run([assertion([
    'rhel7stig_dconf_available', 'rhel7stig_has_dconf_command'])], dict(base, rhel7stig_gui=True))))
assert not failures, '\n'.join(failures)
print('PASS: skipped/missing probes, disabled consumers, three individual/tag selections, overrides, native handler when installed and repeats')
