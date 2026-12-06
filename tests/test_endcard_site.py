"""Every film's end card must show chimericlabs.xyz: a timeline's "endcard" either leaves "site" out (the default) or sets it to that.
Checks the helper's default, tracked and generated timelines when present, and the tools_v2 generator that writes its timelines."""
import glob, json, re

SITE = 'chimericlabs.xyz'

def test_default_site_is_in_the_helper():
    assert re.search(r"site\s*=\s*'" + re.escape(SITE) + "'", open('filmkit/helpers/endcard.js').read())

def test_generator_does_not_override_the_site():
    src = open('examples/tools_v2/make.py').read()
    assert '"endcard"' in src and not re.search(r'"site"', src)

def test_every_endcard_timeline_shows_the_site():
    for f in glob.glob('examples/**/timeline.json', recursive=True):
        ec = json.load(open(f)).get('endcard')
        if isinstance(ec, dict):
            assert ec.get('site', SITE) == SITE, f
