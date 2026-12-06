"""Every example film's end card must show chimericlabs.xyz: the timeline either leaves "site" out (the default) or sets it to that."""
import glob, json
def test_every_endcard_shows_the_site():
    n = 0
    for f in glob.glob('examples/**/timeline.json', recursive=True):
        ec = json.load(open(f)).get('endcard')
        if isinstance(ec, dict):
            n += 1; assert ec.get('site', 'chimericlabs.xyz') == 'chimericlabs.xyz', f
    assert n >= 1
