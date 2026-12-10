# Regression for issue #24

Run only against a disposable EL7 container with Python 2.7. The script changes
container files and may install or remove test packages. The controller needs
Python 3, ansible-core 2.16 or earlier, and the `containers.podman` collection.

```sh
python3 tests/regression/issue_24.py --container CONTAINER_NAME
```

Use `--role /path/to/baseline` to run the same checks against the original
role. The regression imports the actual role controls or renders the actual
role template; it does not maintain a second implementation of the fix.
See the script docstring for required native tools and any simulated boundary.
A passing container regression does not establish full-role or hardware,
login-session, service-activation, or network-integration acceptance.

The regression accepts integer strings, rejects fractional/text/out-of-range
polling exponents before changing configuration, and prints native parser
diagnostics if an invalid value is unexpectedly accepted.
