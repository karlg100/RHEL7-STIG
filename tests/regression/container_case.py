"""Run selected role tasks in an explicitly labelled disposable Podman container."""
import argparse
import copy
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import yaml


class Case:
    def __init__(self):
        parser = argparse.ArgumentParser()
        parser.add_argument('--role', type=Path, required=True)
        parser.add_argument('--container', required=True)
        self.args = parser.parse_args()
        inspection = json.loads(subprocess.check_output(['podman', 'inspect', self.args.container]))[0]
        if inspection['Config'].get('Labels', {}).get('rhel7-stig.regression') != 'true':
            raise SystemExit('Refusing a container without rhel7-stig.regression=true')
        if not inspection['State']['Running']:
            raise SystemExit('The disposable test container must be running')
        self.cid = inspection['Id']
        self.role = self.args.role.resolve()

    def source(self, path):
        return yaml.safe_load((self.role / path).read_text())

    def controls(self, path, control):
        return copy.deepcopy([t for t in self.source(path) if control in t.get('tags', [])])

    def exec(self, *args, input=None, check=True):
        result = subprocess.run(['podman', 'exec', '-i', self.cid, *args], input=input,
                                text=True, capture_output=True, check=False)
        if check and result.returncode:
            raise AssertionError(result.stderr or result.stdout)
        return result

    def write(self, path, content, mode='0644'):
        self.exec('mkdir', '-p', str(Path(path).parent))
        self.exec('sh', '-c', 'cat > "$1"; chmod "$2" "$1"', 'fixture', path, mode, input=content)

    def read(self, path):
        return self.exec('cat', path).stdout

    def exists(self, path):
        return self.exec('test', '-e', path, check=False).returncode == 0

    def run(self, tasks, variables=None, handlers=True, fail=False, check=False, tags=(), skip_tags=()):
        variables = variables or {}
        combined = self.source('defaults/main.yml')
        combined.update(self.source('vars/main.yml'))
        combined.update({'ansible_python_interpreter': '/usr/bin/python',
                         'rhel7stig_system_is_container': False,
                         'rhel7stig_system_is_chroot': False,
                         'rhel7stig_skip_for_travis': False,
                         'rhel7stig_workaround_for_disa_benchmark': False,
                         'ansible_distribution_version': '7.9'})
        combined.update(variables)
        with tempfile.TemporaryDirectory(prefix='rhel7-stig-case-') as temp:
            p = Path(temp)
            play = [{'name': 'Focused role regression', 'hosts': 'fixture', 'gather_facts': False,
                     'vars': combined, 'tasks': tasks}]
            if handlers:
                play[0]['handlers'] = self.source('handlers/main.yml')
            (p/'play.yml').write_text(yaml.safe_dump(play, sort_keys=False))
            (p/'inventory.yml').write_text(yaml.safe_dump({'all': {'hosts': {'fixture': {
                'ansible_connection': 'containers.podman.podman', 'ansible_host': self.cid}}}}))
            (p/'ansible.cfg').write_text('[defaults]\nretry_files_enabled=False\n')
            env = dict(os.environ, ANSIBLE_CONFIG=str(p/'ansible.cfg'), ANSIBLE_NOCOLOR='1',
                       ANSIBLE_LOCAL_TEMP=str(p/'tmp'))
            command = ['ansible-playbook', '-i', str(p/'inventory.yml'), str(p/'play.yml')]
            if check:
                command.append('--check')
            if tags:
                command += ['--tags', ','.join(tags)]
            if skip_tags:
                command += ['--skip-tags', ','.join(skip_tags)]
            result = subprocess.run(command, text=True, capture_output=True, env=env)
            print(result.stdout, end='')
            print(result.stderr, end='')
            if (result.returncode != 0) != fail:
                raise AssertionError('Unexpected Ansible exit status: %s' % result.returncode)
            return result.stdout

    @staticmethod
    def unchanged(output):
        assert re.search(r'fixture\s+:.*changed=0\b', output), 'Repeat run changed the fixture'


def restrict(block, predicate):
    """Keep the source block's gates while selecting its actual child tasks."""
    result = copy.deepcopy(block)
    result['block'] = [t for t in result['block'] if predicate(t)]
    return result
