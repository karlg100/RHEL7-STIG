# Community support

This RHEL 7 STIG role is maintained independently in [karlg100/RHEL7-STIG](https://github.com/karlg100/RHEL7-STIG), following the retirement of the Ansible Lockdown / MindPoint Group role. Community support is best effort and does not extend operating-system or vendor support.

Use this fork's channels:

- [Issues](https://github.com/karlg100/RHEL7-STIG/issues) for questions, bug reports and feature requests. Search existing reports first.
- [Pull requests](https://github.com/karlg100/RHEL7-STIG/pulls) for proposed changes targeting `devel`.
- [README.md](README.md) for benchmark scope, installation, requirements and known limitations.
- [CONTRIBUTING.rst](CONTRIBUTING.rst) for contribution and validation requirements.

## Reporting a problem

Include the following information so another contributor can reproduce the issue:

- Role branch and full commit ID, target distribution/version, controller Ansible/Python versions and collection versions.
- The DISA benchmark revision, affected STIG control IDs and task names.
- Relevant variable overrides, category switches, tags and inventory structure, with sensitive values removed.
- Expected behavior, observed behavior and the smallest useful reproducer.
- Validation performed, including the resulting configuration and any checks still pending.

For convergence or idempotence reports, distinguish the first run from the repeat run with identical inputs. Identify which tasks still report changed or fail. The inherited role sometimes reports changed for manual-review or deferred controls; include enough context to distinguish those cases from unintended changes.

For Goss integration reports, include the Goss version, audit content repository/ref and relevant audit settings. The upstream audit repository is separate from this community remediation fork; identify where the problem occurs without assuming both projects share maintainers.

Share only relevant, sanitized output. Remove passwords, private keys, tokens, sensitive inventory information and sensitive audit-record contents before posting. Do not publish a usable secret while reporting a security problem.

## Contributing a fix

Start from this fork's `devel` branch, work in a topic branch and link the relevant issue in a pull request. Include a `Signed-off-by` trailer to certify the Developer's Certificate of Origin; cryptographic commit signatures are optional.

Explain the current behavior, the fix and any compatibility impact. For behavior changes, report representative RHEL 7 testing and a repeat run, or clearly mark them pending. Static CI results alone do not establish host compliance or runtime acceptance.
