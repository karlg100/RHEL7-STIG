"""Exercise actual local-account discovery with UID boundaries and excluded homes."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from harness import Harness

h = Harness()
rows = [('reglow',999,'/home/low','/bin/bash'),('regnormal',1000,'/home/normal','/bin/bash'),('regsame',1001,'/home/normal','/bin/bash'),('reghigh',65535,'/home/high','/bin/bash'),('regnobody',65534,'/home/nobody','/bin/bash'),('regservice',1003,'/home/service','/sbin/nologin'),('regfalse',1004,'/home/false','/bin/false'),('regvar',1005,'/var/lib/service','/bin/bash'),('regrun',1006,'/run/service','/bin/bash'),('regnone',1007,'/nonexistent','/bin/bash'),('regroot',1008,'/','/bin/bash')]
h.command('sh','-c', "sed -i '/^reg[a-z]*:/d' /etc/passwd; printf '%s' \"$1\" >> /etc/passwd", 'fixture', ''.join('%s:x:%s:1000:test:%s:%s\n' % row for row in rows))
tasks = h.tasks('tasks/prelim.yml', lambda t: 'Gather local interactive user directories' in t.get('name','') or 'rhel_07_stig_interactive_homedir_results' in t.get('ansible.builtin.set_fact', {}))
for minimum, expected in [(1000,['/home/high','/home/normal']), (1002,['/home/high']), (65536,[])]:
    for _ in range(2):
        changed, _ = h.run(tasks, {'rhel7stig_int_gid':minimum}, [{'ansible.builtin.assert': {'that': ['rhel_07_stig_interactive_homedir_results == expected_homes']} ,'vars': {'expected_homes':expected}}])
        assert changed == 0
print('PASS: numeric UID boundaries, duplicate homes, excluded accounts/homes, empty result and repeat runs')
