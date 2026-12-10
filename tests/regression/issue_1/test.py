"""Execute PAM migration against stock links, regular files and conflicting layouts."""
import contextlib
import io
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from harness import Harness

h = Harness()
tasks = h.tasks('tasks/fix-cat2.yml', lambda t: 'RHEL-07-010199' in t.get('name', ''))
paths = ['/etc/pam.d/password-auth', '/etc/pam.d/system-auth']

def prepare(kind):
    for path in paths:
        h.command('sh', '-c', 'rm -f "$1" "$1-ac" "$1-local" "$1-custom"; printf "auth required pam_unix.so\n# retained fixture\n" > "$1-ac"; case "$2" in stock) ln -s "$1-ac" "$1";; regular) mv "$1-ac" "$1";; conflict) printf "different original\n" > "$1";; foreign) cp "$1-ac" "$1-custom"; ln -s "$1-custom" "$1";; esac', 'fixture', path, kind)

def snapshot():
    return h.command('sh', '-c', 'for file in /etc/pam.d/{password,system}-auth{,-ac,-local,-custom}; do if test -L "$file"; then printf "%s -> " "$file"; readlink "$file"; elif test -f "$file"; then sha256sum "$file"; stat -c "%a:%u:%g" "$file"; fi; done')

prepare('stock')
backing = [h.command('cat', p+'-ac') for p in paths]
changed, _ = h.run(tasks, {'rhel_07_010199': True})
assert all(h.command('readlink', p).strip() == p+'-local' for p in paths), 'Existing stock links must activate custom PAM'
assert [h.command('cat', p+'-ac') for p in paths] == backing
assert changed > 0
changed, _ = h.run(tasks, {'rhel_07_010199': True})
assert changed == 0
prepare('regular')
original = [h.command('cat', p) for p in paths]
changed, _ = h.run(tasks, {'rhel_07_010199': True})
assert changed > 0 and [h.command('cat', p+'-ac') for p in paths] == original
assert all(h.command('readlink', p).strip() == p+'-local' for p in paths)
changed, _ = h.run(tasks, {'rhel_07_010199': True})
assert changed == 0
for kind in ('stock', 'regular', 'foreign', 'conflict'):
    prepare(kind)
    before = snapshot()
    changed, _ = h.run(tasks, {'rhel_07_010199': False})
    assert changed == 0 and snapshot() == before
for kind in ('foreign', 'conflict'):
    prepare(kind)
    before = snapshot()
    output = io.StringIO()
    try:
        with contextlib.redirect_stdout(output):
            h.run(tasks, {'rhel_07_010199': True})
    except AssertionError:
        assert 'Review the existing PAM configuration' in output.getvalue()
        print(output.getvalue())
    else:
        raise AssertionError('Conflicting PAM layout must fail safely')
    assert snapshot() == before, 'Preflight failure must preserve all PAM files'
prepare('stock')
before = snapshot()
changed, _ = h.run(tasks, {'rhel_07_010199': True}, check=True)
assert changed > 0 and snapshot() == before
print('PASS: stock links, regular migration, preserved backends, disabled controls, conflict refusal, check mode and idempotence')
