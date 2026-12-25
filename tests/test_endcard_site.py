"""The tools_v2 generator must not override the end-card site (the helper default is covered by tests/endcard.test.js)."""
import re

SITE = 'chimericlabs.xyz'

def test_generator_does_not_override_the_site():
    src = open('examples/tools_v2/make.py').read()
    assert '"endcard"' in src and not re.search(r'"site"', src)
