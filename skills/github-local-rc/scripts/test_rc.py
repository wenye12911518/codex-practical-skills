import tempfile
import unittest
from pathlib import Path
from rc import inspect, pack

class LocalRelease(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory(dir=Path.cwd())
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.stage=self.root/'stage'
        self.stage.mkdir()
        self.file=self.stage/'demo.txt'
        self.file.write_text('safe')
        self.approved=inspect(self.stage)

    def test_changed(self):
        self.file.write_text('edit')
        with self.assertRaises(ValueError):
            pack(self.stage,'demo',self.approved,self.root/'out')
        self.assertFalse((self.root/'out').exists())

    def test_internal(self):
        (self.stage/'安全审计报告.md').touch()
        with self.assertRaises(ValueError): inspect(self.stage)

    def test_secret(self):
        self.file.write_text('gh'+'p_'+'x'*25)
        with self.assertRaises(ValueError): inspect(self.stage)

    def test_output_inside(self):
        with self.assertRaises(ValueError):
            pack(self.stage,'demo',self.approved,self.stage/'out')

    def test_traversal(self):
        with self.assertRaises(ValueError):
            pack(self.stage,'../demo',self.approved,self.root/'out')

if __name__=='__main__':
    unittest.main()
