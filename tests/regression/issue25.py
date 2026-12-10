"""Exercise the real audit template and task using selected role policy inputs."""
import yaml

from container_case import Case

c = Case()
destination = '/tmp/rhel7-stig-audit-vars.yml'
tasks = c.controls('tasks/pre_remediation_audit.yml', 'goss_template')
assert len(tasks) == 1
# Bind the existing task's relative template name to the tested role revision.
tasks[0]['ansible.builtin.template']['src'] = str(c.role / 'templates/ansible_vars_goss.yml.j2')
values = c.source('vars/CentOS.yml')
values.update(c.source('vars/audit.yml'))
# The preliminary boot discovery normally supplies this fact.
values.update({'ansible_distribution': 'CentOS', 'rhel7stig_legacy_boot': True,
               'audit_vars_path': destination, 'run_audit': True})

c.exec('rm', '-f', destination)
c.unchanged(c.run(tasks, dict(values, run_audit=False), handlers=False))
assert not c.exists(destination), 'Disabled auditing created the variables file'

# Establish the mandatory threshold using the actual remediation task.
c.write('/etc/audit/auditd.conf', 'space_left = 250\n')
c.run(c.controls('tasks/fix-cat2.yml', 'RHEL-07-030330'), {'rhel7stig_system_is_container': True})
threshold = c.read('/etc/audit/auditd.conf').strip().split(' = ')[1]
assert threshold == '25%'

keys = ['benchmark_version', 'rhel7stig_unnecessary_accounts',
        'rhel7stig_audisp_disk_full_action', 'rhel7stig_audisp_network_failure_action',
        'rhel7stig_firewall_service']
defaults = c.source('defaults/main.yml')
scenarios = [
    ('defaults', {}),
    ('overrides', {'benchmark_version': 'v3r15-custom',
                   'rhel7stig_unnecessary_accounts': ['games'],
                   'rhel7stig_audisp_disk_full_action': 'halt',
                   'rhel7stig_audisp_network_failure_action': 'single',
                   'rhel7stig_firewall_service': 'iptables'}),
    ('empty accounts and string metadata', {'rhel7stig_unnecessary_accounts': [],
                                            'benchmark_version': '3.15'}),
]
failures = []
for label, overrides in scenarios:
    selected = dict(values, **overrides)
    c.run(tasks, selected, handlers=False)
    content = c.read(destination)
    rendered = yaml.safe_load(content)
    expected = dict(defaults, **overrides)
    for key in keys:
        if rendered[key] != expected[key] or type(rendered[key]) is not type(expected[key]):
            failures.append('%s: %s expected %r, got %r' % (label, key, expected[key], rendered[key]))
    if rendered['rhel7stig_auditd_space_left'] != threshold:
        failures.append('%s: audit threshold differs from the remediation value' % label)
    assert c.exec('stat', '-c', '%a', destination).stdout.strip() == '600'
    c.unchanged(c.run(tasks, selected, handlers=False))
    c.unchanged(c.run(tasks, dict(selected, run_audit=False), handlers=False))
    assert c.read(destination) == content, 'Disabled auditing rewrote the variables file'
    print('Checked complete template: ' + label)
assert not failures, '\n'.join(failures)
print('PASS: default/selected policies, empty account list, metadata types, mandatory threshold, repeat and disabled audit')
