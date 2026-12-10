from container_case import Case

c = Case()
c.write('/usr/sbin/grub2-mkconfig', '''#!/bin/sh
printf '%s\\n' "$@" >> /tmp/grub-invocations
case "$1" in --output=*) printf 'generated\\n' > "${1#--output=}";; *) exit 23;; esac
''', '0755')
tasks = c.controls('tasks/fix-cat1.yml', 'RHEL-07-010491')
for directory, legacy in [('/boot/efi/EFI/redhat', False),
                          ('/boot/efi/EFI/centos/', False), ('/boot/grub2/', True)]:
    c.exec('rm', '-rf', '/boot/grub2', '/boot/efi', '/tmp/grub-invocations')
    c.exec('mkdir', '-p', directory)
    values = {'rhel7stig_bootloader_path': directory, 'rhel7stig_legacy_boot': legacy,
              'rhel_07_010482': True, 'rhel_07_010491': True,
              'rhel7stig_bootloader_password_hash': 'grub.pbkdf2.sha512.fixture'}
    c.run(tasks, values)
    expected = directory.rstrip('/') + '/grub.cfg'
    assert c.exists(expected), 'Active GRUB configuration was not regenerated: ' + expected
    assert c.read('/tmp/grub-invocations').splitlines() == ['--output=' + expected]
    c.unchanged(c.run(tasks, values))
    assert len(c.read('/tmp/grub-invocations').splitlines()) == 1
    c.exec('rm', '-f', directory.rstrip('/') + '/user.cfg', expected, '/tmp/grub-invocations')
    values.update(rhel_07_010482=False, rhel_07_010491=False)
    c.unchanged(c.run(tasks, values))
    assert not c.exists(expected)
    assert not c.exists('/tmp/grub-invocations')
print('PASS: EFI without BIOS credentials, trailing slash, BIOS, repeat and disabled cases')
