"""Motion-Studio aktualisieren: neueste Fassung über den Mitglieder-Zugang holen, installieren, Stand zeigen
  ms update            lädt die neue Fassung (systeme.skaile.de, Schlüssel aus ~/.skaile/zugang), ersetzt die Dateien im Repo-Ordner
                       (eigene Dateien bleiben), installiert (install.sh, Arbeitsordner und Einstellungen bleiben) und zeigt alte und neue Version
  ms update --pruefen  zeigt nur, ob es eine neuere Version gibt
Sebastian 23.10.2026: Ein Mitglied hatte das Repo gezogen, aber nicht neu installiert. Sein Studio blieb auf dem ersten Stand
(ohne Pixel-Crew). Darum ein Befehl für alles. Eigene Änderungen in der Installation gehen dabei verloren (sie gehören ins Repo).
26.11.2026: Die Repos werden privat. Statt git pull kommt die Fassung als Zip über den Mitglieder-Zugang. Der Name des einen
Oberordners im Zip (sebaskauf-motion-studio-<sha7>) ist der Stand."""
from __future__ import annotations

import argparse
import datetime as dt
import os
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

import _ms

SYSTEM = 'motion-studio'
ADRESSE = os.environ.get('SKAILE_ZUGANG_ADRESSE', 'https://systeme.skaile.de') + f'/v1/{SYSTEM}.zip'
KEIN_ZUGANG = ('Für diesen Download fehlt der Zugang aus der SKAILE Academy. Nimm den aktuellen Prompt aus der Community.\n'
               '(Erwartet in ~/.skaile/zugang. Schick den Setup-Prompt aus der Lektion noch einmal, er legt die Datei an.)')
STAND_DATEI = '.skaile-stand'


def git(repo: Path, *args) -> subprocess.CompletedProcess:
    return subprocess.run(['git', '-C', str(repo), *args], capture_output=True, text=True, encoding='utf-8', errors='replace')


def zugang() -> str:
    wert = os.environ.get('SKAILE_ZUGANG', '').strip()
    if not wert:
        try:
            wert = (Path.home() / '.skaile' / 'zugang').read_text(encoding='utf-8').strip().splitlines()[0].strip()
        except (OSError, IndexError):
            wert = ''
    if not wert:
        raise SystemExit(f'FEHLER: {KEIN_ZUGANG}')
    return wert


def laden(ziel: Path) -> None:
    """Zip über den Zugang nach ziel. Bei Fehler: Text des Dienstes 1:1 zeigen und abbrechen."""
    req = urllib.request.Request(ADRESSE, headers={'X-Skaile-Zugang': zugang(), 'User-Agent': 'motion-studio-update'})
    try:
        with urllib.request.urlopen(req, timeout=120) as r, open(ziel, 'wb') as f:
            shutil.copyfileobj(r, f)
    except urllib.error.HTTPError as e:
        text = e.read().decode('utf-8', 'replace').strip()
        raise SystemExit(f'FEHLER ({e.code}): {text or "Der Download-Dienst hat abgelehnt."}')
    except (urllib.error.URLError, OSError) as e:
        raise SystemExit(f'FEHLER: Der Download-Dienst ist gerade nicht erreichbar ({e}). Versuch es in ein paar Minuten noch einmal.')


def oberordner(paket: Path, ziel: Path) -> Path:
    with zipfile.ZipFile(paket) as z:
        namen = [n for n in z.namelist() if n.strip('/')]
        oben = {n.split('/', 1)[0] for n in namen}
        if len(oben) != 1 or not any('/' in n for n in namen):
            raise SystemExit('FEHLER: Das Paket hat nicht genau einen Oberordner. Nichts geändert.')
        for n in namen:
            if n.startswith('/') or '..' in Path(n).parts:
                raise SystemExit(f'FEHLER: unsicherer Pfad im Paket ({n}). Nichts geändert.')
        z.extractall(ziel)
        for info in z.infolist():  # zipfile verliert die Ausführungsrechte, das Zip trägt sie mit
            modus = (info.external_attr >> 16) & 0o777
            if modus and not info.is_dir():
                (ziel / info.filename).chmod(modus)
    return ziel / oben.pop()


def ueberkopieren(quelle: Path, repo: Path) -> int:
    """Dateien aus dem Paket ersetzen die alten, eigene Dateien im Repo-Ordner bleiben liegen."""
    n = 0
    for p in quelle.rglob('*'):
        if p.is_file():
            z = repo / p.relative_to(quelle)
            z.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, z)  # mit Rechten
            n += 1
    return n


def stand_repo(repo: Path) -> str:
    try:
        return (repo / STAND_DATEI).read_text(encoding='utf-8').splitlines()[0].strip()
    except (OSError, IndexError):
        return git(repo, 'log', '-1', '--format=%h vom %cs').stdout.strip() if (repo / '.git').exists() else ''


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--pruefen', action='store_true')
    a = ap.parse_args()
    cfg = _ms.config()
    # Ohne Eintrag nie auf den aktuellen Ordner ausweichen: update kopiert Dateien in diesen Ordner.
    repo = Path(cfg['repo']).expanduser() if cfg.get('repo') else None
    if repo is None or not repo.is_absolute() or not (repo / 'install.sh').is_file():
        raise SystemExit(f'FEHLER: Repo nicht gefunden ({repo}). Setup-Prompt noch einmal ausführen (lädt neu).')
    alt = stand_repo(repo)
    installiert = cfg.get('version') or 'unbekannt (vor dem 23.10.)'
    with tempfile.TemporaryDirectory(prefix='ms-update-') as tmp:
        paket = Path(tmp) / f'{SYSTEM}.zip'
        laden(paket)
        neu_ordner = oberordner(paket, Path(tmp) / 'x')
        neu = neu_ordner.name.rsplit('-', 1)[-1]
        print(f'Installiert: {installiert}\nRepo:        {alt or "?"}\nNeueste:     {neu}')
        if a.pruefen:
            aktuell = installiert.split()[0] == neu
            print('Aktuell.' if aktuell else 'Es gibt eine neuere Version: ms update')
            return
        n = ueberkopieren(neu_ordner, repo)
    stand = f'{neu} vom {dt.date.today().isoformat()} (Mitglieder-Zugang)'
    (repo / STAND_DATEI).write_text(stand + '\n', encoding='utf-8')
    print(f'{n} Dateien aus dem Paket übernommen, eigene Dateien im Repo-Ordner sind geblieben.')
    bash = shutil.which('bash') or 'bash'
    r = subprocess.run([bash, str(repo / 'install.sh'), '--arbeit', str(_ms.arbeit())], cwd=str(repo), text=True,
                       capture_output=True, encoding='utf-8', errors='replace')
    print('\n'.join(l for l in (r.stdout or '').splitlines() if l.strip())[-1500:])
    if r.returncode:
        raise SystemExit(f'FEHLER: install.sh (Code {r.returncode}): {(r.stderr or "").strip()[-400:]}')
    print(f'Aktualisiert auf {stand}. Claude Code einmal neu starten, damit neue Skills und Agenten geladen werden.')


if __name__ == '__main__':
    main()
