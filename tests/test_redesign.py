"""Pruebas de conservación y nuevo enfoque editorial."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
class ReformaTests(unittest.TestCase):
    def test_portada(self):
        home = (ROOT / 'index.html').read_text(encoding='utf-8')
        self.assertIn('Un Estado más simple', home)
        self.assertIn('No constituye una institución', home)
        self.assertIn('assets/reform.css', home)
        for anchor in ('areas', 'metodo', 'expedientes'):
            self.assertIn(f'id="{anchor}"', home)
    def test_fuentes(self):
        self.assertTrue((ROOT / 'content/home.html').exists())
        self.assertTrue((ROOT / 'content/PROGRAMA_DESREGULACION.md').exists())
if __name__ == '__main__':
    unittest.main()
