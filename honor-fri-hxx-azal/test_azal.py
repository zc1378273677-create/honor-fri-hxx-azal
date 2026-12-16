import unittest
import subprocess
import shutil
from unittest.mock import patch
from hashlib import sha256
import azal
import bls


class BuilderTests(unittest.TestCase):
    def test_unknown(self):
        with self.assertRaises(ValueError):
            azal.build(b'DSDT'+bytes(70359))

    def test_scope_roundtrip(self):
        # Synthetic table exercises header/append semantics without redistributing AML.
        source = azal.header(b'DSDT'+bytes(70359), 2)
        with patch.object(azal, 'STOCK', sha256(source).hexdigest()):
            result = azal.patch(source)
        self.assertEqual(azal.header(result[:-31], 2), source)
        self.assertEqual(result[36:-31], source[36:])
        self.assertEqual(result[24:28], bytes([3,0,0,0]))
        self.assertEqual(sum(result)%256, 0)

    @unittest.skipUnless(shutil.which('cpio'), 'GNU cpio required')
    def test_archive(self):
        data = b'local synthetic payload'
        blob = azal.archive(data)
        read = subprocess.run(['cpio','--quiet','-i','--to-stdout',azal.MEMBER],input=blob,check=True,capture_output=True)
        self.assertEqual(read.stdout, data)
        self.assertEqual(len(blob)%512, 0)

    def test_consistent(self):
        for name in ('STOCK','DIGEST','CPIO'):
            self.assertEqual(getattr(azal,name),getattr(bls,name))
