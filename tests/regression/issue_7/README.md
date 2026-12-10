Run against two disposable CentOS 7 containers without host mounts:

```sh
python3 tests/regression/issue_7/test.py --container AUDIT_CONTAINER --peer SECOND_CONTAINER
```

The controller needs Python 3, PyYAML, Ansible, the role's collections, and
`containers.podman`. The target needs Python 2.7, `rpm-python`, and
`libselinux-python` for the ordinary remediation comparison. Pass `--role` to
test another checkout. The test overwrites `/etc/yum.conf` and creates fixtures
under `/opt/regression-audit`; never target a retained container.

The suite executes the complete role through `roles:` without extracting or
rewriting its tasks. It covers audit-only with setup disabled, selected control
tags, minimum facts, enabled remediation prerequisites, absent/non-executable
audit dependencies, setup through local copies, repeated runs, `--skip-tags
always`, mixed audit/remediation hosts, and ordinary remediation plus pre/post
audits. Protected `/etc` contents/metadata and the installed RPM list must remain
unchanged during audit-only runs. An audit result write is expected on every run.

A controlled executable audit fixture checks the role's rendered variable file
and binary/content wiring, writes a deterministic result, and counts executions.
It does not certify Goss checks, live authentication, boot behavior, compliance,
or the operational impact of external audit content.

The baseline reaches RHEL-07-020200 and changes `clean_requirements_on_remove`
when `audit_only=true` and `setup_audit=false`; the first assertion detects that
write. Fixed runs must also leave a remediation host active in a mixed-host play.

Validated with CentOS 7.9 userspace, target Python 2.7.5, and Ansible core 2.16.3.
The repository YAML, syntax, and offline lint checks also pass with its pinned
static tooling; these checks do not establish runtime support on that controller
version.

Use `--normal-only` to rerun the full ordinary pre/post-audit comparison. That
case supplies false dconf-availability facts: the unchanged role otherwise
evaluates a skipped dconf probe before a disabled control gate. This isolates
the audit-flow regression without changing unrelated control code.
