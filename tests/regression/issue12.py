import json
from container_case import Case

c = Case()
tasks = c.controls('tasks/fix-cat2.yml', 'RHEL-07-910055')
def properties(path):
    text=c.exec('python', '-c', 'import os,json,sys; s=os.stat(sys.argv[1]); print(json.dumps([s.st_uid,s.st_gid,s.st_mode & 4095]))', path).stdout
    return json.loads(text)
for folder in ['/var/log/audit', '/var/log/custom-audit']:
    c.write('/etc/audit/auditd.conf', '# audit destination\n  log_file = '+folder+'/audit.log\n')
    for suffix,mode in [('', '0600'),('.1','0400'),('.2','0777'),('.3','0200'),('.4','4600')]:
        c.write(folder+'/audit.log'+suffix, 'audit fixture\n', mode)
        c.exec('chown','1001:1002',folder+'/audit.log'+suffix)
    # Setuid after chown so the restrictive-mode test covers special bits too.
    c.exec('chmod','4600',folder+'/audit.log.4')
    c.write(folder+'/unrelated.txt','leave unchanged\n','0644')
    c.exec('chown','1001:1002',folder+'/unrelated.txt')
    c.run(tasks)
    expected={'':0o600,'.1':0o400,'.2':0o600,'.3':0o200,'.4':0o600}
    for suffix,mode in expected.items():
        assert properties(folder+'/audit.log'+suffix)==[0,0,mode], (folder,suffix,properties(folder+'/audit.log'+suffix))
    assert properties(folder+'/unrelated.txt')==[1001,1002,0o644]
    c.unchanged(c.run(tasks))
c.exec('rm','-f','/etc/audit/auditd.conf')
c.unchanged(c.run(tasks, {'rhel_07_910055':False}))
c.run(tasks, fail=True)
print('PASS: owner/group independent of mode, custom/rotated logs, stricter modes, repeat and disabled')
