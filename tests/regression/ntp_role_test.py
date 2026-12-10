"""Run focused role controls against an existing disposable EL7 container.

Requires Python 3, PyYAML, ansible-core <= 2.16 and containers.podman on the
controller. The container must have Python 2.7 and the test's native packages.
The caller creates/destroys the container; this helper never changes its host.
"""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile


class RoleTest:
    def __init__(self, script):
        parser = argparse.ArgumentParser()
        parser.add_argument('--container', required=True)
        parser.add_argument('--role', type=Path, default=Path(script).resolve().parents[2])
        self.args = parser.parse_args()
        self.role = self.args.role.resolve()
        self.container = self.args.container
        self.sequence = 0

    def exec(self, *command, check=True, input=None):
        result = subprocess.run(['podman', 'exec', '-i', self.container, *command],
                                input=input, text=True, capture_output=True)
        if check and result.returncode:
            raise AssertionError(f'{command!r}: {result.returncode}\n{result.stdout}\n{result.stderr}')
        return result

    def write(self, path, content, mode='0644'):
        self.exec('mkdir', '-p', str(Path(path).parent))
        self.exec('sh', '-c', 'cat > "$1" && chmod "$2" "$1"', 'fixture', path, mode, input=content)

    def read(self, path):
        return self.exec('cat', path).stdout

    def run(self, name, controls, variables=None, task_files=None, environment=None,
            handlers=None, expect_failure=False, template=None):
        self.sequence += 1
        with tempfile.TemporaryDirectory(prefix='rhel7-regression-') as directory:
            directory = Path(directory)
            inventory = {'all': {'hosts': {self.container: {
                'ansible_connection': 'containers.podman.podman',
                'ansible_python_interpreter': '/usr/bin/python2.7',
            }}}}
            play = {'name': name, 'hosts': 'all', 'gather_facts': True,
                    'gather_subset': ['min'], 'vars': variables or {},
                    'pre_tasks': [{'name': 'Read native package state',
                                   'ansible.builtin.package_facts': {'manager': 'auto'},
                                   'tags': ['always']}], 'tasks': []}
            if environment:
                play['environment'] = environment
            if handlers:
                play['handlers'] = handlers
            if template:
                play['vars_files'] = [str(self.role / 'defaults/main.yml')]
                play['tasks'].append({'name': 'Render the actual role template',
                    'ansible.builtin.template': {'src': str(self.role / 'templates' / template[0]),
                                               'dest': template[1], 'mode': '0644'},
                    'tags': ['always']})
            else:
                for task_file in task_files or ['fix-cat2']:
                    play['tasks'].append({'name': 'Run actual role controls',
                        'ansible.builtin.import_role': {'name': str(self.role),
                                                      'tasks_from': task_file}})
            if handlers:
                fixture = directory / 'handler_fixture'
                (fixture / 'handlers').mkdir(parents=True)
                (fixture / 'tasks').mkdir()
                (fixture / 'handlers/main.yml').write_text(json.dumps(handlers))
                (fixture / 'tasks/main.yml').write_text('[]')
                play['tasks'].append({'name': 'Use explicit container-only service handlers',
                    'ansible.builtin.include_role': {'name': str(fixture)}, 'tags': ['always']})
            (directory / 'inventory.json').write_text(json.dumps(inventory))
            (directory / 'play.json').write_text(json.dumps([play]))
            env = dict(os.environ, ANSIBLE_NOCOLOR='1', ANSIBLE_STDOUT_CALLBACK='default',
                       ANSIBLE_DEPRECATION_WARNINGS='False', ANSIBLE_LOCAL_TEMP=str(directory / 'ansible'))
            command = ['ansible-playbook', '-i', str(directory / 'inventory.json'),
                       str(directory / 'play.json'), '--tags', ','.join(controls),
                       '--extra-vars', json.dumps(variables or {})]
            result = subprocess.run(command, text=True, capture_output=True, env=env)
            print(f'CASE {self.sequence}: {name}\n{result.stdout}{result.stderr}', flush=True)
            if expect_failure:
                assert result.returncode != 0, 'Expected task failure'
            else:
                assert result.returncode == 0, f'Role execution failed: {result.returncode}'
            matches = re.findall(r'changed=(\d+)', result.stdout)
            return result.stdout, int(matches[-1]) if matches else None

    @staticmethod
    def unchanged(result):
        assert result[1] == 0, f'Expected unchanged run, got {result[1]} changed tasks'
