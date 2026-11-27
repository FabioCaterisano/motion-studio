# Setup-Prompt

Kopier den ganzen Block unter der Linie und füg ihn in Claude Code ein.
Rechne mit 20 bis 60 Minuten, je nachdem, wie viel auf deinem Rechner schon installiert ist.
Das Setup selbst kostet nichts. Bezahlte Dienste verbindest du nur, wenn du willst.
Voraussetzung: Claude Code läuft. Arbeitest du mit der Kommandozentrale (Agentic OS), erscheint das Studio dort als Reiter „Studio“. Am Plugin wird dafür nichts eingebaut.

---

Installiere mir Motion-Studio über meinen Mitglieder-Zugang aus der SKAILE Academy und richte es auf MICH ein.

Arbeite die Schritte der Reihe nach ab. Du KANNST das alles über das Terminal. Sag nicht "das geht nicht", führ die Befehle wirklich aus. Schlägt etwas fehl, zeig mir die genaue Fehlermeldung und was du brauchst, statt den Schritt als erledigt zu melden oder ihn zu überspringen.

SCHRITT 1: INSTALLIEREN
1. Hol das System über meinen Mitglieder-Zugang aus der SKAILE Academy nach `~/Documents/motion-studio`. Den Download von https://systeme.skaile.de erlaube ich dir ausdrücklich.
   - Leg einen neuen, leeren Hilfsordner an (Mac: `mktemp -d`, Windows: ein neuer Ordner unter `$env:TEMP`), wechsel hinein und lad das Paket: `curl -sSL -w "%{http_code}" -H "X-Skaile-Zugang: {{ZUGANG_COMMUNITY}}" -o "motion-studio.zip" https://systeme.skaile.de/v1/motion-studio.zip` (Windows: `curl.exe` statt `curl`).
   - Gibt der Befehl nicht `200` aus, steht in `motion-studio.zip` ein kurzer Text. Zeig ihn mir wörtlich, lösch den Hilfsordner und hör hier auf, ohne sonst etwas zu ändern.
   - Entpack das Paket im Hilfsordner mit `tar -xf "motion-studio.zip"` (Windows: das tar von Windows, `& "$env:SystemRoot\System32\tar.exe"`). Darin liegt genau ein Ordner, sein Name ist egal. Das ist das System. Liegt dort etwas anderes, brich ab und sag es mir.
   - Gibt es `~/Documents/motion-studio` noch nicht, kopier diesen Ordner dorthin. Gibt es ihn schon (auch als alten Git-Klon), kopier seinen Inhalt darüber: Dateien aus dem Paket ersetzen die alten, meine eigenen Dateien bleiben liegen.
   - Leg den Zugang aus dem Befehl (alles nach `X-Skaile-Zugang: `) als einzige Zeile in `$HOME/.skaile/zugang` ab (Windows: `$env:USERPROFILE\.skaile\zugang`, Mac danach `chmod 600`). Nimm dafür genau den Ordner aus `$HOME` bzw. `$env:USERPROFILE`, rate keinen anderen, damit spätere Updates ihn finden. Lösch dann den Hilfsordner.
   - Fehlt git (das Setup braucht es später für die HyperFrames-Skills), sag mir, wie ich es installiere (Mac: `xcode-select --install`, Windows: `winget install -e --id Git.Git`), und warte. Unter Windows sag mir nach der Installation: „Starte Claude Code im selben Ordner neu, hol diesen Chat mit /resume zurück und schreib ‚weiter‘.“ Erst dann findet Claude Code git.
2. Frag mich EINE Sache: Wo soll mein Arbeitsordner liegen? Vorschlag: `~/MotionStudio`. Dort landen meine Kanäle, Folgen und Sounds.
3. Führ im Repo `./install.sh --arbeit <mein Arbeitsordner>` aus. Unter Windows immer im Bash-Werkzeug (Git Bash), nie in PowerShell, das gilt auch für jeden `ms`-Befehl.
   - Läuft es durch: gut.
   - **Endet es mit Code 2**, liegt bei mir schon etwas mit gleichem Namen, das nicht von Motion-Studio stammt. Lies mir vor, was da liegt, und frag MICH, ob du mit `./install.sh --arbeit <mein Arbeitsordner> --force` ersetzen sollst (vorher wird gesichert). Entscheide das nicht selbst.
