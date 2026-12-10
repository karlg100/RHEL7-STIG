from container_case import Case

c=Case()
# These executables record command requests; they never change kernel mounts.
for name in ['mount','umount']:
    c.write('/usr/bin/'+name, '#!/bin/sh\nprintf "%s\\n" "'+name+' $*" >> /tmp/mount-calls\nexit 0\n','0755')
discovery=[t for t in c.source('tasks/prelim.yml') if t.get('name')=='PRELIM | AUDIT | Create list of mount points']
tasks=discovery+c.controls('tasks/fix-cat2.yml','RHEL-07-021020')+c.controls('tasks/fix-cat2.yml','RHEL-07-021021')
# Existing container mountpoints let the real module exercise remount/fstab
# idempotence without requiring privileges or fabricating kernel mount state.
facts=[{'mount':'/dev','device':'server:/first','fstype':'nfs','options':'rw,suid,exec,hard,_netdev'},
       {'mount':'/dev/shm','device':'server:/second','fstype':'nfs4','options':'rw,nosuid,noexec,vers=4.1'},
       {'mount':'/dev/pts','device':'local','fstype':'ext4','options':'rw'}]
# Native Ansible tag selection must not activate the unselected sibling even
# while both control variables retain their default true values.
for tags, skip_tags, expected in [
    (['RHEL-07-021020'], [], {'nosuid', 'exec'}),
    (['RHEL-07-021021'], [], {'suid', 'noexec'}),
    ([], ['RHEL-07-021021'], {'nosuid', 'exec'}),
    ([], ['RHEL-07-021020'], {'suid', 'noexec'}),
]:
    c.write('/etc/fstab', '')
    c.run(tasks, {'ansible_facts': {'mounts': facts}}, tags=tags, skip_tags=skip_tags)
    rows = [line.split() for line in c.read('/etc/fstab').splitlines() if line.strip()]
    first = next(row for row in rows if row[1] == '/dev')
    options = set(first[3].split(','))
    assert options & {'suid', 'nosuid', 'exec', 'noexec'} == expected, (tags, skip_tags, options)
    print('Passed actual tag selection:', tags, skip_tags)

for nosuid,noexec in [(True,True),(True,False),(False,True),(False,False)]:
    c.write('/etc/fstab','')
    c.exec('rm','-f','/tmp/mount-calls')
    values={'ansible_facts':{'mounts':facts},'rhel_07_021020':nosuid,'rhel_07_021021':noexec}
    c.run(tasks,values)
    lines=[line.split() for line in c.read('/etc/fstab').splitlines() if line.strip() and not line.startswith('#')]
    if not (nosuid or noexec):
        assert not lines and not c.exists('/tmp/mount-calls')
        continue
    assert len(lines)==2,lines
    first=next(row for row in lines if row[1]=='/dev')
    second=next(row for row in lines if row[1]=='/dev/shm')
    assert first[:3]==['server:/first','/dev','nfs']
    assert second[:3]==['server:/second','/dev/shm','nfs4']
    options=first[3].split(',')
    assert {'rw','hard','_netdev'} <= set(options)
    assert ('nosuid' in options)==nosuid and ('suid' in options)!=nosuid
    assert ('noexec' in options)==noexec and ('exec' in options)!=noexec
    assert 'vers=4.1' in second[3].split(',')
    calls=c.read('/tmp/mount-calls')
    assert 'remount' in calls
    # A subsequent play gathers the options now active after remediation.
    current = {row[1]: row[3] for row in lines}
    repeat_values = dict(values, ansible_facts={'mounts': [dict(f, options=current.get(f['mount'], f['options'])) for f in facts]})
    c.unchanged(c.run(tasks,repeat_values))
    assert c.read('/tmp/mount-calls')==calls
print('PASS: real tag/skip-tag isolation, NFS/NFS4 records/options, combined controls, exception gate, refreshed-fact repeat and disabled')
