"""Meldet Motion-Studio als Reiter „Studio“ in der Kommandozentrale an (Agentic OS ab 0.6.0).

Schreibt genau eine Datei: ~/.skaile/systeme/studio.json (Windows: %USERPROFILE%\\.skaile\\systeme\\studio.json).
Die Kommandozentrale zeigt den Reiter, sobald die Datei da ist, ohne Neustart. Am Plugin wird nichts geändert,
nichts geklont, gebaut oder kopiert, und Obsidian muss nicht neu laden. macOS, Windows, Linux; nur Standardbibliothek.

  python3 einbauen.py                  anmelden (Windows im Bash-Werkzeug: py -3 oder python statt python3)
  python3 einbauen.py --heim <ordner>  Installationsordner angeben (Standard: <CLAUDE_CONFIG_DIR|~/.claude>/motion-studio)
  python3 einbauen.py --pruefen        nur zeigen, was geschrieben würde, nichts ändern
  python3 einbauen.py --abmelden       Anmeldung löschen, der Reiter verschwindet
  python3 einbauen.py --selbsttest     prüft dieses Skript in einem Wegwerf-Ordner

Frühere Aufrufe (--vault, --quelle, --trocken) werden angenommen und ignoriert: Es gibt nichts mehr einzubauen.
Exit-Codes: 0 angemeldet, geprüft oder abgemeldet · 1 Motion-Studio nicht installiert oder Datei nicht schreibbar.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ID = 'studio'
STANDARD_PORT = 8777


def sag(text: str) -> None:
    print(text, flush=True)


def heim_finden(arg: str | None) -> Path:
    """Installationsordner (HEIM): Argument, sonst Zeiger ~/.motion-studio-heim (alter Reiter), sonst CLAUDE_CONFIG_DIR/motion-studio."""
    if arg:
        return Path(arg).expanduser()
    zeiger = Path.home() / '.motion-studio-heim'
    try:
        p = Path(zeiger.read_text(encoding='utf-8').strip())
        if str(p) and (p / 'dashboard/server.py').is_file():
            return p
    except OSError:
        pass
    return Path(os.environ.get('CLAUDE_CONFIG_DIR') or Path.home() / '.claude') / 'motion-studio'


def systeme_ordner() -> Path:
    """os.homedir() der Kommandozentrale: Path.home() ist unter Windows %USERPROFILE%, sonst $HOME."""
    return Path.home() / '.skaile' / 'systeme'


def pfad(p: Path | str) -> str:
    """Absolut und immer mit / (Windows: C:/Users/…), so wie die Kommandozentrale es erwartet."""
    return Path(p).expanduser().resolve().as_posix()


def anmeldung(heim: Path) -> dict:
    try:
        konfig = json.loads((heim / 'config.json').read_text(encoding='utf-8'))
    except (OSError, ValueError):
        konfig = {}
    try:
        port = int(konfig.get('dashboard_port') or STANDARD_PORT)
    except (TypeError, ValueError):
        port = STANDARD_PORT
    d = {
        'id': ID,
        'name': 'Studio',
        'system': 'motion-studio',
        'agent': 'motion-regie',
        'ordner': pfad(heim),
        'daten': pfad(heim),
    }
    if konfig.get('version'):
        d['version'] = str(konfig['version'])
    if konfig.get('arbeitsordner'):
        d['arbeitsordner'] = pfad(konfig['arbeitsordner'])
    d['port'] = port if 1024 < port < 65536 else STANDARD_PORT
    d['angemeldet'] = datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    return d


def schreiben(ziel: Path, d: dict) -> None:
    """Erst in eine versteckte Nachbardatei, dann umbenennen: Die Kommandozentrale sieht nie eine halbe Datei."""
    ziel.parent.mkdir(parents=True, exist_ok=True)
    tmp = ziel.with_name(f'.{ziel.name}.tmp')
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    os.replace(tmp, ziel)


def ausfuehren(heim_arg: str | None, pruefen: bool, abmelden: bool) -> int:
    ziel = systeme_ordner() / f'{ID}.json'
    if abmelden:
        if ziel.exists():
            ziel.unlink()
            sag(f'Abgemeldet: {ziel} gelöscht. Der Reiter „Studio“ verschwindet.')
        else:
            sag(f'Nichts zu tun: {ziel} gibt es nicht.')
        return 0
    heim = heim_finden(heim_arg)
    if not (heim / 'dashboard/server.py').is_file():
        sag(f'FEHLER: Motion-Studio ist nicht installiert ({(heim / "dashboard/server.py").as_posix()} fehlt). '
            'Erst install.sh aus dem Motion-Studio-Repo ausführen, dann mich noch einmal.')
        return 1
    d = anmeldung(heim)
    text = json.dumps(d, ensure_ascii=False, indent=2)
    if pruefen:
        sag(f'Prüfung, nichts geändert. Würde schreiben: {ziel.as_posix()}\n{text}')
        return 0
    try:
        schreiben(ziel, d)
    except OSError as e:
        sag(f'FEHLER: {ziel.as_posix()} nicht schreibbar: {e}')
        return 1
    sag(f'Angemeldet: {ziel.as_posix()}')
    sag(ziel.read_text(encoding='utf-8').rstrip())
    sag('Der Reiter „Studio“ erscheint sofort in der Kommandozentrale (ab Version 0.6.0). Am Plugin wurde nichts geändert.')
    return 0


def selbsttest() -> int:
    """Wegwerf-Ordner als Benutzerordner, nie der echte."""
    with tempfile.TemporaryDirectory() as t:
        alt = {k: os.environ.get(k) for k in ('HOME', 'USERPROFILE', 'CLAUDE_CONFIG_DIR')}
        os.environ['HOME'] = os.environ['USERPROFILE'] = t
        os.environ.pop('CLAUDE_CONFIG_DIR', None)
        try:
            heim = Path(t) / '.claude' / 'motion-studio'
            assert ausfuehren(None, False, False) == 1, 'ohne Installation muss Exit 1 kommen'
            assert not (Path(t) / '.skaile').exists(), 'ohne Installation darf nichts geschrieben werden'
            (heim / 'dashboard').mkdir(parents=True)
            (heim / 'dashboard/server.py').write_text('# probe\n', encoding='utf-8')
            (heim / 'config.json').write_text(json.dumps({'arbeitsordner': str(Path(t) / 'Motion Studio'), 'version': 'abc1234 vom 2026-11-27',
                                                          'dashboard_port': 8780}), encoding='utf-8')
            assert ausfuehren(None, True, False) == 0
            ziel = Path(t) / '.skaile/systeme/studio.json'
            assert not ziel.exists(), '--pruefen darf nichts schreiben'
            assert ausfuehren(None, False, False) == 0
            d = json.loads(ziel.read_text(encoding='utf-8'))
            for k in ('id', 'name', 'ordner'):
                assert d.get(k), f'Pflichtfeld {k} fehlt'
            assert d['id'] == ziel.stem == 'studio' and d['name'] == 'Studio' and d['agent'] == 'motion-regie'
            assert d['ordner'] == d['daten'] == heim.resolve().as_posix() and '\\' not in d['ordner']
            assert d['port'] == 8780 and d['version'].startswith('abc1234') and d['arbeitsordner'].endswith('/Motion Studio')
            assert not list(ziel.parent.glob('.*.tmp')), 'Zwischendatei liegengeblieben'
            assert ausfuehren(None, False, True) == 0 and not ziel.exists(), '--abmelden muss die Datei löschen'
            (heim / 'config.json').write_text('kaputt', encoding='utf-8')
            assert ausfuehren(str(heim), False, False) == 0 and json.loads(ziel.read_text(encoding='utf-8'))['port'] == STANDARD_PORT
        finally:
            for k, v in alt.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
    sag('Selbsttest ok')
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--heim')
    ap.add_argument('--pruefen', action='store_true')
    ap.add_argument('--abmelden', action='store_true')
    ap.add_argument('--selbsttest', action='store_true')
    ap.add_argument('--vault', help=argparse.SUPPRESS)
    ap.add_argument('--quelle', help=argparse.SUPPRESS)
    ap.add_argument('--trocken', action='store_true', help=argparse.SUPPRESS)
    a = ap.parse_args()
    if a.selbsttest:
        return selbsttest()
    if a.vault or a.quelle or a.trocken:
        sag('Hinweis: --vault, --quelle und --trocken gelten nicht mehr. Es wird nichts eingebaut, nur angemeldet.')
    return ausfuehren(a.heim, a.pruefen, a.abmelden)


if __name__ == '__main__':
    sys.exit(main())
