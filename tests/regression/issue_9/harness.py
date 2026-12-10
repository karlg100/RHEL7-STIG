"""Execute selected, unmodified role task objects in an explicit disposable container."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile

import yaml


class Harness:
    def __init__(self):
        parser = argparse.ArgumentParser()
        parser.add_argument('--container', required=True)
        parser.add_argument('--role', type=Path, default=Path(__file__).resolve().parents[3])
        args = parser.parse_args()
        self.container = args.container
        self.role = args.role.resolve()
        inspection = json.loads(subprocess.check_output(['podman', 'inspect', self.container], text=True))[0]
        assert inspection['State']['Running'], 'Container must already be running'
        assert not inspection.get('Mounts'), 'Use a disposable container without host mounts'

    def command(self, *args):
        return subprocess.check_output(['podman', 'exec', self.container, *args], text=True)

    def tasks(self, filename, predicate):
        selected = [task for task in yaml.safe_load((self.role / filename).read_text()) if predicate(task)]
        assert selected, 'Task selection must match the real role'
        return selected

    def run(self, tasks, variables=None, assertions=None, check=False, tags=None):
        with tempfile.TemporaryDirectory(prefix='rhel7-regression-') as tmp:
            root = Path(tmp)
            role = root / 'selected_role'
            (role / 'tasks').mkdir(parents=True)
            (role / 'tasks/main.yml').write_text(yaml.safe_dump(tasks, sort_keys=False))
            for name in ('templates', 'files', 'defaults', 'vars'):
                if (self.role / name).exists():
                    (role / name).symlink_to(self.role / name, target_is_directory=True)
            play = [{'name': 'Focused role regression', 'hosts': 'test', 'gather_facts': False,
                     'vars': variables or {}, 'tasks': [{'ansible.builtin.include_role': {'name': str(role)}, 'tags': ['always']}],
                     'post_tasks': assertions or []}]
            (root / 'play.yml').write_text(yaml.safe_dump(play, sort_keys=False))
            inventory = {'all': {'hosts': {'test': {'ansible_host': self.container,
                         'ansible_connection': 'containers.podman.podman',
                         'ansible_python_interpreter': '/usr/bin/python'}}}}
            (root / 'inventory.json').write_text(json.dumps(inventory))
            env = os.environ.copy()
            env['ANSIBLE_NOCOLOR'] = '1'
            env['ANSIBLE_LOCAL_TEMP'] = str(root / 'ansible-tmp')
            command = ['ansible-playbook', '-i', str(root / 'inventory.json'), str(root / 'play.yml')]
            if check:
                command.append('--check')
            if tags:
                command += ['--tags', tags]
            result = subprocess.run(command, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
            print(result.stdout, flush=True)
            assert result.returncode == 0, 'Actual role tasks failed'
            changed = re.search(r'changed=(\d+)', result.stdout)
            assert changed, 'Missing play recap'
            return int(changed[1]), result.stdout
