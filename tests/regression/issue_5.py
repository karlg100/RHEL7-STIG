"""Native RPM removal, approved-use, disabled-control and repeat-run regression."""
from role_test import RoleTest

t = RoleTest(__file__)
controls = ['RHEL-07-040690', 'RHEL-07-040820']
files = ['fix-cat1', 'fix-cat2']

def installed(package):
    return t.exec('rpm', '-q', package, check=False).returncode == 0

def seed():
    t.exec('yum', '-y', 'install', 'vsftpd', 'libreswan')

seed()
t.run('Remove installed prohibited packages', controls, task_files=files)
assert not installed('vsftpd') and not installed('libreswan')
t.unchanged(t.run('Absent packages remain unchanged', controls, task_files=files))
seed()
t.unchanged(t.run('Disabled controls retain packages', controls,
    {'rhel_07_040690': False, 'rhel_07_040820': False}, task_files=files))
assert installed('vsftpd') and installed('libreswan')
t.unchanged(t.run('Approved uses retain packages', controls,
    {'rhel7stig_vsftpd_required': True, 'rhel7stig_libreswan_required': True}, task_files=files))
assert installed('vsftpd') and installed('libreswan')
print('PASS: native RPM removal, absence, disabled controls and approved uses')
