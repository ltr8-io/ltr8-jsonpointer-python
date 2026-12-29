"""ltr8-jsonpointer's line of its hub's suite, and the shared proofs of the reader, through its
adapter (``tests/hub_adapter.py``)."""

from tests.hub.hub_tests import hub_tests
from tests.hub_adapter import ADAPTER

globals().update(hub_tests(ADAPTER))
