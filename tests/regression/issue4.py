from container_case import Case

c = Case()
c.write('/usr/sbin/grub2-mkconfig', '''#!/bin/sh
printf '%s\\n' "$@" >> /tmp/grub-invocations
case "$1" in --output=*) cp /etc/default/grub "${1#--output=}";; *) exit 23;; esac
''', '0755')
c.write('/boot/grub2/user.cfg', 'GRUB2_PASSWORD=existing\n')
tasks = c.controls('tasks/fix-cat1.yml', 'RHEL-07-021350')
values = {'ansible_facts': {'packages': {'dracut-fips': []}},
          'rhel7stig_bootloader_path': '/boot/grub2/',
          'rhel7stig_boot_part': {'stdout': '/boot'},
          'rhel7stig_boot_uuid': {'stdout': 'test-uuid'},
          'rhel_07_021350': True, 'rhel7stig_use_fips': True}
for initial in ['ro quiet boot=UUID=test-uuid', 'ro quiet fips=1', 'ro quiet']:
    c.exec('rm', '-f', '/tmp/grub-invocations', '/boot/grub2/grub.cfg')
    c.write('/etc/default/grub', 'GRUB_CMDLINE_LINUX="' + initial + '"\n')
    c.run(tasks, values)
    assert c.exists('/boot/grub2/grub.cfg'), 'Changed FIPS arguments did not regenerate GRUB'
    generated = c.read('/boot/grub2/grub.cfg')
    assert 'fips=1' in generated and 'boot=UUID=test-uuid' in generated
    assert len(c.read('/tmp/grub-invocations').splitlines()) == 1
    c.unchanged(c.run(tasks, values))
    assert len(c.read('/tmp/grub-invocations').splitlines()) == 1
for disabled in [{'rhel_07_021350': False}, {'rhel7stig_use_fips': False}]:
    c.exec('rm', '-f', '/tmp/grub-invocations')
    c.write('/etc/default/grub', 'GRUB_CMDLINE_LINUX="ro quiet"\n')
    c.unchanged(c.run(tasks, dict(values, **disabled)))
    assert c.read('/etc/default/grub') == 'GRUB_CMDLINE_LINUX="ro quiet"\n'
    assert not c.exists('/tmp/grub-invocations')
print('PASS: isolated fips/boot changes, one regeneration, repeat and disabled gates')
