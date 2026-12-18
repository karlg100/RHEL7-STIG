# RHEL 7 DISA STIG — Community Fork

This repository is a community-maintained fork of [ansible-lockdown/RHEL7-STIG](https://github.com/ansible-lockdown/RHEL7-STIG). Ansible Lockdown / MindPoint Group no longer maintains the RHEL 7 role. Maintenance and contributions continue independently in [karlg100/RHEL7-STIG](https://github.com/karlg100/RHEL7-STIG), following the community approach used by [karlg100/UBUNTU20-STIG](https://github.com/karlg100/UBUNTU20-STIG).

The original authors and contributors remain credited. The [MIT license and original copyright notice](LICENSE) are preserved. This fork does not provide vendor support or extend operating-system support.

[![Community CI](https://github.com/karlg100/RHEL7-STIG/actions/workflows/ci.yml/badge.svg?branch=devel)](https://github.com/karlg100/RHEL7-STIG/actions/workflows/ci.yml)
[![Stars](https://img.shields.io/github/stars/karlg100/RHEL7-STIG?label=Repo%20Stars&style=social)](https://github.com/karlg100/RHEL7-STIG)
[![Issues](https://img.shields.io/github/issues-raw/karlg100/RHEL7-STIG?label=Open%20Issues)](https://github.com/karlg100/RHEL7-STIG/issues)
[![Pull requests](https://img.shields.io/github/issues-pr/karlg100/RHEL7-STIG?label=Pull%20Requests)](https://github.com/karlg100/RHEL7-STIG/pulls)
[![License](https://img.shields.io/github/license/karlg100/RHEL7-STIG?label=License)](LICENSE)

## Benchmark and maintenance status

The inherited role targets **DISA RHEL 7 STIG Version 3, Release 15**, dated July 24, 2024: [benchmark archive](https://dl.dod.cyber.mil/wp-content/uploads/stigs/zip/U_RHEL_7_V3R15_STIG.zip). DISA has retired this benchmark from active maintenance. Community maintenance addresses the role against that legacy benchmark; it does not establish compliance or replace an organization's assessment and exception process.

The starting code is the upstream V3R15 baseline, whose `main` and `devel` trees matched when this fork was established. Upstream release tag `2.0.0` points to commit `b6df58de076e62ae6f34a24e1896aa9a6a924db5`. Inherited tags and historical changelog headings are upstream history, not community releases.

**Community release 2.1.1** corrects maximum password-age handling for new and existing accounts. The configured value is a ceiling: shorter valid local limits are preserved, and both controls use the same setting. The default remains 60 days and the benchmark remains V3R15. See [ChangeLog.md](ChangeLog.md) for the changes and validation limits.

Community release `2.1.0` was the first community release after upstream `2.0.0`, with 27 runtime fixes, independent community documentation and static CI.

## Community support and contributions

Use [this fork's issues](https://github.com/karlg100/RHEL7-STIG/issues) for questions, bug reports and feature requests. Submit [pull requests](https://github.com/karlg100/RHEL7-STIG/pulls) targeting **`karlg100/RHEL7-STIG:devel`**. Community support is best effort, without a service-level commitment.

See [SUPPORT.md](SUPPORT.md) for reporting guidance and [CONTRIBUTING.rst](CONTRIBUTING.rst) for the contribution workflow and Developer's Certificate of Origin. Contribution commits require a `Signed-off-by` trailer; cryptographic commit signatures are optional.

## Before running the role

This is a remediation role. It changes authentication, boot, audit, networking, packages and other system configuration. Review the selected controls and defaults, retain recovery access, and test on a representative disposable system before using it on an existing host.

**Full-role check mode is unsupported.** A successful `--check` invocation does not establish that a normal run will succeed or that a host complies with the STIG. Validate compliance separately using the benchmark and assessment tooling required by your organization.

The inherited `rhel7stig_skip_reboot` default is `true`. Setting it to `false` enables the reboot task at the end of the role; that task is not gated on a detected need to reboot. Review bootloader, FIPS and audit changes when planning any required reboot.

## Requirements

- A legacy RHEL 7 target, inventory, connectivity and privilege escalation. The role asserts the Red Hat OS family and major version `7`, then loads distribution-specific variables. It includes variable files for Red Hat, CentOS and Oracle Linux; those files do not establish a tested compatibility matrix for this community fork.
- An Ansible controller and Python versions compatible with the selected Ansible and collection releases. The inherited minimum is **Ansible 2.10.1**, declared in [meta/main.yml](meta/main.yml) and [vars/main.yml](vars/main.yml). That minimum is not a claim that every newer controller supports the target's legacy Python.
- Target Python and OS bindings required by the enabled tasks. Many inherited package and SELinux tasks explicitly use `python2_bin`, which defaults to `/bin/python2.7`; preliminary tasks also contain Python 3.6-specific handling. Validate the complete controller, collection and target-Python combination before deployment.
- The `community.general`, `community.crypto` and `ansible.posix` collections declared in [meta/main.yml](meta/main.yml). The inherited `json_query` use also requires its collection plugin and the `jmespath` Python package on the controller.
- Working package repositories appropriate to the target and its support entitlement. `rhel7stig_add_updated_repo` defaults to `false`; enabling it replaces a CentOS target's `/etc/yum.repos.d/CentOS-Base.repo` with the inherited archive configuration. Availability of legacy packages must be checked independently.
- A site-selected bootloader password hash when the corresponding controls are enabled. Set `rhel7stig_bootloader_password_hash` rather than retaining its placeholder; `grub2-mkpasswd-pbkdf2` on a RHEL 7.9 test system can generate a hash. Review the connecting user's sudo/password requirements as well.

## Install from the community repository

Install this role directly from Git and pin the community release or a reviewed full commit ID. Record the matching dependency versions. Replace `<repository>` with the Git URL of this community repository before using this requirements file:

```yaml
roles:
  - name: rhel7_stig
    src: "<repository>"
    scm: git
    version: "2.1.1"
```

```sh
ansible-galaxy role install -r requirements.yml
```

Install collections separately. The inherited [collections/requirements.yml](collections/requirements.yml) uses public Git repositories without version pins. For repeatable deployments, supply collection versions validated with your chosen controller and RHEL 7 target; do not treat the newest collection versions as automatically compatible.

The role metadata identifies this fork as `karlg100.rhel7_stig`. This does **not** mean it has been published to Ansible Galaxy. Automatic Galaxy publication is not configured for the community fork.

After reviewing and testing your configuration, use the installed role in a playbook such as:

```yaml
---
- name: Apply the reviewed RHEL 7 STIG configuration
  hosts: rhel7_test
  become: true
  roles:
    - role: rhel7_stig
```

The repository's [site.yml](site.yml) applies the checkout as a role to all hosts selected by the supplied inventory. It performs remediation when run normally.

## Configure controls

Use [defaults/main.yml](defaults/main.yml) as the configuration reference. Override settings in inventory, `group_vars`, `host_vars` or play variables so site configuration stays separate from the role source.

The category switches `rhel7stig_cat1_patch`, `rhel7stig_cat2_patch` and `rhel7stig_cat3_patch` default to `true`. Individual `rhel_07_*` switches and task conditions also apply. `rhel7stig_disruption_high` and `rhel7stig_complexity_high` default to `false`; review the affected tasks before enabling either.

The inherited `rhel7stig_audit_complex` and `rhel7stig_audit_disruptive` flags default to `true`. Some tasks therefore report `changed` to highlight manual-review or deferred work. Inspect the task and resulting configuration when assessing repeat-run changes rather than treating every `changed` result as a completed remediation.

Category imports provide the case-sensitive tags `cat1`, `cat2` and `cat3`. Individual tasks also carry STIG identifiers and component tags. Tags do not override conditions and can omit supporting tasks. Inspect the selected task sequence before execution:

```sh
ansible-playbook --list-tasks -i inventory.yml --tags RHEL-07-010060 site.yml
```

AIDE initialization with `rhel7stig_wait_for_aide_init: false` uses tracked asynchronous execution and waits for success before promoting the database. `rhel7stig_aide_init_timeout` (default 3600 seconds) bounds the job; `rhel7stig_aide_init_poll` (default 10 seconds) is bounded to at least one second. Initialization failure leaves the existing live database in place.

### Maximum password lifetime

`rhel7stig_login_defaults.pass_max_days` controls the maximum password age for both
new-account defaults (`RHEL-07-010250`) and existing accounts (`RHEL-07-010260`). Its
default remains **60 days**, matching RHEL 7 STIG V3R15. A shorter site policy can be
selected through inventory, group/host variables or extra vars, for example:

```yaml
rhel7stig_login_defaults:
    pass_max_days: 30
```

The same setting is used in `/etc/login.defs`, existing-account discovery and
`chage -M`. A missing `pass_max_days` key retains the existing 60-day fallback.
Normal Ansible variable precedence applies; preserve any other customized members
when overriding this mapping. An explicit value above 60 is honored as a site policy
but does not satisfy the V3R15 maximum.

The selected value is a ceiling, applied independently to `/etc/login.defs` and
each applicable account. A valid positive local value at or below that ceiling is
preserved, including the complete file bytes or untouched account record and
password-change date. A higher value is tightened. Missing or comment-only
`PASS_MAX_DAYS` directives and the native unlimited value `-1` receive the selected
ceiling. Native decimal, octal and hexadecimal login.defs values are interpreted
before comparison; duplicate directives, zero, malformed values, inline comments
and values outside the native integer range stop that control without a file write.
The selected ceiling must be a canonical positive decimal integer no greater than
2147483647; input variables and cached facts are not rewritten.

Existing-account discovery additionally includes empty and `-1` unlimited maximum
ages within the original account filters. Positive shadow values are decimal and
remain independent of the login.defs value. A preflight rejects zero, malformed or
out-of-range values and duplicate applicable account records before any account or
password-date mutation. The controls run separately: a later account diagnostic
does not roll back an earlier login.defs change. Existing user exclusions and
mutation gates remain in place.

The existing rule/category switches, `rhel7stig_disruption_high`,
`rhel7stig_audit_disruptive` and check-mode behavior are unchanged. Existing-account
remediation retains its prior password-date reset only for accounts actually selected
for tightening; review that behavior before
applying it to real accounts. The separate audit content checks the official
benchmark requirement, not an arbitrary stricter site-policy value.

## Optional Goss auditing

The inherited role integrates with the separate upstream [ansible-lockdown/RHEL7-STIG-Audit](https://github.com/ansible-lockdown/RHEL7-STIG-Audit) repository and [Goss](https://github.com/goss-org/goss). This community fork does not own or maintain that audit repository.

`run_audit` and `setup_audit` default to `false`. Audit configuration lives in [defaults/main.yml](defaults/main.yml), [vars/audit.yml](vars/audit.yml) and the [audit tasks](tasks/pre_remediation_audit.yml). The inherited defaults select Goss `v0.4.8` and the audit content ref `benchmark_v3r15`. Review the selected content and verify availability before enabling it.

`audit_only: true` enters the audit path before remediation prerequisites and stops that host in the current play after reporting results. Other hosts retain their selected mode. With `setup_audit: false`, provide an executable audit binary, `run_audit.sh`, `goss.yml`, the audit variables directory, and the output directory in advance. Missing dependencies fail before remediation. Set `setup_audit: true` to provision the audit binary and content; the Git option can install Git. Both modes write audit variables and result files. Tag selection cannot enable remediation on an audit-only host; explicitly skipping `always` also skips the audit entry. Container regression checks cover this control flow, not the completeness or operational impact of the external audit content.

Audit output is supporting evidence, not a certification of STIG compliance. Check the scanner version, content revision, exclusions and manual-review requirements against the benchmark used for your assessment.

## Branches and releases

- **`devel`** is the default development branch and the target for contributions.
- **`main`** holds reviewed community releases.
- Topic branches contain individual changes and are proposed through pull requests into `devel`.

Review the changelog, affected controls and defaults when adopting another revision. Pin a reviewed commit or a community release tag. Git release versions and DISA benchmark revisions are separate identifiers.

## Validation

Community validation is separate from the original Ansible Lockdown infrastructure. See [.github/workflows/ci.yml](.github/workflows/ci.yml) for the public workflow and its checks. It uses GitHub-hosted runners with read-only repository permissions; it requires no upstream AWS credentials or self-hosted runner.

CI runs YAML lint, workflow validation with actionlint, an Ansible syntax check and Ansible lint. Its Python tools and collection versions are pinned in [.ci/requirements.txt](.ci/requirements.txt) and [.ci/collections.yml](.ci/collections.yml). Those pins define a static-check environment, not a supported runtime controller for RHEL 7 or its legacy Python.

These checks do not execute the full role on a RHEL 7 host or establish convergence, idempotence, authentication, reboot or compliance acceptance. Any validation reported for a change must state exactly what ran and what remains pending.

A non-executing syntax check from a checkout is:

```sh
ansible-playbook --syntax-check -i localhost, site.yml
```

Install compatible controller dependencies first. For behavior changes, use a representative disposable RHEL 7 system, verify the resulting configuration against the relevant DISA control, and repeat with the same inputs. Record the role commit, controller and collection versions, target version, settings and both runs' results. Containers alone do not validate boot, kernel, service or authentication behavior for a full host.

Optional [pre-commit hooks](.pre-commit-config.yaml) provide additional local checks. Their scope and dependency versions are separate from the public workflow.

## Known limitations and current work

Release 2.1.1 adds focused native password-aging validation to the corrections released in 2.1.0. The password-aging checks execute the selected role tasks and original category/remediation wrappers with native account tools; they cover shorter-policy preservation, tightening, invalid values, repeat runs and disabled paths. The earlier regressions cover file contents and metadata, task selection, notifications and available native configuration parsers. Controlled commands are used where containers cannot exercise host facilities.

These checks do not establish full-role convergence, firmware boot, kernel FIPS or NFS behavior, interactive login, physical smartcard or wireless behavior, or STIG compliance. Validate those paths on a representative disposable host. Legacy operating-system and Python dependencies, unsupported full-role check mode and the separate audit integration still apply.

Report reproducible problems through [this fork's issue tracker](https://github.com/karlg100/RHEL7-STIG/issues), following [SUPPORT.md](SUPPORT.md). Include the relevant STIG control and benchmark revision so proposed fixes can be assessed against the same requirement.

## Credits

This repository originates from [Sam Doran's STIG role](https://github.com/samdoran/ansible-role-stig) and the work of MindPoint Group / Ansible Lockdown and its contributors, including Josh Springer, Daniel Shepherd, Bas Meijeri, James Cassell, Mike Renfro, DFed, George Nalen and Mark Bolwell.

The community fork preserves that history and the [original license](LICENSE).

### Changed-character password policy (RHEL-07-010160)

The default `rhel7stig_password_complexity.difok: 8` is a minimum. The role
retains a stronger positive value found in the main pwquality file or an active
`pam_pwquality.so` argument in `system-auth` or `password-auth`. It writes one
main-file assignment and removes those PAM arguments so they cannot override
the selected policy. Duplicate assignments and their comments are reconciled;
unrelated settings, existing permissions and PAM symlinks are retained.

The preceding RHEL-07-010119 module task retains existing difok arguments,
including when RHEL-07-010160 is disabled. This prevents that task from
erasing a stronger setting before the changed-character policy is assessed.

A native value other than 8 is an explicit policy override, including 0.
Signed decimal strings and integers in the EL7 library's supported range are
accepted; booleans, fractional values and invalid strings fail before writes.
An explicit 8 has the same preservation behavior as the default. To lower a
previously stronger requirement to 8, remove that stronger local policy before
applying the role. Values below 8 are policy exceptions, not STIG compliance.

The supported EL7 libpwquality 1.2.3 package reads the main file and ignores
`pwquality.conf.d` snippets, which this control leaves unchanged. Custom PAM
services outside the two standard stacks, later authconfig changes, and other
libpwquality versions require separate review. The control does not add a PAM
module to a missing stack; RHEL-07-010119 owns that requirement. Disabling
RHEL-07-010160, CAT II patching or remediation leaves this policy unchanged.
