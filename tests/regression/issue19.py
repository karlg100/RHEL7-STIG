from container_case import Case, restrict

c = Case()
c.write('/usr/sbin/aide', '''#!/bin/sh
printf 'started\\n' >> /tmp/aide-runs
sleep 2
if test -e /tmp/aide-fail; then exit 7; fi
printf 'complete database\\n' > "${3#database_out=file:}"
''','0755')
block=next(t for t in c.controls('tasks/prelim.yml','RHEL-07-020030')
           if any(child.get('register')=='rhel7stig_aide_db_status' for child in t.get('block',[])))
tasks=[restrict(block,lambda t:t.get('register')=='rhel7stig_aide_db_status')]
values={'rhel7stig_wait_for_aide_init':False,'rhel7stig_aide_init_poll':0,
        'rhel7stig_aide_init_timeout':20,'rhel7stig_aide_temp_db_file':'/tmp/aide.new',
        'rhel7stig_aide_db_file':'/tmp/aide.db'}
c.exec('rm','-f','/tmp/aide.db','/tmp/aide.new','/tmp/aide-fail','/tmp/aide-runs')
c.run(tasks,values)
assert c.read('/tmp/aide.db')=='complete database\n'
assert c.read('/tmp/aide-runs').splitlines()==['started']
c.unchanged(c.run(tasks,values))
assert c.read('/tmp/aide-runs').splitlines()==['started']
# Trigger the actual initialization handler independently to exercise failure
# while a previous live database exists; no AIDE implementation is reproduced.
trigger=[{'name':'Notify initialization for changed input','ansible.builtin.debug':{'msg':'fixture'},
          'changed_when':True,'notify':'{{ rhel7stig_aide_handler }}'}]
c.write('/tmp/aide.db','previous database\n')
c.write('/tmp/aide.new','stale temporary database\n')
c.write('/tmp/aide-fail','fail\n')
c.run(trigger,dict(values,rhel7stig_aide_db_status={'stat':{'exists':True}}),fail=True)
assert c.read('/tmp/aide.db')=='previous database\n'
c.exec('rm','-f','/tmp/aide-fail')
c.run(trigger,dict(values,rhel7stig_aide_db_status={'stat':{'exists':True}},rhel7stig_overwrite_aide_db=False))
assert c.read('/tmp/aide.db')=='previous database\n'
c.exec('rm','-f','/tmp/aide.db','/tmp/aide-runs')
disabled=dict(values,**{k:False for k in ['rhel_07_020030','rhel_07_020040','rhel_07_021600','rhel_07_021610','rhel_07_021620']})
c.unchanged(c.run(tasks,disabled))
assert not c.exists('/tmp/aide-runs')
print('PASS: delayed init, successful promotion, failure preserves live DB, no-overwrite, repeat and disabled')
