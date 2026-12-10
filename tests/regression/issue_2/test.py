"""Neutralize umask commands while preserving shell syntax and file metadata."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from harness import Harness

h = Harness()
fixtures = {'.conditional': 'if [ -n "$HOME" ]; then\n    umask 022\nfi\n',
 '.loop': 'for value in one two; do\n    umask 002\ndone\n',
 '.trailing': 'umask 022; KEEP=yes; export KEEP\n',
 '.continued': 'umask \\\n    022\n',
 '.bashrc': '# umask 022\numask 022\n  umask 002\nexport KEEP=yes\n',
 '.profile': '# no override\nexport KEEP=yes\n'}
folder = '/tmp/umask-regression'
h.command('mkdir', '-p', folder)
for name, content in fixtures.items():
    h.command('sh', '-c', 'printf "%s" "$1" > "$2"; chmod 0640 "$2"',
              'fixture', content, folder + '/' + name)
    h.command('bash', '-n', folder + '/' + name)
paths = [folder + '/' + name for name in fixtures]
tasks = h.tasks('tasks/fix-cat2.yml', lambda t: 'RHEL-07-021040' in t.get('name', ''))
variables = {'rhel_07_021040': True, 'rhel_07_stig_interactive_homedir_inifiles': paths}
before = {p: h.command('cat', p) for p in paths}
changed, _ = h.run(tasks, {**variables, 'rhel_07_021040': False})
assert changed == 0 and {p: h.command('cat', p) for p in paths} == before
changed, _ = h.run(tasks, variables, check=True)
assert changed > 0 and {p: h.command('cat', p) for p in paths} == before
changed, _ = h.run(tasks, variables)
assert changed > 0, 'Content correction must report changed'
# In particular, deleting the only conditional-body command must fail this check.
for path in paths:
    h.command('bash', '-n', path)
    assert h.command('bash', '-c', 'umask 077; . "$1"; umask', 'fixture', path).strip() == '0077'
assert h.command('stat', '-c', '%a:%u:%g', *paths).splitlines() == ['640:0:0'] * len(paths)
assert h.command('bash', '-c', '. "$1"; printf "%s" "$KEEP"', 'fixture', folder+'/.trailing') == 'yes'
assert h.command('cat', folder+'/.bashrc') == '# umask 022\n/usr/bin/true 022\n  /usr/bin/true 002\nexport KEEP=yes\n'
assert h.command('cat', folder+'/.profile') == fixtures['.profile']
changed, _ = h.run(tasks, variables)
assert changed == 0, 'Repeat run must be unchanged'
print('PASS: conditional/loop/continuation syntax, trailing commands, inherited umask, original metadata, disabled/check mode and repeat run')
