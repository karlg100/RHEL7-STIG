"""Exercise actual daemon notifications with native parsers and isolated service recorders."""
from harness import Harness

h = Harness()
# Record only service activation; never start daemons or access host namespaces.
recorder = '''#!/bin/sh
case "$1" in
status) exit 0 ;;
restart|start|stop|reload) echo "$(basename "$0") $1" >> /tmp/activation-events; exit 0 ;;
esac
exit 0
'''
for daemon in ('auditd','rsyslog','sssd'):
    h.command('sh','-c','printf "%s" "$1" > "$2"; chmod 0755 "$2"','fixture',recorder,'/etc/init.d/'+daemon)
# A deterministic active-service observation exercises the existing SSSD block gate.
h.command('sh','-c','printf "%s" "$1" > /usr/local/bin/systemctl; chmod 0755 /usr/local/bin/systemctl','fixture','#!/bin/sh\nif [ "$1" = status ]; then echo " Active: active (running)"; exit 0; fi\nexit 1\n')
controls = ['030300','030310','030320','030321','030330','030340','030350','031000','031010','040180']
base = {'ansible_service_mgr':'sysvinit','ansible_facts':{'service_mgr':'sysvinit'},'rhel7stig_system_is_container':False,'rhel7stig_system_is_chroot':False,'rhel7stig_skip_for_travis':False,'rhel7stig_audisp_remote_server':'192.0.2.1','rhel7stig_audisp_disk_full_action':'single','rhel7stig_audisp_network_failure_action':'single','rhel7stig_auditd_mail_acct':'security','rhel7stig_log_aggregation_port':'@@','rhel7stig_log_aggregation_server':'192.0.2.2','rhel_07_040200_cabundle_path':'/etc/pki/tls/certs/ca-bundle.crt','rhel7stig_system_is_log_aggregator':False}

def setup():
    h.command('sh','-c','mkdir -p /etc/audisp /etc/audit /etc/sssd /var/lib/sss/db; : > /tmp/activation-events; printf "%s" "$1" > /etc/audisp/audisp-remote.conf; printf "%s" "$2" > /etc/audit/auditd.conf; printf "%s" "$3" > /etc/rsyslog.conf; printf "%s" "$4" > /etc/sssd/sssd.conf; chmod 0600 /etc/sssd/sssd.conf','fixture','remote_server = 192.0.2.9\nenable_krb5 = no\ndisk_full_action = ignore\nnetwork_failure_action = ignore\n','space_left = 100\nspace_left_action = syslog\naction_mail_acct = root\n','$ModLoad imuxsock\n$ModLoad imtcp\n$InputTCPServerRun 514\n*.* /var/log/messages\n','[sssd]\nservices = nss, pam\ndomains = example\n[domain/example]\nid_provider = ldap\nldap_uri = ldap://127.0.0.1\nldap_search_base = dc=example,dc=test\n')

def events():
    return h.command('cat','/tmp/activation-events').splitlines()

for control in controls:
    setup()
    tasks = h.tasks('tasks/fix-cat2.yml', lambda t:'RHEL-07-'+control in t.get('name',''))
    expected = 'auditd' if control.startswith('030') else 'rsyslog' if control.startswith('031') else 'sssd'
    variables = {**base,**{'rhel_07_'+c:False for c in controls},'rhel_07_040190':False,'rhel_07_040200':False,'rhel_07_'+control:True}
    changed, _ = h.run(tasks, variables)
    expected_events = [expected+' restart'] if expected == 'auditd' else [expected+' stop', expected+' start']
    assert events() == expected_events, 'Changed configuration must activate exactly its own daemon: '+control
    assert changed > 0
    h.command('sh','-c',': > /tmp/activation-events')
    changed, _ = h.run(tasks, variables)
    assert changed == 0 and events() == [], 'Unchanged configuration must not reactivate its daemon'
    setup()
    changed, _ = h.run(tasks, {**variables,'rhel_07_'+control:False})
    assert changed == 0 and events() == []
for control in ('030300','031000','040180'):
    tasks = h.tasks('tasks/fix-cat2.yml', lambda t:'RHEL-07-'+control in t.get('name',''))
    for gate in ('rhel7stig_system_is_container','rhel7stig_system_is_chroot','rhel7stig_skip_for_travis'):
        setup()
        changed, _ = h.run(tasks, {**base,'rhel_07_'+control:True,gate:True})
        assert changed > 0 and events() == [], 'Activation must respect '+gate
# Parser failure must stop activation; the native parsers are not replaced.
for control, invalid_path, invalid_line in (
    ('031000','/etc/rsyslog.conf','invalid_directive = not valid rsyslog syntax'),
    ('040180','/etc/sssd/sssd.conf','[invalid section without closing bracket'),
):
    import contextlib
    import io
    setup()
    h.command('sh','-c','printf "%s\\n" "$1" >> "$2"','fixture',invalid_line,invalid_path)
    tasks = h.tasks('tasks/fix-cat2.yml', lambda t:'RHEL-07-'+control in t.get('name',''))
    output = io.StringIO()
    try:
        with contextlib.redirect_stdout(output):
            h.run(tasks, {**base,'rhel_07_'+control:True})
    except AssertionError:
        assert 'RUNNING HANDLER' in output.getvalue() and 'validate ' in output.getvalue()
        print(output.getvalue())
    else:
        raise AssertionError('Native validation must reject invalid configuration')
    assert events() == [], 'Invalid configuration must never activate a service'
print('PASS: isolated notifications, native parsers and invalid-config refusal, repeat runs, disabled controls and activation guards')
