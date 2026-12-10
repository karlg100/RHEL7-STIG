# Current audit summary regression

Run only against a disposable EL7 container using an Ansible controller that supports its Python version:

```sh
ansible-playbook -i "$CONTAINER," -c containers.podman.podman \
  -e ansible_python_interpreter=/usr/bin/python tests/regression/issue_20/run.yml
```

The test invokes the actual post-audit task file with a deterministic audit-command fixture, then checks two consecutive output files. The original task fails on its unrelated hardcoded output path; the fixed task summarizes each current output. This validates output selection, not Goss content or host compliance.
