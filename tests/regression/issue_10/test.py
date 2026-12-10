"""Exercise actual ownership controls against dotfiles, descendants and exceptions."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from harness import Harness

h = Harness()
h.command('sh','-c','getent group ownreg >/dev/null || groupadd -g 2000 ownreg; getent group otherreg >/dev/null || groupadd -g 2001 otherreg; getent group suppreg >/dev/null || groupadd -g 2002 suppreg; getent group badreg >/dev/null || groupadd -g 2003 badreg; id ownreg >/dev/null 2>&1 || useradd -u 2000 -g 2000 -G 2002 -d /home/ownreg ownreg; id otherreg >/dev/null 2>&1 || useradd -u 2001 -g 2001 -M otherreg')
record = {'id':'ownreg','uid':2000,'gid':2000,'dir':'/home/ownreg','shell':'/bin/bash'}
base = {'rhel7stig_passwd':[record],'rhel7stig_interactive_uid_start':1000,'rhel7stig_int_gid':1000}

def setup():
    h.command('sh','-c','rm -rf /home/ownreg; mkdir -p /home/ownreg/nested /home/ownreg/orphandir; touch /home/ownreg/.bad /home/ownreg/bad /home/ownreg/nested/bad /home/ownreg/.root /home/ownreg/rootplain /home/ownreg/nested/.other /home/ownreg/.allowed /home/ownreg/supplemental; chown -R 2000:2000 /home/ownreg; chown 0:0 /home/ownreg/.root /home/ownreg/rootplain; chown 2001:2001 /home/ownreg/nested/.other; chgrp 2002 /home/ownreg/supplemental')

def metadata():
    return h.command('sh','-c',"find /home/ownreg -printf '%p %U %G\\n' | sort")

def owner(path):
    return h.command('stat','-c','%u:%g','/home/ownreg/'+path).strip()

for control in ('020660','020670','020690','020700'):
    setup()
    if control == '020660':
        h.command('chown','65000','/home/ownreg/.bad','/home/ownreg/bad','/home/ownreg/nested/bad','/home/ownreg/orphandir')
    elif control == '020670':
        h.command('chgrp','2003','/home/ownreg/.bad','/home/ownreg/bad','/home/ownreg/nested/bad','/home/ownreg/orphandir')
    elif control == '020690':
        h.command('chown','2001','/home/ownreg/.bad')
    else:
        h.command('chgrp','2003','/home/ownreg/.bad')
    tasks = h.tasks('tasks/fix-cat2.yml', lambda t: 'RHEL-07-'+control in t.get('name',''))
    key = 'rhel_07_'+control
    before = metadata()
    changed, _ = h.run(tasks, {**base,key:False})
    assert changed == 0 and metadata() == before
    changed, _ = h.run(tasks, {**base,key:True})
    assert changed > 0
    assert owner('.bad') == '2000:2000', 'Offending top-level dotfile must be corrected'
    if control == '020660':
        assert all(owner(p).split(':')[0] == '2000' for p in ('bad','nested/bad','orphandir'))
        assert owner('nested/.other').split(':')[0] == '2001', 'A different valid owner is permitted'
        assert owner('.root').split(':')[0] == '0'
    elif control == '020670':
        assert all(owner(p).split(':')[1] == '2000' for p in ('bad','nested/bad','orphandir'))
        assert owner('supplemental').split(':')[1] == '2002', 'Supplementary membership is permitted'
    else:
        assert owner('.root') == '0:0', 'Root ownership is permitted for initialization files'
        assert owner('rootplain') == '0:0', 'Unrelated non-initialization files must not be selected'
        assert owner('nested/.other') == '2001:2001', 'Nested files are outside the initialization-file selector'
    changed, _ = h.run(tasks, {**base,key:True})
    assert changed == 0, 'Repeat run must be unchanged'
print('PASS: all four controls, offending dotfiles/directories/descendants, valid owners, supplementary groups, root exceptions, disabled controls and idempotence')
