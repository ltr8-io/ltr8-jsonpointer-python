"""The tests of ltr8-jsonpointer."""

from ltr8.jsonpointer import JsonPointerFormat

# A lone surrogate is made, and never written in a source file.
LONE = chr(0xD800)
LONE_LOW = chr(0xDFFF)

# The two formats of no option, which most tests read with.
STANDARD = JsonPointerFormat.STANDARD
FRAGMENT = JsonPointerFormat.FRAGMENT
