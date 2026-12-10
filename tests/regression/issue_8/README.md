# Interactive-home discovery regression

Run `python3 tests/regression/issue_8/test.py --container DISPOSABLE_CONTAINER` with Ansible, PyYAML, the Podman connection collection and an unmounted disposable CentOS 7 container containing Python. The fixture adds synthetic local passwd records inside the container.

The test executes the actual home lookup and result assignment from `tasks/prelim.yml`. It covers lower/upper UID boundaries, duplicate home paths, nobody, non-login shells, excluded service homes, an empty result and repeat runs. The original malformed range returns no intended users and fails the first expected-home assertion.

Validated using CentOS 7.9 userspace and Ansible core 2.16.3. Directory-service users and live authentication are outside this local-account regression.
