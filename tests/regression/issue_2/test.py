"""Remove user umask overrides without changing initialization-file permissions."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from harness import Harness

h = Harness()
h.command('sh', '-c', "mkdir -p /tmp/umask-regression; printf '# umask 022\numask 022\n  umask 002\nexport KEEP=yes\n' > /tmp/umask-regression/.bashrc; printf '# no override\nexport KEEP=yes\n' > /tmp/umask-regression/.profile; chmod 0640 /tmp/umask-regression/.bashrc /tmp/umask-regression/.profile")
paths = ['/tmp/umask-regression/.bashrc', '/tmp/umask-regression/.profile']
tasks = h.tasks('tasks/fix-cat2.yml', lambda t: 'RHEL-07-021040' in t.get('name', ''))
variables = {'rhel_07_021040': True, 'rhel_07_stig_interactive_homedir_inifiles': paths}
before = h.command('cat', paths[0])
changed, _ = h.run(tasks, {**variables, 'rhel_07_021040': False})
assert changed == 0 and h.command('cat', paths[0]) == before
changed, _ = h.run(tasks, variables, check=True)
assert h.command('cat', paths[0]) == before, 'Check mode must preserve content'
changed, _ = h.run(tasks, variables)
assert h.command('stat', '-c', '%a:%u:%g', *paths).splitlines() == ['640:0:0', '640:0:0'], 'Umask correction must preserve secure file permissions'
assert changed > 0, 'Content correction must report changed'
assert h.command('cat', paths[0]) == '# umask 022\nexport KEEP=yes\n'
assert h.command('bash', '-c', 'umask 077; . /tmp/umask-regression/.bashrc; umask').strip() == '0077'
changed, _ = h.run(tasks, variables)
assert changed == 0, 'Repeat run must be unchanged'
print('PASS: disabled, check mode, all overrides removed, permissions preserved, effective inherited umask and repeat run')
