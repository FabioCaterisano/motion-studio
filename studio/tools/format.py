"""Format eines Kanals oder einer Folge zeigen und umstellen: Hochformat 9:16 (Reels, TikTok, Shorts) oder Querformat 16:9 (YouTube).
  ms format kanal:<slug>                       zeigt Format, Bildgröße, Länge
  ms format kanal:<slug> 16:9 --lang           Kanal auf Querformat und lange Videos (8 bis 15 Min.) umstellen
  ms format kanal:<slug> 9:16 --kurz           zurück auf Hochformat, kurze Videos (20 bis 90 s)
  ms format <folge> [9:16|16:9] [--lang|--kurz] eine einzelne Folge (nur vor dem Szenenbau sinnvoll)
  ms format --json …                           Ausgabe als JSON (für Agenten)

Beim Umstellen eines Kanals:
  STATUS.json format/laenge, kit/captions.json: Lage und Größe der Untertitel auf den Standard des neuen Formats
  (Schrift, Farben, Animation bleiben), kit/beispiele: Beispiel-Szenen im neuen Format, kit/lib/ms3d.js: alte
  Fassung mit festem Hochformat wird auf die formatfähige Fassung gehoben. Folgen, die es schon gibt, behalten ihr Format.
Neue Kanäle gleich richtig anlegen: ms neu kanal <slug> --vorbild … --format 16:9 --laenge lang"""
from __future__ import annotations

import argparse
import json
import shutil
import sys

import _bau
import _ms

ALT_ASPEKT = 'const ASPEKT = 1080 / 1920;'
NEU_ASPEKT = ("const FORMAT = (typeof window !== 'undefined' && window.MS_FORMAT) || { breite: 1080, hoehe: 1920 };\n"
              "export const BREITE = FORMAT.breite, HOEHE = FORMAT.hoehe;\n"
              "const ASPEKT = BREITE / HOEHE;")
ALT_MOTOR = 'const W = o.breite || 1080, H = o.hoehe || 1920;'
NEU_MOTOR = ("const cw = o.canvas && o.canvas.getAttribute && +o.canvas.getAttribute('width'), "
             "ch = o.canvas && o.canvas.getAttribute && +o.canvas.getAttribute('height');\n"
             "  const W = o.breite || cw || BREITE, H = o.hoehe || ch || HOEHE;")


def ms3d_heben(datei) -> bool:
    """Hebt eine alte ms3d.js (festes Hochformat) auf die formatfähige Fassung. Nur die zwei bekannten Zeilen."""
    if not datei.exists():
        return False
    text = datei.read_text(encoding='utf-8')
    if ALT_ASPEKT not in text or ALT_MOTOR not in text:
        return False
    datei.write_text(text.replace(ALT_ASPEKT, NEU_ASPEKT).replace(ALT_MOTOR, NEU_MOTOR), encoding='utf-8')
    return True


def captions_anpassen(datei, quer: bool) -> list[str]:
    """Lage und Größe der Untertitel auf den Standard des Formats. Gibt die geänderten Felder zurück."""
    if not datei.exists():
        return []
    d = _ms.json_lesen(datei, {}) or {}
    std = _bau.caption_standard(quer)
    geaendert = [k for k in _bau.CAPTION_GEOMETRIE if d.get(k) != std[k]]
    for k in geaendert:
        d[k] = std[k]
    if geaendert:
        d['_y'] = (f'Oberkante der Caption-Zeile in px (Bild {1080 if quer else 1920} hoch). '
                   f'Alles Wichtige im Bild bleibt oberhalb von y - {80 if quer else 125}.')
        _ms.json_schreiben(datei, d)
    return geaendert


def kanal_umstellen(kdir, fmt: str, laenge: str) -> list[str]:
    alt = _ms.format_von(kdir)
    quer = fmt == '16:9'
    meldungen = []
    _ms.status_setzen(kdir, None, None, format=fmt, laenge=laenge)
    if alt['format'] != fmt:
        felder = captions_anpassen(kdir / 'kit' / 'captions.json', quer)
        if felder:
            meldungen.append(f'kit/captions.json: {", ".join(felder)} auf den Standard für {fmt} gesetzt (Stil bleibt)')
        start = _ms.HEIM / 'vorlagen' / 'kit-start' / ('beispiele-16x9' if quer else 'beispiele')
        if start.exists():
            shutil.copytree(start, kdir / 'kit' / 'beispiele', dirs_exist_ok=True)
            meldungen.append(f'kit/beispiele: Beispiel-Szenen im Format {fmt}')
        if ms3d_heben(kdir / 'kit' / 'lib' / 'ms3d.js'):
            meldungen.append('kit/lib/ms3d.js: auf die formatfähige Fassung gehoben')
        folgen = [st['_ordner'] for st in _ms.alle_status()
                  if st.get('art') != 'kanal' and st.get('kanal') == kdir.name and st.get('format', alt['format']) != fmt]
        if folgen:
            meldungen.append(f'{len(folgen)} vorhandene Folge(n) behalten ihr Format {alt["format"]} (z. B. {folgen[0]})')
    _ms.log(f'Format {fmt}, {laenge}', ziel=_ms.ziel_name(kdir))
    return meldungen


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('ziel', help='kanal:<slug> oder Folge')
    ap.add_argument('format', nargs='?', help='9:16 oder 16:9')
    ap.add_argument('--lang', action='store_true', help='lange Videos (8 bis 15 Min.)')
    ap.add_argument('--kurz', action='store_true', help='kurze Videos (20 bis 90 s)')
    ap.add_argument('--json', action='store_true')
    a = ap.parse_args()
    if a.lang and a.kurz:
        raise SystemExit('FEHLER: --lang oder --kurz, nicht beides.')
    d = _ms.ziel_pfad(a.ziel)
    st = _ms.status_lesen(d)
    if not st:
        raise SystemExit(f'FEHLER: {d} hat kein STATUS.json.')
    meldungen = []
    if a.format or a.lang or a.kurz:
        alt = _ms.format_von(d)
        fmt = _ms.format_name(a.format) if a.format else alt['format']
        laenge = 'lang' if a.lang else 'kurz' if a.kurz else alt['laenge']
        if st.get('art') == 'kanal':
            meldungen = kanal_umstellen(d, fmt, laenge)
        else:
            if (d / 'build' / 'index.html').exists() and fmt != alt['format']:
                meldungen.append('Achtung: index.html gibt es schon. Gebaute Szenen haben das alte Format, '
                                 'ms szenen schreibt index.html neu, die Szenen selbst müssen neu gebaut werden.')
            _ms.status_setzen(d, None, None, format=fmt, laenge=laenge)
    f = _ms.format_von(d)
    if a.json:
        print(json.dumps(dict(f, ziel=_ms.ziel_name(d), meldungen=meldungen), ensure_ascii=False))
        return 0
    art = 'Querformat' if f['quer'] else 'Hochformat'
    dauer = '8 bis 15 Min., Bau in Kapiteln' if f['laenge'] == 'lang' else '20 bis 90 s'
    print(f'{_ms.ziel_name(d)}: {f["format"]} {art}, {f["breite"]} × {f["hoehe"]} px, Länge {f["laenge"]} ({dauer})')
    for m in meldungen:
        print(f'  {m}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
