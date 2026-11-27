"""Meldet Motion-Studio als Reiter „Studio“ in der Kommandozentrale an (Agentic OS ab 0.6.0).

Schreibt genau eine Datei: ~/.skaile/systeme/studio.json (Windows: %USERPROFILE%\\.skaile\\systeme\\studio.json).
Die Kommandozentrale zeigt den Reiter, sobald die Datei da ist, ohne Neustart. Am Plugin wird nichts geändert,
nichts geklont, gebaut oder kopiert, und Obsidian muss nicht neu laden. macOS, Windows, Linux; nur Standardbibliothek.

  python3 einbauen.py                  anmelden (Windows im Bash-Werkzeug: py -3 oder python statt python3)
  python3 einbauen.py --heim <ordner>  Installationsordner angeben (Standard: <CLAUDE_CONFIG_DIR|~/.claude>/motion-studio)
  python3 einbauen.py --pruefen        nur prüfen und zeigen, was geschrieben würde, nichts ändern (immer Exit 0)
  python3 einbauen.py --zurueck [pfad] Anmeldung löschen (Reiter verschwindet). Alte main.js-Sicherungen werden nur genannt,
                                       nie zurückgespielt. Gleich: --abmelden
  python3 einbauen.py --selbsttest     prüft dieses Skript in einem Wegwerf-Ordner

Frühere Aufrufe bleiben gültig: --vault <pfad>, --quelle <ordner>, --trocken und unbekannte Schalter werden angenommen
und ignoriert, es wird kein Vault und kein Plugin mehr angefasst.
Exit-Codes: 0 angemeldet, geprüft oder abgemeldet · 1 nur beim Anmelden: Motion-Studio nicht installiert oder Datei nicht schreibbar.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ID = 'studio'
STANDARD_PORT = 8777
PLUGINS = ('agentic-os', 'agentic-os-claude')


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


def ziel_datei() -> Path:
    return systeme_ordner() / f'{ID}.json'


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


def bestehende_pruefen(ziel: Path) -> str:
    """Kurzer Befund zur vorhandenen Anmeldung: fehlt, kaputt, zeigt ins Leere oder gültig."""
    if not ziel.exists():
        return 'keine'
    try:
        d = json.loads(ziel.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return 'kaputt (kein gültiges JSON), wird beim Anmelden ersetzt'
    if not isinstance(d, dict) or d.get('id') != ID or not d.get('name') or not d.get('ordner'):
        return 'unvollständig (id, name oder ordner fehlt), wird beim Anmelden ersetzt'
    if not (Path(d['ordner']) / 'dashboard/server.py').is_file():
        return f'zeigt auf {d["ordner"]}, dort fehlt dashboard/server.py, wird beim Anmelden ersetzt'
    return f'gültig, zeigt auf {d["ordner"]}'


# ---------------------------------------------------------------- alte Sicherungen (nur nennen, nie zurückspielen)
def obsidian_json() -> Path:
    if platform.system() == 'Darwin':
        return Path.home() / 'Library/Application Support/obsidian/obsidian.json'
    if platform.system() == 'Windows':
        return Path(os.environ.get('APPDATA') or Path.home() / 'AppData/Roaming') / 'obsidian/obsidian.json'
    return Path(os.environ.get('XDG_CONFIG_HOME') or Path.home() / '.config') / 'obsidian/obsidian.json'


def plugin_ordner(pfad_arg: str | None) -> list[Path]:
    """Plugin-Ordner, in denen ein früherer Einbau main.js gesichert haben kann. Nur lesen."""
    kandidaten: list[Path] = []
    if pfad_arg:
        p = Path(pfad_arg).expanduser()
        kandidaten += [p if p.is_dir() else p.parent] + [p / '.obsidian/plugins' / n for n in PLUGINS]
    else:
        try:
            vaults = (json.loads(obsidian_json().read_text(encoding='utf-8')).get('vaults') or {}).values()
        except (OSError, ValueError, AttributeError):
            vaults = []
        for v in vaults:
            if isinstance(v, dict) and v.get('path'):
                kandidaten += [Path(str(v['path'])) / '.obsidian/plugins' / n for n in PLUGINS]
    gesehen, aus = set(), []
    for k in kandidaten:
        if k.is_dir() and k not in gesehen:
            gesehen.add(k)
            aus.append(k)
    return aus


def alte_sicherungen(pfad_arg: str | None) -> list[Path]:
    funde: list[Path] = []
    for ordner in plugin_ordner(pfad_arg):
        funde += sorted(ordner.glob('main.js.bak-vor-*'))
    return funde


# ---------------------------------------------------------------- die drei Handlungen
def anmelden(heim_arg: str | None) -> int:
    ziel = ziel_datei()
    heim = heim_finden(heim_arg)
    if not (heim / 'dashboard/server.py').is_file():
        sag(f'FEHLER: Motion-Studio ist nicht installiert ({(heim / "dashboard/server.py").as_posix()} fehlt). '
            'Erst install.sh aus dem Motion-Studio-Repo ausführen, dann mich noch einmal.')
        return 1
    try:
        schreiben(ziel, anmeldung(heim))
    except OSError as e:
        sag(f'FEHLER: {ziel.as_posix()} nicht schreibbar: {e}')
        return 1
    sag(f'Angemeldet: {ziel.as_posix()}')
    sag(ziel.read_text(encoding='utf-8').rstrip())
    sag('Der Reiter „Studio“ erscheint sofort in der Kommandozentrale (ab Version 0.6.0). Am Plugin wurde nichts geändert, '
        'Obsidian muss nicht neu laden.')
    return 0


def pruefen(heim_arg: str | None) -> int:
    ziel = ziel_datei()
    heim = heim_finden(heim_arg)
    installiert = (heim / 'dashboard/server.py').is_file()
    sag('Prüfung, nichts geändert.')
    sag(f'  Motion-Studio installiert: {"ja, " + heim.as_posix() if installiert else "nein, " + (heim / "dashboard/server.py").as_posix() + " fehlt"}')
    sag(f'  Anmeldung {ziel.as_posix()}: {bestehende_pruefen(ziel)}')
    if installiert:
        sag('  Würde schreiben:\n' + json.dumps(anmeldung(heim), ensure_ascii=False, indent=2))
        sag('Nächster Schritt: ohne Schalter aufrufen, dann ist der Reiter „Studio“ angemeldet. Es wird nichts eingebaut, '
            'Obsidian muss nicht neu laden, kein Vault wird angefasst.')
    else:
        sag('Nächster Schritt: erst install.sh aus dem Motion-Studio-Repo ausführen.')
    return 0


def zurueck(pfad_arg: str | None) -> int:
    ziel = ziel_datei()
    if ziel.exists():
        ziel.unlink()
        sag(f'Abgemeldet: {ziel.as_posix()} gelöscht. Der Reiter „Studio“ verschwindet.')
    else:
        sag(f'Keine Anmeldung vorhanden ({ziel.as_posix()}), nichts gelöscht.')
    alt = alte_sicherungen(pfad_arg)
    if alt:
        sag('Von einem früheren Einbau liegen noch Sicherungen der Plugin-Datei. Ich spiele nichts zurück, '
            'denn das würde die heutige Kommandozentrale durch eine alte Fassung ersetzen:')
        for p in alt:
            sag(f'  {p.as_posix()}')
        sag('Nur wenn du weißt, dass du genau diesen Stand willst: von Hand in main.js umbenennen und Obsidian neu laden.')
    return 0


# ---------------------------------------------------------------- Selbsttest
def selbsttest() -> int:
    """Wegwerf-Ordner als Benutzerordner, nie der echte. Prüft alle Aufrufarten, auch die alten."""
    import contextlib
    import io

    def lauf(*args: str) -> tuple[int, str]:
        puffer = io.StringIO()
        with contextlib.redirect_stdout(puffer):
            code = main(list(args))
        return code, puffer.getvalue()

    with tempfile.TemporaryDirectory() as t:
        alt = {k: os.environ.get(k) for k in ('HOME', 'USERPROFILE', 'CLAUDE_CONFIG_DIR', 'APPDATA', 'XDG_CONFIG_HOME')}
        for k in ('HOME', 'USERPROFILE'):
            os.environ[k] = t
        for k in ('CLAUDE_CONFIG_DIR', 'APPDATA', 'XDG_CONFIG_HOME'):
            os.environ.pop(k, None)
        try:
            heim = Path(t) / '.claude' / 'motion-studio'
            ziel = Path(t) / '.skaile/systeme/studio.json'
            # nicht installiert: anmelden scheitert sauber, prüfen meldet es mit Exit 0, nichts geschrieben
            assert lauf()[0] == 1 and not (Path(t) / '.skaile').exists(), 'ohne Installation: Exit 1 und nichts schreiben'
            code, aus = lauf('--pruefen')
            assert code == 0 and 'installiert: nein' in aus and not ziel.exists(), aus
            # installiert
            (heim / 'dashboard').mkdir(parents=True)
            (heim / 'dashboard/server.py').write_text('# probe\n', encoding='utf-8')
            (heim / 'config.json').write_text(json.dumps({'arbeitsordner': str(Path(t) / 'Motion Studio'), 'version': 'abc1234 vom 2026-11-27',
                                                          'dashboard_port': 8780}), encoding='utf-8')
            code, aus = lauf('--pruefen')
            assert code == 0 and 'Anmeldung' in aus and ': keine' in aus and 'Würde schreiben' in aus and not ziel.exists(), aus
            assert lauf()[0] == 0
            d = json.loads(ziel.read_text(encoding='utf-8'))
            for k in ('id', 'name', 'ordner'):
                assert d.get(k), f'Pflichtfeld {k} fehlt'
            assert d['id'] == ziel.stem == 'studio' and d['name'] == 'Studio' and d['agent'] == 'motion-regie'
            assert d['ordner'] == d['daten'] == heim.resolve().as_posix() and '\\' not in d['ordner']
            assert d['port'] == 8780 and d['version'].startswith('abc1234') and d['arbeitsordner'].endswith('/Motion Studio')
            assert not list(ziel.parent.glob('.*.tmp')), 'Zwischendatei liegengeblieben'
            code, aus = lauf('--pruefen')
            assert code == 0 and 'gültig' in aus, aus
            # alte Schalter: --vault wird ignoriert und meldet trotzdem an, unbekannte Schalter auch
            ziel.unlink()
            vault = Path(t) / 'Vault'
            plugin = vault / '.obsidian/plugins/agentic-os'
            plugin.mkdir(parents=True)
            (plugin / 'main.js').write_text('neu', encoding='utf-8')
            (plugin / 'main.js.bak-vor-studio-202610221200').write_text('alt', encoding='utf-8')
            code, aus = lauf('--vault', str(vault), '--irgendwas')
            assert code == 0 and ziel.exists() and 'kein Vault' in aus, aus
            assert (plugin / 'main.js').read_text(encoding='utf-8') == 'neu', '--vault darf das Plugin nicht anfassen'
            # --zurueck mit Pfad: Anmeldung weg, Sicherung nur genannt, main.js unverändert
            code, aus = lauf('--zurueck', str(vault))
            assert code == 0 and not ziel.exists() and 'main.js.bak-vor-studio-202610221200' in aus, aus
            assert (plugin / 'main.js').read_text(encoding='utf-8') == 'neu' and (plugin / 'main.js.bak-vor-studio-202610221200').exists()
            # --zurueck ohne Pfad findet den Vault über obsidian.json, zweimal hintereinander ist harmlos
            oj = obsidian_json()
            oj.parent.mkdir(parents=True, exist_ok=True)
            oj.write_text(json.dumps({'vaults': {'x': {'path': str(vault), 'open': True}}}), encoding='utf-8')
            code, aus = lauf('--zurueck')
            assert code == 0 and 'Keine Anmeldung' in aus and 'main.js.bak-vor-studio' in aus, aus
            assert (plugin / 'main.js').read_text(encoding='utf-8') == 'neu'
            assert lauf('--abmelden')[0] == 0
            # kaputte Anmeldung wird erkannt und beim Anmelden ersetzt, kaputte config.json gibt den Standardport
            ziel.parent.mkdir(parents=True, exist_ok=True)
            ziel.write_text('kaputt', encoding='utf-8')
            assert 'kaputt' in lauf('--pruefen')[1]
            (heim / 'config.json').write_text('kaputt', encoding='utf-8')
            assert lauf('--heim', str(heim))[0] == 0 and json.loads(ziel.read_text(encoding='utf-8'))['port'] == STANDARD_PORT
        finally:
            for k, v in alt.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v
    sag('Selbsttest ok')
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--heim')
    ap.add_argument('--pruefen', action='store_true')
    ap.add_argument('--zurueck', nargs='?', const='', default=None, metavar='PFAD')
    ap.add_argument('--abmelden', action='store_true')
    ap.add_argument('--selbsttest', action='store_true')
    ap.add_argument('--vault', help=argparse.SUPPRESS)
    ap.add_argument('--quelle', help=argparse.SUPPRESS)
    ap.add_argument('--trocken', action='store_true', help=argparse.SUPPRESS)
    a, unbekannt = ap.parse_known_args(argv)
    if a.selbsttest:
        return selbsttest()
    if a.vault or a.quelle or a.trocken or unbekannt:
        alt = ' '.join(x for x in (['--vault'] if a.vault else []) + (['--quelle'] if a.quelle else [])
                       + (['--trocken'] if a.trocken else []) + unbekannt)
        sag(f'Hinweis: {alt} gilt nicht mehr und wird ignoriert. Es wird kein Vault und kein Plugin mehr angefasst, '
            'nur die Anmeldung in ~/.skaile/systeme/ geschrieben.')
    if a.zurueck is not None or a.abmelden:
        return zurueck(a.zurueck or None)
    if a.pruefen:
        return pruefen(a.heim)
    return anmelden(a.heim)


if __name__ == '__main__':
    sys.exit(main())
