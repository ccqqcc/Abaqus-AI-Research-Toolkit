import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path
from contextlib import redirect_stdout
from io import StringIO

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import lab

class Offline(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        with (ROOT/'demo/teaching.csv').open() as f:
            self.rows = list(csv.DictReader(f))

    def test_demo(self):
        a = lab.analyse(self.rows)
        self.assertEqual(a['post80_intervals_row0'],[[4,5]])
        self.assertEqual(a['strict_local_max_rows0'],[2,4])
        self.assertAlmostEqual(a['stroke_force_integral_mJ'],3.65)

    def test_endpoint(self):
        a = lab.analyse(self.rows[:-1])
        self.assertTrue(a['terminal_is_max'])
        self.assertFalse(a['post80_intervals_row0'])

    def test_bad_data(self):
        for key,val in [('time',0),('load_N','nan'),('load_N','inf'),('stroke_mm',-1)]:
            with self.assertRaises(ValueError):
                lab.analyse(self.rows[:-1]+[dict(self.rows[-1],**{key:val})])

    def test_no_overwrite_and_label(self):
        out=self.tmp/'chart'
        with redirect_stdout(StringIO()):
            lab.report(ROOT/'demo/teaching.csv',out,'SYNTHETIC')
            with self.assertRaises(FileExistsError):
                lab.report(ROOT/'demo/teaching.csv',out,'SYNTHETIC')
        self.assertIn('SYNTHETIC',(out/'curve.svg').read_text())
        self.assertEqual(json.loads((out/'review.json').read_text())['max_record_N'],100)

    def test_plan(self):
        folder=self.tmp/'cases'
        lab.make(folder)
        self.assertEqual(len(list(folder.glob('*/block.inp'))),3)
        self.assertEqual(lab.sha(folder/'E24000/block.inp'),lab.sha(ROOT/'examples/block.inp'))
        self.assertRaises(FileExistsError,lab.make,folder)

    def test_sets(self):
        path=self.tmp/'bad.inp'
        path.write_bytes((ROOT/'examples/block.inp').read_bytes()+b'*Elset,elset=X\n'+b'1,'*17+b'\n')
        self.assertEqual(len(lab.screen(path)),1)

    def test_datacheck(self):
        path=self.tmp/'dc.dat'
        path.write_text('ANALYSIS DATACHECK COMPLETE\n***WARNING: inspect')
        self.assertEqual(lab.logs(self.tmp,'dc','dc')['warning_lines'],1)
        path.write_text('ANALYSIS DATACHECK COMPLETE\n***ERROR: failed')
        self.assertRaises(ValueError,lab.logs,self.tmp,'dc','dc')

    def test_solve_logs_only(self):
        for ext,txt in [('dat','demo'),('msg','demo'),('sta','THE ANALYSIS HAS COMPLETED SUCCESSFULLY'),('odb','mock')]:
            (self.tmp/('a.'+ext)).write_text(txt)
        self.assertEqual(lab.logs(self.tmp,'a','solve')['state'],'TEXT_SCREEN_ONLY')
        (self.tmp/'a.lck').touch()
        self.assertRaises(ValueError,lab.logs,self.tmp,'a','solve')

    def test_lint_cli(self):
        import subprocess
        cmd=[sys.executable,'-B',str(ROOT/'tools/lab.py'),'lint']
        for f,code in [(ROOT/'examples/block.inp',0),(ROOT/'README.md',1)]:
            r=subprocess.run(cmd+[str(f)],capture_output=True)
            self.assertEqual(r.returncode,code)
            self.assertIn('issues',json.loads(r.stdout))
            self.assertFalse(r.stderr)
