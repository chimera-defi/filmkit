import pathlib, sys, unittest
ROOT = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from filmkit.image.rd import seeds

class TestRdSeeds(unittest.TestCase):
    def test_query_rejects_param_injection_and_bad_numbers(self):
        for kwargs in ({"f": "0.039&seeds=[]"}, {"k": float("nan")}, {"spf": 0}, {"nf": True}, {"f": -1}, {"f": 10**400}, {"k": 10**400}, {"spf": 10**400}, {"nf": 10**400}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                seeds.query(**kwargs)
        q = seeds.query()
        self.assertTrue(q.startswith("f=0.039&k=0.0585&spf=190&nf=30&seeds="))

if __name__ == "__main__": unittest.main()
