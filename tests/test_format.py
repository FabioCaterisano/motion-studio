"""Offline-Tests für Querformat 16:9 und lange Folgen (05.11.2026). Hochformat muss unverändert bleiben.
  python3 -m unittest discover -s tests -v        (im Repo-Ordner)"""
from __future__ import annotations

import importlib
import json
import subprocess
import sys
import unittest

from test_v4 import TOOLS, Basis, schreibe


def lauf(*args):
    return subprocess.run([sys.executable, str(TOOLS / args[0]), *args[1:]], capture_output=True, text=True)


class FormatBasis(Basis):
    def setUp(self):
        super().setUp()
        for m in ('_bau', 'szenen', 'format', 'stimme'):
            if m in sys.modules:
                importlib.reload(sys.modules[m])


class FormatVonTest(FormatBasis):
    def test_standard_hochformat(self):
        import _ms
        d = self.folge('2026-11-05-a')                      # Folge und Kanal ohne Format-Feld (alle Bestände)
        self.kanal('k1')
        f = _ms.format_von(d)
        self.assertEqual((f['format'], f['breite'], f['hoehe'], f['laenge'], f['quer']), ('9:16', 1080, 1920, 'kurz', False))

    def test_folge_erbt_vom_kanal(self):
        import _ms
        k = self.kanal('quer')
        st = json.loads((k / 'STATUS.json').read_text())
        st.update(format='16:9', laenge='lang')
        schreibe(k / 'STATUS.json', st)
        d = self.folge('2026-11-05-b', kanal='quer')
        f = _ms.format_von(d)
        self.assertEqual((f['breite'], f['hoehe'], f['laenge']), (1920, 1080, 'lang'))

    def test_format_namen(self):
        import _ms
        self.assertEqual(_ms.format_name('16x9'), '16:9')
        self.assertEqual(_ms.format_name('quer'), '16:9')
        self.assertEqual(_ms.format_name('hoch'), '9:16')
        with self.assertRaises(SystemExit):
            _ms.format_name('4:3')


class NeuQuerTest(FormatBasis):
    def test_kanal_und_folge_querformat(self):
        r = lauf('neu.py', 'kanal', 'yt', '--vorbild', '@kurzgesagt', '--format', '16:9', '--laenge', 'lang')
        self.assertEqual(r.returncode, 0, r.stderr)
        k = self.arbeit / 'kanaele' / 'yt'
        st = json.loads((k / 'STATUS.json').read_text())
        self.assertEqual((st['format'], st['laenge']), ('16:9', 'lang'))
        cap = json.loads((k / 'kit' / 'captions.json').read_text())
        self.assertEqual(cap['y'], 880)
        for name in ('beispiel-2d.html', 'beispiel-2d-vektor.html', 'beispiel-3d.html'):
            self.assertIn('data-width="1920" data-height="1080"', (k / 'kit' / 'beispiele' / name).read_text(), name)
        r = lauf('neu.py', 'folge', 'chips', '--kanal', 'yt', '--idee', 'Wie Chips gebaut werden')
        self.assertEqual(r.returncode, 0, r.stderr)
        fst = json.loads(next((self.arbeit / 'folgen').glob('*-chips/STATUS.json')).read_text())
        self.assertEqual((fst['format'], fst['laenge']), ('16:9', 'lang'))
        # Abweichend: Short als Teaser eines langen Kanals
        r = lauf('neu.py', 'folge', 'teaser', '--kanal', 'yt', '--idee', 'Teaser', '--format', '9:16', '--laenge', 'kurz')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('weicht vom Kanal', r.stdout)
        fst = json.loads(next((self.arbeit / 'folgen').glob('*-teaser/STATUS.json')).read_text())
        self.assertEqual((fst['format'], fst['laenge']), ('9:16', 'kurz'))

    def test_kanal_standard_bleibt_hochformat(self):
        r = lauf('neu.py', 'kanal', 'reels', '--vorbild', '@x')
        self.assertEqual(r.returncode, 0, r.stderr)
        k = self.arbeit / 'kanaele' / 'reels'
        st = json.loads((k / 'STATUS.json').read_text())
        self.assertEqual((st['format'], st['laenge']), ('9:16', 'kurz'))
        self.assertEqual(json.loads((k / 'kit' / 'captions.json').read_text())['y'], 1470)
        self.assertIn('data-width="1080" data-height="1920"', (k / 'kit' / 'beispiele' / 'beispiel-3d.html').read_text())


