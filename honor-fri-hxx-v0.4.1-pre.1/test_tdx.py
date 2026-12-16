import unittest
from diagnose import known, NOTICE
class TDX(unittest.TestCase):
    def test_scope(self):
        row = {'_TRANSPORT':'kernel','MESSAGE':NOTICE}
        self.assertTrue(known(row,True))
        self.assertFalse(known(row,False))
        for message in [NOTICE+' (unexpected)', 'virt/tdx: initialization failed', 'ACPI Error', None]:
            self.assertFalse(known(dict(row,MESSAGE=message),True))
        self.assertFalse(known(dict(row,_TRANSPORT='stdout'),True))
