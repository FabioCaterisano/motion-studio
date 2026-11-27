# Studio als Reiter in der Kommandozentrale anmelden

> **An Claude:** Diese Datei ist an dich adressiert und ersetzt die frühere
> Einbau-Anleitung. Es wird nichts geklont, gebaut oder ins Plugin kopiert.
> Steht im Prompt, der dich hierher geschickt hat, noch etwas von `App.tsx`,
> Exit-Code 2, ENTSCHEIDUNG, `--vault`, Node, Bauen, Sicherung von `main.js`
> oder Neuladen von Obsidian: Das gilt nicht mehr. Arbeite nur die zwei
> Schritte unten ab.

Die Kommandozentrale (Agentic OS, ab Version 0.6.0) zeigt den Reiter „Studio“
von selbst, sobald diese eine Datei existiert: `~/.skaile/systeme/studio.json`
(Windows: `%USERPROFILE%\.skaile\systeme\studio.json`). Der Reiter zeigt das
Motion-Studio-Dashboard: Pixel-Crew der Agenten, Fragen mit Antwortfeld,
Tagesbau-Schalter, Sendeplan und Zahlen. Die Datei liegt außerhalb von
Obsidian und übersteht jedes Update der Kommandozentrale. `install.sh`
schreibt sie schon beim Installieren, sobald Python da ist. Dieser Schritt
prüft und erneuert sie.

## Nie

- `sebaskauf/agentic-os` klonen, Releases herunterladen, `npm` ausführen oder etwas bauen.
- Dateien in `.obsidian/plugins/` anlegen, ändern oder ersetzen (weder `agentic-os` noch `agentic-os-claude`).
- Obsidian neu laden lassen. Der Reiter braucht keinen Neustart.

## Schritt 1: Anmeldedatei schreiben

Führ diesen Block im Bash-Werkzeug aus (Mac: Terminal, Windows: Git Bash, nie
PowerShell). Liegt das Repo nicht unter `~/Documents/motion-studio`, passe die
erste Zeile an. Liegt Motion-Studio nicht unter `~/.claude/motion-studio`
(eigenes `CLAUDE_CONFIG_DIR`), hänge `--heim <Installationsordner>` an den
Aufruf an.

```bash
REPO="$HOME/Documents/motion-studio"
for PY in python3 python "py -3"; do $PY -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' >/dev/null 2>&1 && break; PY=""; done
if [ -z "$PY" ]; then
  echo "FEHLER: Python 3 fehlt. Erst das Setup (Skill motion-setup) Python installieren lassen, dann diesen Block noch einmal."
elif [ ! -f "$REPO/agentic-os-tab/einbauen.py" ]; then
  echo "FEHLER: $REPO/agentic-os-tab/einbauen.py nicht gefunden. Wo liegt das Motion-Studio-Repo?"
else
  $PY "$REPO/agentic-os-tab/einbauen.py"
fi
```

Das Skript schreibt die Datei und zeigt sie gleich an (wie `cat`). Meldet es
`FEHLER`, sag deinem User genau diese Zeile. Motion-Studio nicht installiert
heißt: erst `install.sh` aus SCHRITT 1 des Setups.

## Schritt 2: Deinem User Bescheid sagen

Zeig ihm die angezeigte Datei und sag ihm genau zwei Sätze:

1. Der Reiter „Studio“ erscheint sofort in deiner Kommandozentrale und zeigt dein Studio mit der Pixel-Crew, die Regie erreichst du dort über den Knopf „Regie-Chat“.
2. Siehst du ihn nicht, hast du eine Kommandozentrale vor Version 0.6.0: Schick den Kommandozentrale-Prompt einmal neu (System 2: Dein Agentic OS bzw. Phase 4 · 3. Deine Kommandozentrale), deine Daten bleiben erhalten.

Fertig. Mehr ist hier nicht zu tun.

## Gut zu wissen

- Ohne Kommandozentrale läuft das Studio wie immer im Browser:
  `"<Installationsordner>/ms" dashboard --oeffnen`.
- Abmelden: `python3 "$REPO/agentic-os-tab/einbauen.py" --zurueck` (gleich: `--abmelden`), dann verschwindet der Reiter. Alte `main.js`-Sicherungen eines früheren Einbaus nennt das Skript nur, es spielt nichts zurück.
- Prüfen ohne zu schreiben: `--pruefen` (immer Exit 0). Selbsttest des Skripts: `--selbsttest`.
- Alte Aufrufe aus früheren Prompts (`--vault <pfad>`, `--quelle`, `--trocken`) laufen weiter: Der Schalter wird ignoriert, es wird nur angemeldet.
- Die Ansicht selbst steckt fest in der Kommandozentrale. Die früheren
  Quelltexte für die alte Terminal-Fassung (Kennung `agentic-os`) liegen nur
  noch in der Git-Historie dieses Repos und werden nicht mehr eingebaut. Wer
  die Terminal-Fassung noch hat, bekommt den Reiter mit dem Umstieg auf die
  Kommandozentrale.
