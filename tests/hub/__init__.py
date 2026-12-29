"""
The reader of a hub's stated cases, version 3 of the case format, for a Python port of the ltr8
family: ``suite.py``, the reader; ``hub_tests.py``, the tests a port runs over its own library
through its adapter; ``made_up.py``, a library of the tests' own; and ``test_reader.py``, the
reader's own tests over it.

Every file of this directory is one file in every Python port of the family, the same bytes in
each. They are kept in ltr8-io/ltr8-datetime-python, ``tests/hub/``, changed there, and copied
from there at a commit the manager names; no port changes its copy. A port's own adapter, and the
test that runs the suite through it, are beside this directory, in ``tests/``.

A port also holds ``tests/conftest.py``, copied from the same repository, which makes a skipped
test fail in every test of the port: a skip would pass where the suite is not there.
``test_reader.py``'s ``test_no_test_is_skipped`` reads it, and fails where it is absent or lets a
skip pass. It sits in ``tests/`` and not here, since a ``conftest.py`` governs only the tests of
its own directory and below, and the port's suite runs from ``tests/test_hub_suite.py``.
"""