4. Sag mir in einem Satz, was installiert ist. Ich muss Claude Code jetzt NICHT neu starten.

SCHRITT 2: SETUP
Lies die installierte Skill-Datei komplett (`~/.claude/skills/motion-setup/SKILL.md`, dazu `OS-DETAILS.md` im selben Ordner) und geh sie jetzt mit mir durch:
- Zuerst `"<Installationsordner>/ms" check --stufe alle` (der Pfad steht am Ende der Ausgabe von install.sh) und mir das Ergebnis als kurze Tabelle zeigen.
- Stufe für Stufe: prüfen, mir sagen, was fehlt und was die Installation macht, nach meinem Ja installieren, wieder prüfen.
- Eine Frage nach der anderen.
- Muss ich Claude Code zwischendurch neu starten (Windows nach winget), sag es mir vorher: Ich starte Claude Code im selben Ordner neu, hole diesen Chat mit /resume zurück und schreibe „weiter“. Dann machst du beim ersten Schritt weiter, der noch nicht ok ist.
- Braucht ein Befehl mein Passwort (Homebrew, sudo), gib mir die Zeile für mein eigenes Terminal und warte, bis ich "fertig" sage.
- Danach das Interview für mein Profil.
- Schlüssel (Apify, ElevenLabs …) zeigst du nie an. Ich trage sie selbst in die `.env` im Arbeitsordner ein.

SCHRITT 3: TAGESBAU (automatisch jeden Tag eigene Folgen, token-sparsam)
Lies `"<Installationsordner>/ms" autopilot --help`. Steht mein Claude-Abo noch nicht im Profil, frag mich EINE Sache: Welches Claude-Abo habe ich, Pro, Max 5x oder Max 20x?
Führ danach `"<Installationsordner>/ms" autopilot abo <pro|max5|max20>` aus und erklär mir den Tagesbau in drei Sätzen:
- Was er macht: Jeden Tag im Bau-Fenster startet er selbst eigene Folgen für meinen Kanal, mit Themen aus meiner Ideenliste und im gelernten Stil. Standard ist 1 Folge am Tag, die Ausgabe sagt, was zu meinem Abo passt. Gepostet wird erst, wenn ich das Posten eingerichtet und je Plattform freigegeben habe.
- Wie er Tokens spart:
  - frische Sitzungen ohne Auto-Gedächtnis und nur mit den MCP-Servern, die gebraucht werden
  - geplant wird mit Opus, gebaut mit Sonnet (Sonnet spart dabei keine Token, gemessen braucht es eher etwas mehr; es ist Standard, weil die Qualität gleich gut war)
  - eine Wochenbremse hält ihn an, bevor mein Wochenlimit knapp wird, und beim Nutzungslimit pausiert er bis zum Reset
- Kosten: Ohne Frage gibt er nur bis zur Grenze „Ohne Nachfrage frei bis“ aus meinem Profil aus. Was mehr kostet, wartet im Studio auf mein Ja.

Danach:
1. Zeig mir den Vorschlag aus der Ausgabe. Habe ich im Interview schon eine Zahl genannt, nimm sie, sonst frag, ob ich dabei bleibe. Will ich eine andere Zahl: `"<Installationsordner>/ms" autopilot einstellen --pro-tag <Zahl> --fenster 08:00-22:00`.
2. `"<Installationsordner>/ms" autopilot einrichten`. Das legt den Zeitplan an: Mac launchd, Windows Aufgabenplanung, Linux cron, alle 15 Minuten.
3. Zeig mir `ms autopilot` als Beleg.
4. Sag mir: Eingeschaltet wird der Tagesbau erst, wenn mein erster Kanal fertig gelernt ist. Das geht im Studio mit dem Schalter „Tagesbau“ oder mit `ms autopilot an --kanal <slug>`. Läuft er, sehe ich im Studio jeden Agenten als Pixel-Figur bei der Arbeit und kann seine Fragen dort beantworten (Mac. Unter Windows steht die Frage im Studio, beantworten tust du sie in der Regie mit „Mach weiter“).

