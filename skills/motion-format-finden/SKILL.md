---
name: motion-format-finden
description: Start der Produktion nach dem Setup. Zwei Fragen (Short-Form 9:16 oder lange YouTube-Videos 16:9, welcher Stil von welchem Account mit Beispielen), dann automatisch Stil lernen und ein Video 1:1 nachbauen (in dieser Sitzung, Fortschritt im Studio), erst danach welche Arten von Videos und welcher eigene Twist. Laden beim ersten Produktionsstart ohne Kanal, bei „wie fange ich an“, „ich habe noch kein Format“, „welches Format“, „Ideen für einen Kanal“.
---

# Format finden: zwei Fragen, dann automatisch lernen

Kommt NACH dem Setup, als erster Schritt der Produktion (Sebastian 23.10.2026). Vor dem Lernen nur Frage 1 und 2, jede einzeln, Antwort sofort in `__ARBEIT__/PROFIL.md` (Abschnitt Kanal und Inhalt).

## 1. „Willst du Short-Form-Videos machen (Reels, TikTok, YouTube Shorts) oder lange YouTube-Videos?“
Beides geht mit demselben Ablauf (lernen, Pilot, Baukasten, eigene Folgen). Nur Format und Länge unterscheiden sich.
- **Short-Form (Standard):**
  - Hochformat 9:16, 20 bis 90 Sekunden.
  - Kanal: `ms neu kanal <slug> --vorbild … --format 9:16 --laenge kurz` (das ist auch der Standard ohne Angabe).
  - Im Profil eintragen: Plattformen und Format.
- **Lange YouTube-Videos:**
  - Querformat 16:9 (1920 × 1080), 8 bis 15 Minuten.
  - Kanal: `ms neu kanal <slug> --vorbild … --format 16:9 --laenge lang`.
  - Ehrlich sagen, bevor es losgeht, in einem Absatz:
    - Ein 10-Minuten-Video hat 10- bis 20-mal so viele Szenen wie ein Reel. Gebaut wird es in Kapiteln von 60 bis 120 Sekunden, eins nach dem anderen.
    - Bauzeit: eher ein Tag als eine Stunde. Das Studio zeigt jeden Schritt.
    - Verbrauch: grob 15 bis 30 % eines Max-20x-Wochenlimits pro Video. Mit Pro oder Max 5x besser zuerst Short-Form. Die Wochenbremse des Autopiloten schützt das Limit.
    - Gepostet wird ein langes Video auf YouTube (normales Video, nicht Shorts).
  - Will er beides: Kanal lang anlegen. Einzelne Shorts als Teaser gehen trotzdem: `ms neu folge … --format 9:16 --laenge kurz`.
  - Im Profil eintragen: Plattformen, Format 16:9, Länge.
- Format eines Kanals später ändern: `ms format kanal:<slug> 16:9 --lang` (oder `9:16 --kurz`). Zeigen: `ms format kanal:<slug>`.

## 2. „Welchen Stil willst du haben? Gibt es einen Account, dessen Stil du übernehmen willst?“
- **Ja:** Handle oder Link aufschreiben (Vorbild-Kanäle) und kurz, was ihm daran gefällt.
- **Nein oder unsicher:** Zeig die Beispiele unten, passend zu Antwort 1. Zu jedem gibt es einen Satz. Dazu:
  - Sag ihm, er soll sich die Accounts kurz ansehen.
  - Zusätzlich 10 Minuten selbst durch Instagram, TikTok oder YouTube scrollen: Reels-Tab, Suche nach seinem Thema plus „explained“, „animation“, „3D“. 2 bis 3 Videos merken, die er selbst so machen möchte, und dir die Links schicken.
  - Will er Zahlen zu einem Account: Skill motion-vorlagen-finden. YouTube und TikTok sind gratis, Instagram nur per Apify mit Kostenansage und Ja.
- Ehrlich zur Machbarkeit:
  - 2D ist am leichtesten.
  - 3D geht im Browser oder in Blender.
  - Figuren mit Schauspiel sind am schwersten.

