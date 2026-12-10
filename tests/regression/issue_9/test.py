"""Execute actual discovery in source order, isolating independent home lookup."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from harness import Harness

h = Harness()
h.command('sh','-c','mkdir -p /tmp/ini-regression/a/.config /tmp/ini-regression/b; touch /tmp/ini-regression/a/.bashrc /tmp/ini-regression/b/.profile /tmp/ini-regression/a/.bash_history /tmp/ini-regression/a/plain /tmp/ini-regression/a/.config/nested; ln -sf plain /tmp/ini-regression/a/.linked')
tasks = h.tasks('tasks/prelim.yml', lambda t: 'Find ini files for interactive users' in t.get('name','') or any(k in t.get('ansible.builtin.set_fact',{}) for k in ('rhel_07_stig_interactive_homedir_results','rhel_07_stig_interactive_homedir_inifiles')))
flags = {'rhel_07_020710':False,'rhel_07_020720':False,'rhel_07_020730':False,'rhel_07_021040':False}
base = {'rhel_07_020680_getent':{'stdout_lines':['/tmp/ini-regression/a','/tmp/ini-regression/b']},'rhel7stig_disruption_high':True}
expected = ['/tmp/ini-regression/a/.bashrc','/tmp/ini-regression/b/.profile']
cases = [{k:True for k in flags}] + [{**flags,key:True} for key in flags]
for case in cases:
    variables = {**base,**case}
    if case.get('rhel_07_021040') and not any(case.get(k) for k in flags if k != 'rhel_07_021040'):
        variables['rhel7stig_disruption_high'] = False
    for _ in range(2):
        changed, _ = h.run(tasks, variables, [{'ansible.builtin.assert':{'that':['rhel_07_stig_interactive_homedir_inifiles == expected_files']},'vars':{'expected_files':expected}}])
        assert changed == 0
for variables in ({**base,**flags}, {**base,**flags,'rhel_07_020710':True,'rhel7stig_disruption_high':False}):
    changed, _ = h.run(tasks, variables, [{'ansible.builtin.assert':{'that':['rhel_07_stig_interactive_homedir_inifiles is not defined']}}])
    assert changed == 0
print('PASS: source order, absolute flat paths, hidden regular files, all individual consumers, disable gates and repeat runs')
