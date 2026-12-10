Contributing to the RHEL 7 STIG Community Fork
=============================================

Use this repository's `issues <https://github.com/karlg100/RHEL7-STIG/issues>`_
for questions, bug reports and feature requests. Submit pull requests to
``karlg100/RHEL7-STIG:devel``. This fork is maintained independently of
MindPoint Group / Ansible Lockdown.

Rules
-----
1) Include a Signed-off-by trailer in each contribution commit to certify the DCO.
2) Cryptographic commit signatures are optional.
3) Work in a separate topic branch and link the relevant fork issue.
4) Describe completed validation and any test-system checks still pending.
5) Be respectful of other contributors.

Preparing a change
------------------
Start a topic branch from this repository's ``devel`` branch. Contributors
without write access can fork ``karlg100/RHEL7-STIG`` and submit their branch
here. No upstream staging branch, private infrastructure or commercial support
subscription is required.

Keep each pull request focused on one problem. Describe the current behavior,
the resulting behavior and the relevant DISA STIG control IDs and benchmark
revision. Preserve the original license and attribution. Keep public variable
names and control identifiers compatible unless the change explicitly requires
otherwise; explain any configuration migration existing deployments will need.

The ``main`` branch holds the reviewed baseline for future community releases.
Inherited tags and historical changelog headings are upstream history. A new
community release must have its own reviewed scope and validation record.

Validation
----------
The public workflow in ``.github/workflows/ci.yml`` runs on GitHub-hosted
runners using read-only repository permissions. It is independent of the
original project's AWS and self-hosted infrastructure. Check the workflow for
the exact static validation performed. These checks do not establish functional
acceptance or STIG compliance on RHEL 7 hosts.

For behavior changes, record the role commit, controller and collection versions,
target distribution/version, relevant settings and expected results. Apply the
change on a representative disposable RHEL 7 system, verify the configuration
against the affected DISA control, then repeat with the same inputs to assess
idempotence. Explain tasks that still report changed or failed. Test applicable
authentication, service, audit and reboot behavior; clearly mark any validation
that remains pending.

Review disabled-control behavior and avoid changing unrelated controls. A test
that only repeats an implementation detail is not a substitute for checking the
observable configuration and outcome. Use the smallest meaningful regression
coverage for the change.

See `README.md <README.md#validation>`_ for validation boundaries and
`SUPPORT.md <SUPPORT.md>`_ for sanitized reporting. From a checkout,
``ansible-playbook --syntax-check -i localhost, site.yml`` checks syntax without
executing remediation. Running ``site.yml`` normally applies the role to the
selected inventory; full-role check mode is unsupported.

Keep CI dependency choices distinct from runtime compatibility claims. New
controller or collection releases can be incompatible with the target's legacy
Python. Keep third-party GitHub Actions pinned to full commit IDs and update
any downloaded-tool checksums when changing versions.

Developer's Certificate of Origin
--------------------------------
Contribution commits require a sign-off under the DCO 1.1. A sign-off is the
contributor's certification below; it is distinct from a cryptographic Git
signature. Maintainers review sign-off, and the workflow does not claim to
enforce commit signatures.

The process is to certify the following text::

    Developer's Certificate of Origin 1.1

    By making a contribution to this project, I certify that:

    (a) The contribution was created in whole or in part by me and I
        have the right to submit it under the open source license
        indicated in the file; or

    (b) The contribution is based upon previous work that, to the best
        of my knowledge, is covered under an appropriate open source
        license and I have the right under that license to submit that
        work with modifications, whether created in whole or in part
        by me, under the same open source license (unless I am
        permitted to submit under a different license), as indicated
        in the file; or

    (c) The contribution was provided directly to me by some other
        person who certified (a), (b) or (c) and I have not modified
        it.

    (d) I understand and agree that this project and the contribution
        are public and that a record of the contribution (including all
        personal information I submit with it, including my sign-off) is
        maintained indefinitely and may be redistributed consistent with
        this project or the open source license(s) involved.

Include the following trailer in each contribution commit message::

    Signed-off-by: Joan Doe <joan.doe@example.com>

With the correct ``user.name`` and ``user.email`` configured, ``git commit -s``
adds the trailer. Contributors who choose to sign commits cryptographically
can additionally use ``-S``; unsigned commits are accepted with the required
DCO sign-off.
