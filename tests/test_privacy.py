import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from check_release import inspect

class ReleaseTests(unittest.TestCase):
    def test_clean_example(self):
        self.assertEqual(inspect('ok',b'case-01'),'case-01')

    def test_private_content(self):
        for text in ['a'+'@'+'example.org','C'+':'+'/example/person',
                     '192.'+'168.1.2','ghp_'+'a'*35,'<scr'+'ipt>','1'+'38'+'0'*8]:
            with self.subTest(sample=text[:2]):
                self.assertRaises(ValueError,inspect,'mock.svg',text.encode())

    def test_binary(self):
        self.assertRaises(ValueError,inspect,'mock.svg',b'abc\0def')
