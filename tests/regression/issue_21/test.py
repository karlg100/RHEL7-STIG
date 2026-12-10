"""Blank-password findings remain visible in both disruption modes."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from harness import Harness

h = Harness()
h.command('sh', '-c', 'id blankreg >/dev/null 2>&1 || useradd -M blankreg; passwd -d blankreg')
tasks = h.tasks('tasks/fix-cat1.yml', lambda t: 'RHEL-07-010291' in t.get('name', ''))
original = h.command('cat', '/etc/shadow')
for disruptive in (True, False):
    for _ in range(2):
        changed, output = h.run(tasks, {'rhel_07_010291': True, 'rhel7stig_disruption_high': disruptive})
        assert 'Alert!' in output and 'blankreg' in output, 'Unresolved blank password must be reported'
        assert changed == 0
        assert h.command('cat', '/etc/shadow') == original, 'Warning must not alter accounts'
changed, output = h.run(tasks, {'rhel_07_010291': False, 'rhel7stig_disruption_high': True})
assert 'Alert!' not in output and changed == 0
assert h.command('cat', '/etc/shadow') == original
h.command('passwd', '-l', 'blankreg')
changed, output = h.run(tasks, {'rhel_07_010291': True, 'rhel7stig_disruption_high': True})
assert 'Alert!' not in output and changed == 0
print('PASS: both modes, repeat runs, disabled control and resolved account')
