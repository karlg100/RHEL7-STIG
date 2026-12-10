"""Read a rendered configuration with pam_pkcs11's native scconf parser.

This loads the installed PAM library's parser only, not a smartcard module.
It does not open a PAM transaction or require a reader/token.
"""
from __future__ import print_function
import ctypes
import glob
import sys

libraries = glob.glob('/usr/lib*/security/pam_pkcs11.so')
assert libraries, 'Install the native pam_pkcs11 package'
lib = ctypes.CDLL(libraries[0])
ptr = ctypes.c_void_p
string = ctypes.c_char_p
lib.scconf_new.argtypes = [string]
lib.scconf_new.restype = ptr
lib.scconf_free.argtypes = [ptr]
lib.scconf_parse.argtypes = [ptr]
lib.scconf_parse.restype = ctypes.c_int
lib.scconf_find_block.argtypes = [ptr, ptr, string]
lib.scconf_find_block.restype = ptr
lib.scconf_find_blocks.argtypes = [ptr, ptr, string, string]
lib.scconf_find_blocks.restype = ctypes.POINTER(ptr)
lib.scconf_get_str.argtypes = [ptr, string, string]
lib.scconf_get_str.restype = string
path, driver, expected_library = [value.encode('utf-8') for value in sys.argv[1:]]
context = lib.scconf_new(path)
assert context
try:
    assert lib.scconf_parse(context) == 1, 'Native configuration parsing failed'
    block = lib.scconf_find_block(context, None, b'pam_pkcs11')
    assert block, 'Missing pam_pkcs11 configuration block'
    assert lib.scconf_get_str(block, b'use_pkcs11_module', b'') == driver
    modules = lib.scconf_find_blocks(context, block, b'pkcs11_module', driver)
    assert modules and modules[0] and not modules[1], 'Expected exactly one selected module'
    assert lib.scconf_get_str(modules[0], b'module', b'') == expected_library
finally:
    lib.scconf_free(context)
print('Native configuration parsed: ' + driver.decode('utf-8'))
