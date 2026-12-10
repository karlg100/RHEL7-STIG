"""Exercise the complete role entry path against explicitly supplied EL7 containers."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

import yaml


def command(container, *args):
    return subprocess.check_output(['podman', 'exec', container, *args], text=True)


def snapshot(container):
    # Audit variables/results are expected writes; protected configuration and RPMs are not.
    return command(container, 'sh', '-c',
                   "find /etc -printf '%p %y %m %U %G %l\\n' | sort; "
                   'find /etc -type f -print0 | sort -z | xargs -0 sha256sum; rpm -qa | sort')


parser = argparse.ArgumentParser()
parser.add_argument('--container', required=True)
parser.add_argument('--peer', required=True, help='Second disposable container for mixed-host testing')
parser.add_argument('--role', type=Path, default=Path(__file__).resolve().parents[3])
parser.add_argument('--normal-only', action='store_true', help='Rerun only the full pre/post-audit comparison')
args = parser.parse_args()
role = args.role.resolve()
for container in (args.container, args.peer):
    inspected = json.loads(subprocess.check_output(['podman', 'inspect', container], text=True))[0]
    assert inspected['State']['Running'] and not inspected.get('Mounts')

runner = '''#!/bin/sh
set -eu
while getopts 'v:f:o:g:' option; do
    case "$option" in v) variables=$OPTARG;; f) format=$OPTARG;; o) output=$OPTARG;; esac
done
test -s "$variables"
test -f "$AUDIT_CONTENT_LOCATION/RHEL7-STIG-Audit/$AUDIT_FILE"
"$AUDIT_BIN" > "$output"
printf '%s\\n' "$variables" >> /opt/regression-audit/runs
'''
binary = '''#!/bin/sh
printf '%s\\n' '{"summary-line":"Count: 1, Failed: 0"}'
'''

with tempfile.TemporaryDirectory(prefix='rhel7-audit-only-') as temp:
    root = Path(temp)
    fixture = root / 'RHEL7-STIG-Audit'
    (fixture / 'vars').mkdir(parents=True)
    (fixture / 'vars/.keep').write_text('fixture\n')
    (fixture / 'goss.yml').write_text('command: {}\n')
    (fixture / 'run_audit.sh').write_text(runner)
    (fixture / 'run_audit.sh').chmod(0o755)
    (root / 'goss').write_text(binary)
    (root / 'goss').chmod(0o755)
    defaults = yaml.safe_load((role / 'defaults/main.yml').read_text())
    controls = {key: False for key in defaults if re.fullmatch(r'rhel_07_\d+', key)}
    base = dict(controls, rhel_07_020200=True, audit_only=True, setup_audit=False,
                run_audit=False, rhel7stig_ssh_required=False, rhel7stig_gui=False,
                rhel7stig_always_configure_dconf=False, rhel7stig_use_fips=False,
                rhel7stig_skip_reboot=True, rhel7stig_add_updated_repo=False,
                audit_conf_dest='/opt/regression-audit', audit_log_dir='/opt/regression-audit',
                audit_bin='/opt/regression-audit/goss',
                pre_audit_outfile='/opt/regression-audit/pre.json',
                post_audit_outfile='/opt/regression-audit/post.json',
                audit_vars_path='/opt/regression-audit/RHEL7-STIG-Audit/vars/test.yml',
                audit_content='copy', audit_conf_source=str(fixture),
                get_audit_binary_method='copy', audit_bin_copy_location=str(root / 'goss'))

    def prepare(container):
        command(container, 'sh', '-c', 'mkdir -p /opt/regression-audit; '
                "printf '[main]\\nclean_requirements_on_remove=0\\n' > /etc/yum.conf")
        subprocess.run(['podman', 'cp', str(fixture), container + ':/opt/regression-audit/'], check=True)
        subprocess.run(['podman', 'cp', str(root / 'goss'), container + ':/opt/regression-audit/goss'], check=True)
        command(container, 'sh', '-c', 'rm -f /opt/regression-audit/runs /opt/regression-audit/*.json /opt/regression-audit/continued')

    def run(label, variables=None, tags=None, skip_tags=None, peer=False, gather=False, success=True):
        print('\nCASE: ' + label, flush=True)
        host_vars = {'ansible_host': args.container, 'ansible_connection': 'containers.podman.podman',
                     'ansible_python_interpreter': '/usr/bin/python'}
        inventory = {'all': {'hosts': {'audit_target': host_vars}}}
        if peer:
            inventory['all']['hosts']['remediation_target'] = dict(host_vars, ansible_host=args.peer,
                                                                   audit_only=False)
        (root / 'inventory.json').write_text(json.dumps(inventory))
        values = dict(base, **(variables or {}))
        # Inventory must override the play's audit_only default for the mixed-host case.
        if peer:
            del values['audit_only']
            host_vars['audit_only'] = True
            (root / 'inventory.json').write_text(json.dumps(inventory))
        (root / 'vars.json').write_text(json.dumps(values))
        play = [{'name': label, 'hosts': 'all', 'gather_facts': gather,
                 'roles': [str(role)], 'post_tasks': [{'name': 'Following task remains host scoped',
                     'ansible.builtin.copy': {'content': 'continued\n', 'dest': '/opt/regression-audit/continued',
                                             'mode': '0600'}, 'tags': ['always']}]}]
        (root / 'play.yml').write_text(yaml.safe_dump(play, sort_keys=False))
        env = dict(os.environ, ANSIBLE_NOCOLOR='1', ANSIBLE_LOCAL_TEMP=str(root / 'tmp'))
        argv = ['ansible-playbook', '-i', str(root / 'inventory.json'), str(root / 'play.yml'),
                '-e', '@' + str(root / 'vars.json')]
        if tags:
            argv += ['--tags', tags]
        if skip_tags:
            argv += ['--skip-tags', skip_tags]
        result = subprocess.run(argv, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
        print(result.stdout, flush=True)
        assert (result.returncode == 0) == success, 'Unexpected actual-role exit status'
        return result.stdout

    if not args.normal_only:
        prepare(args.container)
        before = snapshot(args.container)
        run('Audit-only with setup disabled and selected control tag', tags='RHEL-07-020200', gather=True)
        assert snapshot(args.container) == before, 'audit_only modified protected configuration or RPMs'
        assert command(args.container, 'cat', '/opt/regression-audit/pre.json').strip().endswith('0"}')
        assert command(args.container, 'cat', '/opt/regression-audit/runs').count('\n') == 1
        assert command(args.container, 'sh', '-c', 'test ! -e /opt/regression-audit/continued; echo $?').strip() == '0'

        for repeat in range(2):
            output = run('Full audit-only entry, minimum facts, remediation prerequisites enabled',
                         {'rhel7stig_add_updated_repo': True, 'rhel_07_010481': True,
                          'rhel_07_010340': True, 'ansible_env': {'SUDO_USER': 'missing-regression-user'}})
            assert snapshot(args.container) == before
            assert 'Check password set' not in output and 'Check rhel7stig_bootloader_password_hash' not in output
            assert 'PRELIM | Check required packages' not in output
        assert command(args.container, 'cat', '/opt/regression-audit/runs').count('\n') == 3

        for missing in ('goss', 'RHEL7-STIG-Audit/run_audit.sh', 'RHEL7-STIG-Audit/goss.yml',
                        'RHEL7-STIG-Audit/vars'):
            path = '/opt/regression-audit/' + missing
            command(args.container, 'mv', path, path + '.saved')
            output = run('Missing installed dependency: ' + missing, success=False)
            assert 'Audit requires an executable binary' in output
            command(args.container, 'mv', path + '.saved', path)
            assert snapshot(args.container) == before
        command(args.container, 'chmod', '0644', '/opt/regression-audit/goss')
        output = run('Non-executable installed audit binary', success=False)
        assert 'Audit requires an executable binary' in output
        command(args.container, 'chmod', '0755', '/opt/regression-audit/goss')

        command(args.container, 'rm', '-rf', '/opt/regression-audit/RHEL7-STIG-Audit', '/opt/regression-audit/goss')
        run('Provision only requested audit fixtures under selected tag', {'setup_audit': True}, tags='RHEL-07-020200')
        assert snapshot(args.container) == before
        binary_before = command(args.container, 'sha256sum', '/opt/regression-audit/goss')
        output = run('Repeat provisioned audit-only', {'setup_audit': True})
        assert snapshot(args.container) == before
        assert binary_before == command(args.container, 'sha256sum', '/opt/regression-audit/goss')
        assert 'changed=1 ' in output, 'Only the audit execution should report changed on repeat'

        # Explicitly skipping always must still never turn audit-only into remediation.
        run('Skipping always cannot enable remediation', tags='RHEL-07-020200', skip_tags='always', gather=True)
        assert snapshot(args.container) == before

        prepare(args.peer)
        run('Audit-only ends only its host in a mixed-mode play', tags='RHEL-07-020200', peer=True, gather=True)
        assert snapshot(args.container) == before
        assert 'clean_requirements_on_remove=1' in command(args.peer, 'cat', '/etc/yum.conf')
        assert command(args.peer, 'cat', '/opt/regression-audit/continued') == 'continued\n'

        prepare(args.container)
        output = run('Normal mode still remediates', {'audit_only': False}, tags='RHEL-07-020200', gather=True)
        assert 'clean_requirements_on_remove=1' in command(args.container, 'cat', '/etc/yum.conf')
        output = run('Normal remediation repeat', {'audit_only': False}, tags='RHEL-07-020200', gather=True)
        assert 'changed=0 ' in output, 'Ordinary remediation must be idempotent'

    prepare(args.container)
    output = run('Normal pre/post audits use preinstalled content without setup',
                 {'audit_only': False, 'run_audit': True, 'rhel7stig_dconf_available': False,
                  'rhel7stig_has_dconf_command': False}, gather=True)
    assert 'clean_requirements_on_remove=1' in command(args.container, 'cat', '/etc/yum.conf')
    assert command(args.container, 'cat', '/opt/regression-audit/runs').count('\n') == 2
    assert command(args.container, 'cat', '/opt/regression-audit/continued') == 'continued\n'

print('PASS: ordinary pre/post audits with preinstalled content' if args.normal_only else
      'PASS: actual role audit-only isolation, setup, dependencies, tags, mixed hosts, and normal remediation')
