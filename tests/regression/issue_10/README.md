# Home-file ownership regression

Run `python3 tests/regression/issue_10/test.py --container DISPOSABLE_CONTAINER` with Ansible, PyYAML, the Podman connection collection and an unmounted disposable CentOS 7 container containing Python and shadow-utils. The fixture creates synthetic users/groups and replaces their test home inside the container.

The actual four ownership blocks execute against offending dotfiles, ordinary descendants and directories. RHEL-07-020660 corrects orphan owners while preserving other valid owners; RHEL-07-020670 preserves supplementary-group membership. The initialization controls select only top-level hidden regular files and preserve their allowed user/root ownership. Disabled controls and repeat-run idempotence are checked separately for each block.

The original ungrouped expressions leave the first offending dotfile unchanged. Validated with native CentOS 7.9 find/chown/chgrp and Ansible core 2.16.3. Symlink traversal and directory-service identity behavior are outside this regression.
