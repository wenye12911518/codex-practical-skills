import sys,unittest,tempfile
from pathlib import Path
sys.path.insert(0,'skills/release-privacy/scripts')
from check import check
class Check(unittest.TestCase):
    def test_patterns(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            for value,kind in [('gh'+'p_'+'x'*25,'credential'),('demo'+'@'+'example.org','contact'),
                               ('D'+':/demo','path'),('x?'+'token='+'abc','url')]:
                (p/'demo').write_text(value)
                r=check(p)
                self.assertIn(['demo',1,kind],r['review'])
                self.assertNotIn(value,str(r))
    def test_blocked(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            (p/'.env').touch()
            (p/'picture').write_bytes(bytes([255]))
            self.assertEqual([x[2] for x in check(p)['review']],['excluded','binary'])
    def test_clean(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            (p/'README.md').write_text('demo')
            self.assertFalse(check(p)['review'])

    def test_session_and_network(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            for v,tag in [('Cookie'+': '+'sample_data','session'),('.'.join(['172','18','0','1']),'network'),
                          ('-----BEGIN '+'ENCRYPTED PRIVATE KEY-----','private-key')]:
                (p/'demo').write_text(v)
                self.assertIn(['demo',1,tag],check(p)['review'])
    def test_uppercase_env(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            (p/'.ENV.production').touch()
            self.assertEqual(check(p)['review'][0][-1],'excluded')
