import os,sys,unittest
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','tools'))
from review import check

class Demo(unittest.TestCase):
    def setUp(self):
        self.r=[dict(time=t,u3=-.012*t,top_rf3=-3456*t,bot_rf3=3456*t,allwk=20.736*t*t)
                for t in (0.,.5,1.)]
        self.s='THE ANALYSIS HAS COMPLETED SUCCESSFULLY'
    def test_analytic_fixture(self):
        self.assertAlmostEqual(check(self.r,self.s,'','')['work_mJ'],20.736)
    def test_logs(self):
        for s,d,m in [('NOT COMPLETED','',''),(self.s,'***ERROR',''),
                      (self.s,'line has been truncated',''),(self.s,'','ZERO PIVOT')]:
            self.assertRaises(ValueError,check,self.r,s,d,m)
    def test_fields(self):
        for k,v in [('time',.9),('top_rf3',0),('bot_rf3',0),('allwk',0),('allwk','nan'),('u3',-.02)]:
            self.assertRaises(ValueError,check,self.r[:-1]+[dict(self.r[-1],**{k:v})],self.s,'','')

if __name__=='__main__':
    unittest.main()
