"""Execute actual discovery in source order, isolating independent home lookup."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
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
# Isolate the independent malformed lookup command with a container-only getent
# executable. Execute the actual lookup task, home fact, and file discovery under
# Ansible's tag filtering, so neither producer can silently disappear.
h.command('sh', '-c', """cat > /usr/local/bin/getent <<'EOF'
#!/bin/sh
printf '%s\\n' "$*" >> /tmp/ini-regression/getent-calls
printf '%s\\n' 'fixture-a:x:1000:1000::/tmp/ini-regression/a:/bin/bash' 'fixture-b:x:1001:1001::/tmp/ini-regression/b:/bin/bash'
EOF
chmod 0755 /usr/local/bin/getent
rm -f /tmp/ini-regression/getent-calls
""")
tagged_tasks = h.tasks('tasks/prelim.yml', lambda t: 'Gather local interactive user directories' in t.get('name', '') or 'Find ini files for interactive users' in t.get('name', '') or any(k in t.get('ansible.builtin.set_fact', {}) for k in ('rhel_07_stig_interactive_homedir_results', 'rhel_07_stig_interactive_homedir_inifiles')))
for _ in range(2):
    changed, output = h.run(tagged_tasks, {**flags, 'rhel_07_021040': True, 'rhel7stig_disruption_high': False},
        [{'ansible.builtin.assert': {'that': [
            'rhel_07_stig_interactive_homedir_results == expected_homes',
            'rhel_07_stig_interactive_homedir_inifiles == expected_files']},
          'vars': {'expected_homes': ['/tmp/ini-regression/a', '/tmp/ini-regression/b'], 'expected_files': expected},
          'tags': ['always']}], tags='RHEL-07-021040')
    assert changed == 0
    assert 'Gather local interactive user directories' in output
assert h.command('cat', '/tmp/ini-regression/getent-calls').count('\n') == 2
print('PASS: source order, absolute paths, individual consumers, gates, real tag selection, producers and repeat runs')
