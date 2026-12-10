# Initialization-file discovery regression

Run `python3 tests/regression/issue_9/test.py --container DISPOSABLE_CONTAINER` with Ansible, PyYAML, the Podman connection collection and an unmounted disposable CentOS 7 container containing Python.

The regression executes the actual home-result assignment and initialization-file discovery tasks in their source order. It supplies the result of the separate home lookup to isolate this defect from issue 8. No initialization-file list or home-list fact is prepopulated. Native discovery must return a flat list of full paths for hidden regular files, excluding history, directories, nested files and symlinks.

Cases cover all consumers together, each control individually, the non-disruptive umask control, disable gates and repeat runs. The original task order cannot populate the first expected list. Validated with CentOS 7.9 userspace and Ansible core 2.16.3; full-role convergence requires the separate home-lookup fix.

The `RHEL-07-021040` tag-only regression executes both actual home producers and
file discovery with Ansible tag filtering. A container-only `getent` executable
returns passwd fixtures to isolate the independent lookup-command defect. No
home or initialization-file facts are supplied for this case; both producers
must execute, and repeated discovery must report no changes.