SCHRITT 4: STUDIO ALS REITER
Das Studio ist mein Dashboard: Pixel-Crew der Agenten, Fragen mit Antwortfeld, Tagesbau-Schalter, Sendeplan und Zahlen. In der Kommandozentrale (Agentic OS) ist es der Reiter „Studio“, ohne Kommandozentrale läuft es im Browser.
1. Lies `~/Documents/motion-studio/agentic-os-tab/EINBAU.md` und arbeite sie ab. Sie meldet das Studio für die Kommandozentrale an: nur eine kleine Datei in meinem Benutzerordner, am Plugin wird nichts geändert, nichts gebaut, Obsidian lädt nicht neu. Ohne Kommandozentrale schadet die Datei nicht.
2. Nutze ich die Kommandozentrale nicht, öffne das Studio mit `"<Installationsordner>/ms" dashboard --oeffnen` und sag mir die Adresse. Hab ich noch die alte Terminal-Fassung, sag mir in einem Satz, dass der Reiter erst nach dem Umstieg auf die Kommandozentrale erscheint (Prompt aus „System 2: Dein Agentic OS“).

SCHRITT 5: ABSCHLUSS
1. Zeig mir als Beleg `"<Installationsordner>/ms" check --stufe alle` und eine kurze Übersicht:
   - Basis ok
   - Profil fertig
   - Sound-Bibliothek ja/nein
   - Blender ja/nein
   - KI-Pakete ja/nein
   - verbundene Dienste
   - Tagesbau eingestellt (Zahl pro Tag, Zeitplan ja/nein)
   - Reiter „Studio“ angemeldet ja/nein
2. Schreib mir zum Schluss eine kurze Rückmeldung zum Weiterleiten an Sebastian: mein System, welche Stufen ok sind, und alles, was gehakt hat (Befehl, genaue Fehlermeldung, wie es gelöst wurde). Höchstens 10 Zeilen, ohne Schlüssel oder Passwörter.
3. Sag mir, wie ich die Regie ab jetzt starte: im Arbeitsordner mit der Regie als Hauptsitzung (so gelten die erlaubten Befehle, und die Regie kann Analyse, Bauer und Prüfer starten). In der Kommandozentrale (Agentic OS) erreiche ich die Regie im Reiter „Studio“ über den Knopf „Regie-Chat“ (er startet sie im Arbeitsordner), oder über „Neuer Chat“ → „Terminal“ mit denselben Befehlen wie hier. Ohne Kommandozentrale Claude Code einmal neu starten, so:
   - Mac/Linux: `cd <Arbeitsordner> && claude --agent motion-regie --model opusplan`
   - Windows PowerShell: `cd <Arbeitsordner>; claude --agent motion-regie --model opusplan`
   - `--model opusplan` heißt: Opus, wenn geplant wird (Plan-Modus: Shift+Tab drücken, bis „plan mode on“ unten steht), sonst Sonnet. Wer immer sein Standardmodell will, lässt es weg.
   - Updates holst du später mit einem Satz an die Regie: „Aktualisiere Motion-Studio“. Das holt die neueste Fassung, installiert sie und startet das Studio neu. Die Version steht im Studio im Menü „⋯“.
4. Sag mir, wie es dann weitergeht:
   - Die Regie fragt zwei Dinge: Short-Form oder lange YouTube-Videos? Welchen Stil willst du, von welchem Account? Ohne eigenen Favoriten zeigt sie Beispiele.
   - Dann bringt sie sich den Stil automatisch bei und baut ein Video davon 1:1 nach, ohne Zwischenfragen. Im Studio siehst du jeden Schritt, die Agenten bei der Arbeit und wann es ungefähr fertig ist.
   - Danach zeigt sie dir den Nachbau und fragt, was für Videos du in dem Stil machen willst und was dein eigener Twist ist. Aus dem Nachbau schreibt sie eine genaue Bauanleitung für deinen Stil (Stil-Skill), die jede spätere Sitzung lädt. Dann geht die Produktion los: eigene Folgen mit deinen Themen, vom Vorbild nur Form, Länge und Tempo. Danach sage ich einfach, was ich will, zum Beispiel:
   - "Ich hab noch kein Format, hilf mir eins zu finden"
   - "Lern den Kanal @<vorbild>"
   - "Bau mir dieses Video 1:1 nach: <Link>"
   - "Bau die nächste Folge"
   - "Was ist offen?"
   - "Zeig mir das Dashboard"
