"""Remove only complete unrestricted sudo grants, using native visudo validation."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from harness import Harness

h = Harness()
fixture = '''ALL ALL=(ALL) ALL
ALL ALL=(ALL:ALL) ALL
  ALL\t ALL = ( ALL : ALL )\tALL # unrestricted
# ALL ALL=(ALL) ALL
root ALL=(ALL) ALL
ALL ALL=(ALL) /usr/bin/true
'''
h.command('sh', '-c', "mkdir -p /etc/sudoers.d; printf '%s' \"$1\" > /etc/sudoers.d/regression; chmod 0440 /etc/sudoers.d/regression", 'fixture', fixture)
h.command('/usr/sbin/visudo', '-cf', '/etc/sudoers.d/regression')
tasks = h.tasks('tasks/fix-cat2.yml', lambda t: 'RHEL-07-010341' in t.get('name', ''))
for flags in ({'rhel_07_010341': False, 'rhel7stig_disruption_high': True}, {'rhel_07_010341': True, 'rhel7stig_disruption_high': False}):
    changed, _ = h.run(tasks, flags)
    assert changed == 0 and h.command('cat', '/etc/sudoers.d/regression') == fixture
variables = {'rhel_07_010341': True, 'rhel7stig_disruption_high': True}
changed, _ = h.run(tasks, variables)
expected = '# ALL ALL=(ALL) ALL\nroot ALL=(ALL) ALL\nALL ALL=(ALL) /usr/bin/true\n'
assert h.command('cat', '/etc/sudoers.d/regression') == expected, 'Unrestricted grants must be removed without deleting scoped grants or comments'
assert changed > 0
h.command('/usr/sbin/visudo', '-cf', '/etc/sudoers.d/regression')
changed, _ = h.run(tasks, variables)
assert changed == 0
print('PASS: both grant forms, whitespace, comments, scoped grants, disabled gates, visudo and repeat run')
