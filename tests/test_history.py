import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from rp_history import pair

class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.u=[(0,0),(.5,-.1),(1,-.2)]
        self.f=[(0,0),(.5,-20),(1,-15)]

    def test_preserves_raw(self):
        self.assertEqual(pair(self.u,self.f,-1)[-1],(1,.2,15,-.2,-15))

    def test_rejects_invalid_pair(self):
        for bad in [self.f[:-1], self.f[:-1]+[(.8,-15)], self.f[:-1]+[(1,3)]]:
            self.assertRaises(ValueError,pair,self.u,bad,-1)

    def test_rejects_reversal(self):
        self.assertRaises(ValueError,pair,self.u[:-1]+[(1,-.01)],self.f,-1)
