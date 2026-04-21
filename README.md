# 📅 Graphical Python Kalendar

[![Python](https://img.shields.io/badge/Python-3.8+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Tkinter](https://img.shields.io/badge/GUI-Tkinter-FFD43B?logo=python&logoColor=black)](https://docs.python.org/3/library/tkinter.html)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](./LICENSE)

Ein kleiner, vollständig objektorientierter Kalender-Manager in Python mit grafischer Oberfläche (Tkinter). Termine verwalten, Ferien anlegen, suchen und als `.ics` exportieren – kompatibel mit Google Calendar, Apple Calendar und Outlook.

---

## ✨ Features

- 📝 Termine anlegen, bearbeiten und löschen
- 🏖️ Ferienzeiten mit eigenem Event-Typ verwalten
- 🔍 Live-Suche über alle Einträge
- 📂 ICS-Import und -Export (RFC 5545 kompatibel)
- 🧹 Vergangene Termine mit einem Klick aufräumen
- 🌗 Automatische Light/Dark-Mode-Erkennung unter macOS
- ⌨️ Tastenkürzel (`Del`, `Backspace`, `Ctrl+D`, `Ctrl+E`)
- 🎨 Farbliche Markierung: vergangen, anstehend, Ferien

---

## 🚀 Schnellstart

Voraussetzung ist **Python 3.8+** mit Tkinter. Unter Windows und macOS ist Tkinter standardmäßig dabei; unter Linux ggf. nachinstallieren:

```bash
# Debian / Ubuntu
sudo apt-get install python3-tk

# Fedora
sudo dnf install python3-tkinter

# Arch
sudo pacman -S tk
```

Anschließend klonen und starten:

```bash
git clone https://github.com/MiaLaMala/Graphical-Python-Kalendar.git
cd Graphical-Python-Kalendar
python3 main.py
```

Externe Abhängigkeiten sind keine nötig – nur die Python-Standardbibliothek.

---

## 📚 Bedienung

| Aktion             | Weg                                                   |
| ------------------ | ----------------------------------------------------- |
| Neuer Termin       | Button **➕ Neuer Termin** oder `Bearbeiten → Neuer Termin` |
| Ferien anlegen     | Button **🏖️ Ferien hinzufügen**                        |
| Termin bearbeiten  | Doppelklick auf Eintrag oder `Ctrl+E`                 |
| Termin löschen     | Button **🗑️ Termin löschen**, `Del` oder `Ctrl+D`      |
| Vergangene löschen | Button **🧹 Vergangene löschen**                       |
| Suchen             | Eingabe im Suchfeld (filtert live)                    |
| ICS importieren    | `Datei → Öffnen (.ics)`                               |
| ICS exportieren    | `Datei → Speichern als…`                              |

Datumsformat: `DD.MM.YYYY`, Uhrzeit: `HH:MM` (z. B. `15.03.2026` / `14:30`).

---

## 🏗️ Aufbau

Das gesamte Projekt liegt in einer einzigen Datei (`main.py`) und ist in klar getrennte Schichten organisiert:

```
CalendarGUI           # Hauptfenster und Event-Handling
├── AddEventDialog    # Formular für neue Termine
├── AddHolidayDialog  # Formular für Ferien
└── EditEventDialog   # Formular zum Bearbeiten

Calendar              # Datenverwaltung (Liste von Events)
├── Event             # Basis-Klasse eines Termins
└── HolidayEvent      # Vererbt von Event, mit Ferientyp

ICSParser             # Statische Helfer-Klasse für ICS I/O
```

Eingesetzte OOP-Konzepte: Klassen & Vererbung, Properties, Magic Methods (`__str__`, `__len__`), Encapsulation via `_`-Prefix, Type Hints und Separation of Concerns (Datenmodell ↔ I/O ↔ GUI).

---

## 📖 ICS-Format

Exportierte Dateien folgen dem iCalendar-Standard:

```ics
BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//BBW Azubi Projekt//Python Kalender GUI//DE
BEGIN:VEVENT
UID:abc123def456
SUMMARY:Python OOP Prüfung
DTSTART:20260213T090000
DTEND:20260213T130000
DESCRIPTION:Wichtig: Laptop mitbringen!
END:VEVENT
END:VCALENDAR
```

Damit lässt sich der Kalender direkt in Google Calendar, Apple Calendar oder Outlook importieren.

---

## 🛠️ Troubleshooting

**`ModuleNotFoundError: No module named 'tkinter'`** – Tkinter ist nicht installiert; siehe Installationshinweise oben.

**GUI öffnet sich nicht** – Stelle sicher, dass eine grafische Oberfläche verfügbar ist. Test mit `python3 -m tkinter` öffnet ein kleines Testfenster.

**macOS: Fenster ist leer, nur Scrollbar sichtbar** – Apples System-Python (`/usr/bin/python3`) ist gegen das veraltete Tk 8.5 gelinkt, das `ttk`-Widgets auf modernem macOS fehlerhaft rendert. Nutze stattdessen ein Python mit Tk 8.6+ (z. B. via Homebrew: `brew install python-tk@3.12`) und starte die App mit `python3.12 main.py`. Prüfen lässt sich die Tk-Version mit `python3 -c "import tkinter; print(tkinter.TkVersion)"`.

**Ungültiges Datumsformat** – Führende Nullen nicht vergessen: `05.03.2026`, nicht `5.3.2026`.

---

## 📝 Lizenz

[MIT](./LICENSE) © 2026 Mia Grünwald