## Danach automatisch: Stil lernen und ein Video 1:1 nachbauen
Nicht fragen, ob nachgebaut werden soll (Sebastian 23.10.: das muss vor eigenen Videos passieren).
1. Instagram-Vorbild und die Kosten (rund 3 Cent pro Video über Apify) liegen über „Ohne Nachfrage frei bis“: EINE Frage, „Zum Lernen hole ich 3 bis 5 Videos von @x, etwa 0,10 $. Okay?“ Sonst nichts fragen.
2. Kurzer Hinweis an den Nutzer, ein Absatz:
   „Ich bringe mir jetzt den Stil von @x bei: Videos laden, zerlegen, eins 1:1 nachbauen und messen.
   Das dauert etwa 2 bis 3 Stunden.“ (Lang: „Bei langen Videos zerlege ich Ausschnitte und baue einen 60- bis 90-Sekunden-Ausschnitt 1:1 nach, nicht das ganze Video.“)
   Im Studio siehst du jeden Schritt, die Agenten bei der Arbeit und wann es ungefähr fertig ist.
   Wenn der Nachbau steht, zeige ich ihn dir und frage, was für Videos du damit machen willst.“
3. In DIESER Sitzung weiter mit Skill motion-kanal-lernen (Kanal mit dem Format aus Frage 1 anlegen, `--format`/`--laenge`). Keine zweite Regie-Sitzung starten, das Studio zeigt den Fortschritt ohnehin: Schrittleiste des Kanals, Fertig-Zeit, „gerade: …“ und die arbeitenden Agenten aus dem Live-Log. Das klappt nur, wenn jeder Schritt mit `ms status` bzw. `ms log` gemeldet wird.
4. Er läuft ohne Zwischenfragen durch bis zum Urteil über den Nachbau.

## Teil B, erst NACH dem Nachbau (motion-kanal-lernen Schritt 7)
- „Welche Arten von Videos willst du in diesem Stil machen? Worüber?“ Zum Beispiel Technik erklärt, KI-News und Tools, Wissenschaft, Geschichte, Geld oder das eigene Fachgebiet. Eintragen: Nische und Thema, Zielgruppe.
- „Was soll bei dir anders sein, dein eigener Twist?“ Eintragen: Eigener Twist.
- Passt das Thema nicht zur Nische des Vorbilds, ist das gut: der Stil kommt vom Vorbild, die Inhalte kommen vom Nutzer.

Ein einzelnes fremdes Video ohne Kanal-Lernen nachbauen (Skill motion-nachbau) gibt es nur, wenn der Nutzer ausdrücklich genau das will („bau mir dieses Video nach“).

## Beispiele: Short-Form (9:16), Faceless Motion Design
| Account | Format | Schwierigkeit |
|---|---|---|
| @minitopias | von Sebastian empfohlen. Videos vor dem Vorschlagen kurz ansehen und den Stil in einem Satz beschreiben | ansehen |
| @speedy_devv | Technik erklärt in 3D-Makro (Touchscreen, Chips), dunkel, leuchtende Felder, ruhige Stimme, Wort-Captions | schwer (3D) |
| @scroll.engineer | Ingenieurs-Wunder erklärt, Low-Poly-3D, filmisches Abendlicht, Labels im Bild | schwer (3D) |
| @rick.theengineer | IT-Sicherheit und Backend erklärt, isometrisches Schnittmodell, UI-Fenster, Figur als Erzähler | sehr schwer (Figur) |

## Beispiele: YouTube (Stil-Vorbilder, lang, 16:9)
Alle gehen als lange Videos im Querformat und genauso als Shorts im Hochformat (gleicher Stil, anderes Format).
| Kanal | Stil | Machbarkeit |
|---|---|---|
| Kurzgesagt (@kurzgesagt) | flaches 2D, kräftige Farben, Vögel als Figuren, Wissenschaft | gut, 2D |
| TED-Ed (@TEDEd) | wechselnde 2D-Illustrationsstile, Bildung | gut, 2D |
| 3Blue1Brown (@3blue1brown) | Mathe-Animation, dunkler Grund, Formeln bewegen sich | gut, 2D |
| PolyMatter (@PolyMatter) | Karten, Grafiken, kinetische Typo, Wirtschaft und Politik | gut, 2D |
| Branch Education (@BranchEducation) | Technik im 3D-Querschnitt (Chips, Geräte) | mittel, 3D |
| Jared Owen (@JaredOwen) | 3D „How it works“, Gebäude und Maschinen | mittel, 3D |
| Animagraffs (@Animagraffs) | detaillierte 3D-Mechanik (Motoren, Waffen, Fahrzeuge) | schwer, 3D |

Die Listen sind ein Startpunkt. Passt keiner zum Thema des Nutzers, sucht ihr gemeinsam über sein Thema.