class SzenenTest(FormatBasis):
    SZ = [{'id': 's1', 'start': 0.0, 'dur': 2.0, 'track': 1}]

    def test_index_hochformat_wie_bisher(self):
        import szenen
        t = szenen.index_html(self.SZ, 2.0, None, [], '{}', False)
        self.assertIn('content="width=1080, height=1920"', t)
        self.assertIn('width: 1080px; height: 1920px;', t)
        self.assertNotIn('MS_FORMAT', t)                     # Hochformat-Ausgabe unverändert
        self.assertEqual(t.count('data-width="1080" data-height="1920"'), 2)

    def test_index_querformat(self):
        import szenen
        t = szenen.index_html(self.SZ, 2.0, None, [], '{}', True, breite=1920, hoehe=1080)
        self.assertIn('content="width=1920, height=1080"', t)
        self.assertIn('window.MS_FORMAT = { breite: 1920, hoehe: 1080 };', t)
        self.assertEqual(t.count('data-width="1920" data-height="1080"'), 3)
        self.assertNotIn('1920px; height: 1080px; overflow', t.replace('width: 1920px; height: 1080px; overflow', ''))

    def test_platzhalter_und_captions(self):
        import szenen
        self.assertIn('top: 880px', szenen.platzhalter_html('s1', 2.0))
        q = szenen.platzhalter_html('s1', 2.0, 1920, 1080)
        self.assertIn('top: 495px', q)
        self.assertIn('data-width="1920" data-height="1080"', q)
        import _bau
        c = szenen.captions_html([], _bau.caption_standard(True), 2.0, 1920, 1080)
        self.assertIn('data-width="1920" data-height="1080"', c)
        self.assertIn('top: 880px', c)

    def test_caption_lage_wird_korrigiert(self):
        import _bau
        k = self.kanal('quer')
        st = json.loads((k / 'STATUS.json').read_text())
        st['format'] = '16:9'
        schreibe(k / 'STATUS.json', st)
        schreibe(k / 'kit' / 'captions.json', {'y': 1470, 'groesse': 74, 'farbe': '#ff0000'})   # Hochkant-Datei im Querformat
        d = self.folge('2026-11-05-c', kanal='quer')
        stil = _bau.caption_stil(d)
        self.assertTrue(stil.get('_korrigiert'))
        self.assertEqual((stil['y'], stil['groesse'], stil['farbe']), (880, 62, '#ff0000'))   # Stil bleibt, Lage neu
        # Hochformat: eigene Werte bleiben
        k2 = self.kanal('hoch')
        schreibe(k2 / 'kit' / 'captions.json', {'y': 1500, 'groesse': 80})
        stil = _bau.caption_stil(self.folge('2026-11-05-d', kanal='hoch'))
        self.assertFalse(stil.get('_korrigiert'))
        self.assertEqual((stil['y'], stil['groesse']), (1500, 80))


class FormatWerkzeugTest(FormatBasis):
    def test_kanal_umstellen(self):
        r = lauf('neu.py', 'kanal', 'alt', '--vorbild', '@x')
        self.assertEqual(r.returncode, 0, r.stderr)
        k = self.arbeit / 'kanaele' / 'alt'
        ms3d = k / 'kit' / 'lib' / 'ms3d.js'                   # alte Fassung mit festem Hochformat nachstellen
        import format as F
        text = ms3d.read_text().replace(F.NEU_ASPEKT, F.ALT_ASPEKT).replace(F.NEU_MOTOR, F.ALT_MOTOR)
        ms3d.write_text(text)
        self.assertIn(F.ALT_ASPEKT, ms3d.read_text())
        self.folge('2026-11-05-e', kanal='alt', format='9:16')
        r = lauf('format.py', 'kanal:alt', '16:9', '--lang')
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn('1920 × 1080', r.stdout)
        self.assertIn('behalten ihr Format', r.stdout)
        st = json.loads((k / 'STATUS.json').read_text())
        self.assertEqual((st['format'], st['laenge']), ('16:9', 'lang'))
        self.assertEqual(json.loads((k / 'kit' / 'captions.json').read_text())['y'], 880)
        self.assertIn('data-width="1920"', (k / 'kit' / 'beispiele' / 'beispiel-2d.html').read_text())
        neu = ms3d.read_text()
        self.assertNotIn(F.ALT_ASPEKT, neu)
        self.assertIn('window.MS_FORMAT', neu)
        r = lauf('format.py', 'kanal:alt', '--json')
        self.assertEqual(json.loads(r.stdout)['format'], '16:9')

    def test_kit_start_ms3d_passt_zu_format_werkzeug(self):
        import format as F
        text = (TOOLS.parent / 'vorlagen' / 'kit-start' / 'lib' / 'ms3d.js').read_text()
        self.assertIn(F.NEU_ASPEKT, text)
        self.assertIn(F.NEU_MOTOR, text)


class StimmeTeilenTest(FormatBasis):
    def test_teilen_an_satzgrenzen(self):
        import stimme
        saetze = [('Satz %d ist hier. ' % i) * 40 for i in range(30)]     # je ~720 Zeichen, zusammen ~21.600
        teile = stimme.text_teilen(saetze, 9000)
        self.assertGreaterEqual(len(teile), 3)
        self.assertTrue(all(len(t) <= 9000 for t in teile))
        self.assertEqual(' '.join(teile), ' '.join(s.strip() for s in saetze))
        with self.assertRaises(SystemExit):
            stimme.text_teilen(['x' * 9001], 9000)


if __name__ == '__main__':
    unittest.main()
