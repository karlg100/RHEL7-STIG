from container_case import Case

c = Case()
tasks=c.controls('tasks/fix-cat2.yml','RHEL-07-021700')
for folder in ['/boot/grub2/','/boot/efi/EFI/redhat']:
    values={'rhel7stig_bootloader_path':folder,'rhel_07_021700':True,
            'rhel7stig_grub_bootloader_validorder':"set root='hd0,1'"}
    c.write(folder.rstrip('/')+'/grub.cfg',"set root='hd0,1'\nset root='hd1,2'\nset root='hd1,2'\n")
    output=c.run(tasks,values)
    assert 'Warning!!' in output and 'hd1,2' in output, 'Unexpected boot entry was silently ignored'
    c.write(folder.rstrip('/')+'/grub.cfg',"set root='hd0,1'\n")
    c.unchanged(c.run(tasks,values))
    c.unchanged(c.run(tasks,values))
    c.exec('rm','-f',folder.rstrip('/')+'/grub.cfg')
    c.run(tasks,values,fail=True)
    c.unchanged(c.run(tasks,dict(values,rhel_07_021700=False)))
    c.unchanged(c.run(tasks,dict(values,rhel7stig_system_is_container=True)))
    c.unchanged(c.run(tasks,dict(values,rhel7stig_system_is_chroot=True)))
print('PASS: BIOS/UEFI content, clean repeat, read failure and disabled/container/chroot gates')
