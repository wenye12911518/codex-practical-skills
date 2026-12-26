import sys,unittest,tempfile,zipfile
from pathlib import Path
sys.path.insert(0,'skills/release-manifest/scripts')
from compare import compare
class Compare(unittest.TestCase):
    def test_match_and_tamper(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/'demo'
            root.mkdir()
            file=root/'note'
            file.write_bytes(b'abc')
            archive=Path(d)/'test.zip'
            with zipfile.ZipFile(archive,'w') as z:z.write(file,'demo/note')
            self.assertEqual(compare(root,archive),1)
            file.write_bytes(b'xyz')
            with self.assertRaises(ValueError):compare(root,archive)
    def test_escape(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)/'demo'
            root.mkdir()
            (root/'note').touch()
            archive=Path(d)/'test.zip'
            with zipfile.ZipFile(archive,'w') as z:z.writestr('../note',b'')
            with self.assertRaises(ValueError):compare(root,archive)
