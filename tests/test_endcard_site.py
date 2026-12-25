"""The tools_v2 generator must not override the end-card site (the helper default is covered by tests/endcard.test.js)."""
import glob, json, re

SITE = 'chimericlabs.xyz'

def test_generator_does_not_override_the_site():
    src = open('examples/tools_v2/make.py').read()
    assert '"endcard"' in src and not re.search(r'"site"', src)

def test_every_endcard_timeline_shows_the_site():   # no example sets an end card today; this guards the next one
    for f in glob.glob('examples/**/timeline.json', recursive=True):
        ec = json.load(open(f)).get('endcard')
        if isinstance(ec, dict):
            assert ec.get('site', SITE) == SITE, f
