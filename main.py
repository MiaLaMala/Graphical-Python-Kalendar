#!/usr/bin/env python3.12
"""
ICS Kalender mit GUI - Python OOP
Autor: BBW Azubi Projekt
GUI Framework: Tkinter
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, timedelta
from typing import List, Optional
import hashlib


# ============================================================================
# KALENDER KLASSEN (wie vorher, mit kleinen Anpassungen)
# ============================================================================

class Event:
    """Basis-Klasse für Kalendertermine"""
    
    def __init__(self, summary: str, start: datetime, end: datetime, description: str = ""):
        self.summary = summary
        self.start = start
        self.end = end
        self.description = description
        self.uid = self._generate_uid()
    
    def _generate_uid(self) -> str:
        """Generiert eine eindeutige ID für das Event"""
        unique_string = f"{self.summary}{self.start}{self.end}"
        return hashlib.md5(unique_string.encode()).hexdigest()
    
    @property
    def duration(self) -> timedelta:
        """Berechnet die Dauer des Events"""
        return self.end - self.start
    
    def __str__(self) -> str:
        return f"{self.summary} ({self.start.strftime('%d.%m.%Y %H:%M')} - {self.end.strftime('%d.%m.%Y %H:%M')})"
    
    def to_short_string(self) -> str:
        """Kurze Darstellung für die Liste"""
        return f"{self.start.strftime('%d.%m.%Y')} | {self.summary}"


class HolidayEvent(Event):
    """Spezielle Klasse für Ferienzeiten"""
    
    def __init__(self, summary: str, start: datetime, end: datetime, 
                 holiday_type: str = "Ferien", description: str = ""):
        super().__init__(summary, start, end, description)
        self.holiday_type = holiday_type
    
    def to_short_string(self) -> str:
        """Kurze Darstellung mit Ferien-Icon"""
        return f"🏖️ {self.start.strftime('%d.%m.%Y')} | {self.summary}"


class Calendar:
    """Hauptklasse für die Kalenderverwaltung"""
    
    def __init__(self, name: str = "Mein Kalender"):
        self.name = name
        self.events: List[Event] = []
    
    def add_event(self, event: Event) -> None:
        """Fügt ein Event zum Kalender hinzu"""
        self.events.append(event)
        self.sort_events()
    
    def remove_event(self, event: Event) -> bool:
        """Entfernt ein Event aus dem Kalender"""
        if event in self.events:
            self.events.remove(event)
            return True
        return False
    
    def find_events_by_keyword(self, keyword: str) -> List[Event]:
        """Sucht Events nach Stichwort"""
        return [event for event in self.events 
                if keyword.lower() in event.summary.lower()]
    
    def sort_events(self) -> None:
        """Sortiert Events chronologisch"""
        self.events.sort(key=lambda e: e.start)

    def update_event(self, old_event: Event, updated_event: Event) -> bool:
        """Aktualisiert ein bestehendes Event"""
        for i, event in enumerate(self.events):
            if event.uid == old_event.uid:
                self.events[i] = updated_event
                self.sort_events()
                return True
        return False

    def __len__(self) -> int:
        return len(self.events)


class ICSParser:
    """Klasse zum Lesen und Schreiben von ICS-Dateien"""
    
    @staticmethod
    def read_ics(filename: str) -> Calendar:
        """Liest eine ICS-Datei ein"""
        calendar = Calendar()
        
        try:
            try:
                with open(filename, 'r', encoding='utf-8') as file:
                    content = file.read()
            except UnicodeDecodeError:
                with open(filename, 'r', encoding='latin-1') as file:
                    content = file.read()
            events_raw = content.split('BEGIN:VEVENT')

            for event_data in events_raw[1:]:
                event = ICSParser._parse_event(event_data)
                if event:
                    calendar.add_event(event)
            
            return calendar
            
        except FileNotFoundError:
            messagebox.showerror("Fehler", f"Datei '{filename}' nicht gefunden")
            return calendar
        except Exception as e:
            messagebox.showerror("Fehler", f"Fehler beim Lesen: {str(e)}")
            return calendar
    
    @staticmethod
    def _parse_event(event_data: str) -> Optional[Event]:
        """Parst ein einzelnes Event"""
        lines = event_data.strip().split('\n')
        
        summary = ""
        start = None
        end = None
        description = ""
        
        for line in lines:
            line = line.strip()
            
            if line.startswith('SUMMARY:'):
                summary = line.split(':', 1)[1]
            elif line.startswith('DTSTART'):
                date_str = line.split(':', 1)[1]
                start = ICSParser._parse_date(date_str)
            elif line.startswith('DTEND'):
                date_str = line.split(':', 1)[1]
                end = ICSParser._parse_date(date_str)
            elif line.startswith('DESCRIPTION:'):
                description = line.split(':', 1)[1].replace('\\n', '\n')
        
        if summary and start and end:
            return Event(summary, start, end, description)
        return None
    
    @staticmethod
    def _parse_date(date_str: str) -> datetime:
        """Konvertiert ICS-Datumsformat zu datetime"""
        date_str = date_str.strip()
        
        if 'T' in date_str:
            return datetime.strptime(date_str, '%Y%m%dT%H%M%S')
        else:
            return datetime.strptime(date_str, '%Y%m%d')
    
    @staticmethod
    def write_ics(calendar: Calendar, filename: str) -> None:
        """Schreibt ein Calendar-Objekt als ICS-Datei"""
        
        ics_content = "BEGIN:VCALENDAR\n"
        ics_content += "VERSION:2.0\n"
        ics_content += "PRODID:-//BBW Azubi Projekt//Python Kalender GUI//DE\n"
        ics_content += f"X-WR-CALNAME:{calendar.name}\n"
        
        for event in calendar.events:
            ics_content += "BEGIN:VEVENT\n"
            ics_content += f"UID:{event.uid}\n"
            ics_content += f"SUMMARY:{event.summary}\n"
            ics_content += f"DTSTART:{event.start.strftime('%Y%m%dT%H%M%S')}\n"
            ics_content += f"DTEND:{event.end.strftime('%Y%m%dT%H%M%S')}\n"
            
            if event.description:
                ics_content += f"DESCRIPTION:{event.description}\n"
            
            ics_content += "END:VEVENT\n"
        
        ics_content += "END:VCALENDAR\n"
        
        with open(filename, 'w', encoding='utf-8') as file:
            file.write(ics_content)


# ============================================================================
# GUI KLASSEN
# ============================================================================

class CalendarGUI:
    """Hauptfenster der Kalender-Anwendung"""
    
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("📅 Python Kalender - Python OOP Projekt by Mia Grünwald")
        self.root.geometry("1100x720")
        
        # Kalender initialisieren
        self.calendar = Calendar("BBW Azubi Kalender")
        self.current_file = None

        # Dark Mode erkennen
        self.dark_mode = self._detect_dark_mode()

        # Farbschema je nach Dark/Light Mode
        if self.dark_mode:
            self.colors = {
                'bg': '#1e1e2e',
                'card': '#313244',
                'primary': '#89b4fa',
                'secondary': '#f9e2af',
                'success': '#a6e3a1',
                'danger': '#f38ba8',
                'text': '#cdd6f4',
                'text_muted': '#6c7086',
                'past': '#585b70',
                'soon': '#fab387',
                'holiday': '#a6e3a1',
                'status_bg': '#181825',
                'status_fg': '#6c7086',
            }
        else:
            self.colors = {
                'bg': '#f5f6fa',
                'card': '#ffffff',
                'primary': '#2196F3',
                'secondary': '#FFC107',
                'success': '#4CAF50',
                'danger': '#F44336',
                'text': '#212121',
                'text_muted': '#636e72',
                'past': '#aaaaaa',
                'soon': '#e67e22',
                'holiday': '#27ae60',
                'status_bg': '#dfe6e9',
                'status_fg': '#636e72',
            }

        # ttk-Theme konfigurieren
        style = ttk.Style()
        style.theme_use('clam')

        if self.dark_mode:
            btn_bg = '#45475a'
            btn_fg = '#cdd6f4'
            btn_active = '#585b70'
        else:
            btn_bg = '#e0e0e0'
            btn_fg = '#212121'
            btn_active = '#bdbdbd'

        style.configure('TButton',
            padding=8, relief='flat', font=('Arial', 10),
            background=btn_bg, foreground=btn_fg,
            borderwidth=0
        )
        style.map('TButton',
            background=[('active', btn_active), ('pressed', btn_active)],
            foreground=[('active', btn_fg)]
        )
        style.configure('Accent.TButton',
            foreground='white', background=self.colors['primary'],
            font=('Arial', 10, 'bold'), padding=8, borderwidth=0
        )
        style.map('Accent.TButton',
            background=[('active', self.colors['primary']), ('pressed', self.colors['primary'])]
        )
        style.configure('TEntry',
            fieldbackground=self.colors['card'],
            foreground=self.colors['text'],
            insertcolor=self.colors['text']
        )
        self.root.configure(bg=self.colors['bg'])

        self._setup_ui()
        self._load_demo_data()
    
    def _setup_ui(self):
        """Erstellt die Benutzeroberfläche"""
        
        # Menüleiste
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        
        # Datei-Menü
        file_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Datei", menu=file_menu)
        file_menu.add_command(label="Öffnen (.ics)", command=self.open_file)
        file_menu.add_command(label="Speichern als...", command=self.save_file)
        file_menu.add_separator()
        file_menu.add_command(label="Beenden", command=self.root.quit)
        
        # Bearbeiten-Menü
        edit_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Bearbeiten", menu=edit_menu)
        edit_menu.add_command(label="➕ Neuer Termin", command=self.add_event_dialog)
        edit_menu.add_command(label="🏖️ Ferien hinzufügen", command=self.add_holiday_dialog)
        edit_menu.add_separator()
        edit_menu.add_command(label="🗑️ Termin löschen", command=self.delete_event)
        edit_menu.add_command(label="🧹 Vergangene löschen", command=self.delete_past_events)
        edit_menu.add_command(label="⚠️ ALLE löschen", command=self.delete_all_events)
        
        # Hilfe-Menü
        help_menu = tk.Menu(menubar, tearoff=0)
        menubar.add_cascade(label="Hilfe", menu=help_menu)
        help_menu.add_command(label="Über", command=self.show_about)
        
        bg = self.colors['bg']
        text = self.colors['text']

        # Hauptcontainer
        main_container = tk.Frame(self.root, bg=bg, padx=10, pady=10)
        main_container.pack(fill=tk.BOTH, expand=True)

        # Titel
        title_frame = tk.Frame(main_container, bg=bg)
        title_frame.pack(fill=tk.X, pady=(0, 10))

        title_label = tk.Label(
            title_frame,
            text="📅 BBW Kalender Manager",
            font=('Arial', 18, 'bold'),
            bg=bg, fg=text
        )
        title_label.pack(side=tk.LEFT)

        # Zähler
        self.counter_label = tk.Label(
            title_frame,
            text="0 Termine",
            font=('Arial', 10),
            bg=bg, fg=self.colors['text_muted']
        )
        self.counter_label.pack(side=tk.RIGHT)

        # Zwei Spalten: Links Events, Rechts Details/Aktionen
        content_frame = tk.Frame(main_container, bg=bg)
        content_frame.pack(fill=tk.BOTH, expand=True)

        # Linke Spalte - Event Liste
        left_frame = tk.Frame(content_frame, bg=bg)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))

        # Suchleiste
        search_frame = tk.Frame(left_frame, bg=bg)
        search_frame.pack(fill=tk.X, pady=(0, 5))

        tk.Label(search_frame, text="🔍 Suchen:", bg=bg, fg=text).pack(side=tk.LEFT, padx=(0, 5))
        
        self.search_var = tk.StringVar()
        self.search_var.trace_add('write', self.on_search)
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var)
        search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Event Listbox
        tk.Label(left_frame, text="Termine:", font=('Arial', 10, 'bold'), bg=bg, fg=text).pack(anchor=tk.W)

        # Scrollbar für Listbox
        list_frame = tk.Frame(left_frame, bg=bg)
        list_frame.pack(fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.event_listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar.set,
            font=('Courier', 10),
            selectmode=tk.SINGLE,
            bg=self.colors['card'],
            fg=self.colors['text'],
            selectbackground=self.colors['primary'],
            selectforeground='white'
        )
        self.event_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.event_listbox.yview)

        self.event_listbox.bind('<<ListboxSelect>>', self.on_event_select)
        self.event_listbox.bind('<Double-Button-1>', lambda e: self.edit_event_dialog())

        # Tastenkombinationen
        self.event_listbox.bind('<Delete>', lambda e: self.delete_event())
        self.event_listbox.bind('<BackSpace>', lambda e: self.delete_event())
        self.root.bind('<Control-d>', lambda e: self.delete_event())
        self.root.bind('<Control-e>', lambda e: self.edit_event_dialog())

        # Rechte Spalte - Details und Buttons
        right_frame = tk.Frame(content_frame, bg=bg, width=350)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, padx=(5, 0))
        right_frame.pack_propagate(False)

        # Details Bereich
        tk.Label(right_frame, text="Event Details:", font=('Arial', 10, 'bold'), bg=bg, fg=text).pack(anchor=tk.W, pady=(0, 5))

        details_frame = tk.Frame(right_frame, bg=self.colors['card'], relief='groove', bd=1)
        details_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        self.details_text = tk.Text(
            details_frame,
            wrap=tk.WORD,
            font=('Arial', 10),
            state=tk.DISABLED,
            bg=self.colors['card'],
            fg=text,
            relief='flat',
            padx=8, pady=8
        )
        self.details_text.pack(fill=tk.BOTH, expand=True)

        # Buttons
        button_frame = tk.Frame(right_frame, bg=bg)
        button_frame.pack(fill=tk.X)
        
        # Neuer Termin
        add_btn = ttk.Button(
            button_frame,
            text="➕ Neuer Termin",
            command=self.add_event_dialog
        )
        add_btn.pack(fill=tk.X, pady=2)
        
        # Ferien hinzufügen
        add_holiday_btn = ttk.Button(
            button_frame,
            text="🏖️ Ferien hinzufügen",
            command=self.add_holiday_dialog
        )
        add_holiday_btn.pack(fill=tk.X, pady=2)

        # Bearbeiten
        edit_btn = ttk.Button(
            button_frame,
            text="✏️ Termin bearbeiten",
            command=self.edit_event_dialog,
            style='Accent.TButton'
        )
        edit_btn.pack(fill=tk.X, pady=2)

        # Löschen
        delete_btn = ttk.Button(
            button_frame,
            text="🗑️ Termin löschen",
            command=self.delete_event
        )
        delete_btn.pack(fill=tk.X, pady=2)
        
        # Vergangene löschen
        delete_past_btn = ttk.Button(
            button_frame,
            text="🧹 Vergangene löschen",
            command=self.delete_past_events
        )
        delete_past_btn.pack(fill=tk.X, pady=2)
        
        # Alle löschen
        delete_all_btn = ttk.Button(
            button_frame,
            text="⚠️ ALLE löschen",
            command=self.delete_all_events
        )
        delete_all_btn.pack(fill=tk.X, pady=2)
        
        # Separator
        ttk.Separator(button_frame, orient='horizontal').pack(fill=tk.X, pady=10)
        
        # Exportieren
        export_btn = ttk.Button(
            button_frame,
            text="💾 Als ICS exportieren",
            command=self.save_file
        )
        export_btn.pack(fill=tk.X, pady=2)
        
        # Importieren
        import_btn = ttk.Button(
            button_frame,
            text="📂 ICS importieren",
            command=self.open_file
        )
        import_btn.pack(fill=tk.X, pady=2)

        # Statusleiste
        status_bar = tk.Frame(self.root, bg=self.colors['status_bg'], height=24)
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        self.status_label = tk.Label(
            status_bar,
            text=f"📅 Heute: {datetime.now().strftime('%d.%m.%Y')}   |   Bereit",
            bg=self.colors['status_bg'], fg=self.colors['status_fg'],
            font=('Arial', 9), anchor='w', padx=8
        )
        self.status_label.pack(fill=tk.X)

    def _detect_dark_mode(self) -> bool:
        """Erkennt ob macOS Dark Mode aktiv ist"""
        import platform, subprocess
        if platform.system() == 'Darwin':
            try:
                result = subprocess.run(
                    ['defaults', 'read', '-g', 'AppleInterfaceStyle'],
                    capture_output=True, text=True
                )
                return result.stdout.strip().lower() == 'dark'
            except Exception:
                pass
        return False

    def _load_demo_data(self):
        """Lädt Demo-Daten"""
        # Herbstferien
        self.calendar.add_event(HolidayEvent(
            "Herbstferien Hamburg",
            datetime(2026, 10, 26),
            datetime(2026, 10, 30),
            "Herbstferien",
            "Genieß die crunchy Blätter! 🍂"
        ))

        # Frühjahrsferien
        self.calendar.add_event(HolidayEvent(
            "Frühjahrsferien Hamburg",
            datetime(2026, 3, 2),
            datetime(2026, 3, 6),
            "Frühjahrsferien",
            "Frühling 🍀"
        ))

        # Sommerferien
        self.calendar.add_event(HolidayEvent(
            "Sommerferien Hamburg",
            datetime(2026, 7, 20),
            datetime(2026, 8, 7),
            "Sommerferien",
            "Erhol dich! 🌻"
        ))

        # Winterferien
        self.calendar.add_event(HolidayEvent(
            "Winterferien Hamburg",
            datetime(2026, 12, 24),
            datetime(2026, 12, 31),
            "Winterferien",
            "Frohe Weihnachten! 🌲"
        ))
        
        self.refresh_event_list()
    
    def refresh_event_list(self, events: List[Event] = None):
        """Aktualisiert die Event-Liste mit Farbkodierung"""
        self.event_listbox.delete(0, tk.END)

        events_to_show = events if events is not None else self.calendar.events
        now = datetime.now()
        soon_threshold = now + timedelta(days=7)

        for i, event in enumerate(events_to_show):
            self.event_listbox.insert(tk.END, event.to_short_string())
            if event.end < now:
                self.event_listbox.itemconfig(i, fg=self.colors['past'])
            elif isinstance(event, HolidayEvent):
                self.event_listbox.itemconfig(i, fg=self.colors['holiday'])
            elif event.start <= soon_threshold:
                self.event_listbox.itemconfig(i, fg=self.colors['soon'])

        # Zähler und Statusleiste aktualisieren
        count = len(self.calendar.events)
        self.counter_label.config(text=f"{count} Termin{'e' if count != 1 else ''}")
        upcoming = sum(1 for e in self.calendar.events if e.start >= now)
        if hasattr(self, 'status_label'):
            self.status_label.config(
                text=f"📅 Heute: {now.strftime('%d.%m.%Y')}   |   {count} Termine gesamt, {upcoming} bevorstehend"
            )
    
    def on_search(self, *args):
        """Wird bei Sucheingabe aufgerufen"""
        keyword = self.search_var.get()
        
        if keyword:
            filtered = self.calendar.find_events_by_keyword(keyword)
            self.refresh_event_list(filtered)
        else:
            self.refresh_event_list()
    
    def on_event_select(self, event):
        """Wird aufgerufen wenn ein Event ausgewählt wird"""
        selection = self.event_listbox.curselection()
        
        if not selection:
            return
        
        index = selection[0]
        
        # Richtiges Event finden (bei Suche)
        if self.search_var.get():
            filtered = self.calendar.find_events_by_keyword(self.search_var.get())
            selected_event = filtered[index]
        else:
            selected_event = self.calendar.events[index]
        
        # Details anzeigen
        self.show_event_details(selected_event)
    
    def show_event_details(self, event: Event):
        """Zeigt Event-Details an"""
        self.details_text.config(state=tk.NORMAL)
        self.details_text.delete(1.0, tk.END)
        
        details = f"""
📌 {event.summary}

📅 Start: {event.start.strftime('%d.%m.%Y um %H:%M Uhr')}
📅 Ende:  {event.end.strftime('%d.%m.%Y um %H:%M Uhr')}

⏱️ Dauer: {event.duration.days} Tag(e), {event.duration.seconds // 3600} Stunde(n)

"""
        
        if isinstance(event, HolidayEvent):
            details += f"🏖️ Art: {event.holiday_type}\n\n"
        
        if event.description:
            details += f"📝 Beschreibung:\n{event.description}"
        
        self.details_text.insert(1.0, details)
        self.details_text.config(state=tk.DISABLED)
    
    def add_event_dialog(self):
        """Dialog zum Hinzufügen eines normalen Termins"""
        AddEventDialog(self.root, self.calendar, self)

    def add_holiday_dialog(self):
        """Dialog zum Hinzufügen von Ferien"""
        AddHolidayDialog(self.root, self.calendar, self)

    def edit_event_dialog(self):
        """Dialog zum Bearbeiten des ausgewählten Termins"""
        selection = self.event_listbox.curselection()
        if not selection:
            messagebox.showwarning("Keine Auswahl", "Bitte wähle erst einen Termin aus!")
            return
        index = selection[0]
        if self.search_var.get():
            filtered = self.calendar.find_events_by_keyword(self.search_var.get())
            event_to_edit = filtered[index]
        else:
            event_to_edit = self.calendar.events[index]
        EditEventDialog(self.root, self.calendar, self, event_to_edit)
    
    def delete_event(self):
        """Löscht das ausgewählte Event"""
        selection = self.event_listbox.curselection()
        
        if not selection:
            messagebox.showwarning("Keine Auswahl", "Bitte wähle erst einen Termin aus!")
            return
        
        index = selection[0]
        
        # Richtiges Event finden
        if self.search_var.get():
            filtered = self.calendar.find_events_by_keyword(self.search_var.get())
            event_to_delete = filtered[index]
        else:
            event_to_delete = self.calendar.events[index]
        
        # Detaillierte Bestätigung mit Event-Infos
        confirm_message = (
            f"Möchtest du diesen Termin wirklich löschen?\n\n"
            f"📌 {event_to_delete.summary}\n"
            f"📅 {event_to_delete.start.strftime('%d.%m.%Y %H:%M')}\n\n"
            f"Diese Aktion kann nicht rückgängig gemacht werden!"
        )
        
        if messagebox.askyesno("Termin löschen", confirm_message):
            self.calendar.remove_event(event_to_delete)
            self.refresh_event_list()
            
            # Details-Ansicht leeren
            self.details_text.config(state=tk.NORMAL)
            self.details_text.delete(1.0, tk.END)
            self.details_text.insert(1.0, "\n\n     ✅ Termin wurde gelöscht!\n\n     Wähle einen Termin aus der Liste.")
            self.details_text.config(state=tk.DISABLED)
    
    def delete_all_events(self):
        """Löscht ALLE Termine (mit Warnung)"""
        if len(self.calendar.events) == 0:
            messagebox.showinfo("Keine Termine", "Der Kalender ist bereits leer!")
            return
        
        # Starke Warnung
        confirm_message = (
            f"⚠️ ACHTUNG! ⚠️\n\n"
            f"Du bist dabei ALLE {len(self.calendar.events)} Termine zu löschen!\n\n"
            f"Diese Aktion kann NICHT rückgängig gemacht werden!\n\n"
            f"Bist du dir absolut sicher?"
        )
        
        if messagebox.askyesno("ALLE Termine löschen", confirm_message, icon='warning'):
            # Zweite Bestätigung
            if messagebox.askyesno("Letzte Warnung", "Wirklich ALLE Termine unwiderruflich löschen?"):
                self.calendar.events.clear()
                self.refresh_event_list()
                
                # Details leeren
                self.details_text.config(state=tk.NORMAL)
                self.details_text.delete(1.0, tk.END)
                self.details_text.insert(1.0, "\n\n     🗑️ Alle Termine wurden gelöscht!")
                self.details_text.config(state=tk.DISABLED)
                
                messagebox.showinfo("Gelöscht", "Alle Termine wurden gelöscht!")
    
    def delete_selected_multiple(self):
        """Löscht alle ausgewählten Events"""
        selection = self.event_listbox.curselection()
        if not selection:
            messagebox.showwarning("Keine Auswahl", "Bitte wähle erst Termine aus!")
            return
        events_to_delete = [self.calendar.events[i] for i in selection]
        if messagebox.askyesno("Löschen", f"{len(events_to_delete)} Termin(e) löschen?"):
            for event in events_to_delete:
                self.calendar.remove_event(event)
            self.refresh_event_list()
    
    def delete_past_events(self):
        """Löscht alle vergangenen Termine"""
        now = datetime.now()
        past_events = [event for event in self.calendar.events if event.end < now]
        
        if not past_events:
            messagebox.showinfo("Keine vergangenen Termine", "Es gibt keine vergangenen Termine zum Löschen!")
            return
        
        confirm_message = (
            f"Möchtest du alle {len(past_events)} vergangenen Termine löschen?\n\n"
            f"Termine vor dem {now.strftime('%d.%m.%Y %H:%M')} werden entfernt."
        )
        
        if messagebox.askyesno("Vergangene Termine löschen", confirm_message):
            for event in past_events:
                self.calendar.remove_event(event)
            
            self.refresh_event_list()
            self.details_text.config(state=tk.NORMAL)
            self.details_text.delete(1.0, tk.END)
            self.details_text.insert(1.0, f"\n\n     ✅ {len(past_events)} vergangene Termine gelöscht!")
            self.details_text.config(state=tk.DISABLED)
            
            messagebox.showinfo("Gelöscht", f"{len(past_events)} vergangene Termine wurden gelöscht!")
    
    def open_file(self):
        """Öffnet eine ICS-Datei"""
        filename = filedialog.askopenfilename(
            title="ICS-Datei öffnen",
            filetypes=[("ICS Dateien", "*.ics"), ("Alle Dateien", "*.*")]
        )
        
        if filename:
            imported_calendar = ICSParser.read_ics(filename)
            
            # Events zum aktuellen Kalender hinzufügen
            for event in imported_calendar.events:
                self.calendar.add_event(event)
            
            self.refresh_event_list()
            messagebox.showinfo("Importiert", f"{len(imported_calendar.events)} Termine importiert!")
    
    def save_file(self):
        """Speichert als ICS-Datei"""
        filename = filedialog.asksaveasfilename(
            title="Kalender speichern",
            defaultextension=".ics",
            filetypes=[("ICS Dateien", "*.ics"), ("Alle Dateien", "*.*")]
        )
        
        if filename:
            ICSParser.write_ics(self.calendar, filename)
            messagebox.showinfo("Gespeichert", f"Kalender wurde gespeichert als:\n{filename}")
    
    def show_about(self):
        """Zeigt Info-Dialog"""
        messagebox.showinfo(
            "Über Python Kalender",
            "📅 Python Kalendar\n\n"
            "Version 1.1.1\n"
            "Python OOP Projekt\n\n"
            "Funktionen:\n"
            "• ICS Import/Export\n"
            "• Termine verwalten\n"
            "• Ferienzeiten\n"
            "• Suche\n\n"
            "Entwickelt von Mia Grünwald 🎓"
        )


class AddEventDialog:
    """Dialog zum Hinzufügen eines Termins"""
    
    def __init__(self, parent, calendar: Calendar, main_gui: CalendarGUI):
        self.calendar = calendar
        self.main_gui = main_gui
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Neuer Termin")
        self.dialog.geometry("400x350")
        self.dialog.resizable(False, False)
        
        # Fenster zentrieren
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self._create_widgets()
    
    def _create_widgets(self):
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Titel
        ttk.Label(main_frame, text="Titel:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.title_entry = ttk.Entry(main_frame, width=30)
        self.title_entry.grid(row=0, column=1, pady=5, sticky=tk.EW)
        
        # Startdatum
        ttk.Label(main_frame, text="Start Datum:", font=('Arial', 10, 'bold')).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.start_date_entry = ttk.Entry(main_frame, width=30)
        self.start_date_entry.grid(row=1, column=1, pady=5)
        self.start_date_entry.insert(0, datetime.now().strftime('%d.%m.%Y'))
        
        # Startzeit
        ttk.Label(main_frame, text="Start Zeit:", font=('Arial', 10, 'bold')).grid(row=2, column=0, sticky=tk.W, pady=5)
        self.start_time_entry = ttk.Entry(main_frame, width=30)
        self.start_time_entry.grid(row=2, column=1, pady=5)
        self.start_time_entry.insert(0, "09:00")
        
        # Enddatum
        ttk.Label(main_frame, text="End Datum:", font=('Arial', 10, 'bold')).grid(row=3, column=0, sticky=tk.W, pady=5)
        self.end_date_entry = ttk.Entry(main_frame, width=30)
        self.end_date_entry.grid(row=3, column=1, pady=5)
        self.end_date_entry.insert(0, datetime.now().strftime('%d.%m.%Y'))
        
        # Endzeit
        ttk.Label(main_frame, text="End Zeit:", font=('Arial', 10, 'bold')).grid(row=4, column=0, sticky=tk.W, pady=5)
        self.end_time_entry = ttk.Entry(main_frame, width=30)
        self.end_time_entry.grid(row=4, column=1, pady=5)
        self.end_time_entry.insert(0, "10:00")
        
        # Beschreibung
        ttk.Label(main_frame, text="Beschreibung:", font=('Arial', 10, 'bold')).grid(row=5, column=0, sticky=tk.NW, pady=5)
        self.desc_text = tk.Text(main_frame, width=30, height=4)
        self.desc_text.grid(row=5, column=1, pady=5)
        
        # Info
        info_label = ttk.Label(main_frame, text="Format: DD.MM.YYYY und HH:MM", font=('Arial', 8), foreground='gray')
        info_label.grid(row=6, column=0, columnspan=2, pady=5)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=7, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Hinzufügen", command=self.add_event).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Abbrechen", command=self.dialog.destroy).pack(side=tk.LEFT, padx=5)
        
        main_frame.columnconfigure(1, weight=1)
    
    def add_event(self):
        try:
            # Daten auslesen
            title = self.title_entry.get()
            start_date_str = self.start_date_entry.get()
            start_time_str = self.start_time_entry.get()
            end_date_str = self.end_date_entry.get()
            end_time_str = self.end_time_entry.get()
            description = self.desc_text.get(1.0, tk.END).strip()
            
            # Validierung
            if not title:
                messagebox.showerror("Fehler", "Bitte gib einen Titel ein!")
                return
            
            # Datum parsen
            start = datetime.strptime(f"{start_date_str} {start_time_str}", '%d.%m.%Y %H:%M')
            end = datetime.strptime(f"{end_date_str} {end_time_str}", '%d.%m.%Y %H:%M')
            
            if end <= start:
                messagebox.showerror("Fehler", "Das Enddatum muss nach dem Startdatum liegen!")
                return
            
            # Event erstellen
            event = Event(title, start, end, description)
            self.calendar.add_event(event)
            
            # GUI aktualisieren
            self.main_gui.refresh_event_list()
            
            messagebox.showinfo("Erfolg", f"Termin '{title}' wurde hinzugefügt!")
            self.dialog.destroy()
            
        except ValueError as e:
            messagebox.showerror("Fehler", "Ungültiges Datumsformat!\nBitte verwende: DD.MM.YYYY und HH:MM")


class AddHolidayDialog:
    """Dialog zum Hinzufügen von Ferien"""
    
    def __init__(self, parent, calendar: Calendar, main_gui: CalendarGUI):
        self.calendar = calendar
        self.main_gui = main_gui
        
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Ferien hinzufügen")
        self.dialog.geometry("400x300")
        self.dialog.resizable(False, False)
        
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        self._create_widgets()
    
    def _create_widgets(self):
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Art der Ferien
        ttk.Label(main_frame, text="Ferienart:", font=('Arial', 10, 'bold')).grid(row=0, column=0, sticky=tk.W, pady=5)
        self.type_var = tk.StringVar(value="Sommerferien")
        type_combo = ttk.Combobox(main_frame, textvariable=self.type_var, width=28)
        type_combo['values'] = ("Sommerferien", "Herbstferien", "Weihnachtsferien", "Winterferien", "Osterferien", "Pfingstferien")
        type_combo.grid(row=0, column=1, pady=5)
        
        # Titel
        ttk.Label(main_frame, text="Titel:", font=('Arial', 10, 'bold')).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.title_entry = ttk.Entry(main_frame, width=30)
        self.title_entry.grid(row=1, column=1, pady=5)
        
        # Startdatum
        ttk.Label(main_frame, text="Start:", font=('Arial', 10, 'bold')).grid(row=2, column=0, sticky=tk.W, pady=5)
        self.start_entry = ttk.Entry(main_frame, width=30)
        self.start_entry.grid(row=2, column=1, pady=5)
        self.start_entry.insert(0, datetime.now().strftime('%d.%m.%Y'))
        
        # Enddatum
        ttk.Label(main_frame, text="Ende:", font=('Arial', 10, 'bold')).grid(row=3, column=0, sticky=tk.W, pady=5)
        self.end_entry = ttk.Entry(main_frame, width=30)
        self.end_entry.grid(row=3, column=1, pady=5)
        self.end_entry.insert(0, datetime.now().strftime('%d.%m.%Y'))
        
        # Beschreibung
        ttk.Label(main_frame, text="Beschreibung:", font=('Arial', 10, 'bold')).grid(row=4, column=0, sticky=tk.NW, pady=5)
        self.desc_text = tk.Text(main_frame, width=30, height=3)
        self.desc_text.grid(row=4, column=1, pady=5)
        
        # Info
        info_label = ttk.Label(main_frame, text="Format: DD.MM.YYYY", font=('Arial', 8), foreground='gray')
        info_label.grid(row=5, column=0, columnspan=2, pady=5)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=6, column=0, columnspan=2, pady=20)
        
        ttk.Button(button_frame, text="Hinzufügen", command=self.add_holiday).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Abbrechen", command=self.dialog.destroy).pack(side=tk.LEFT, padx=5)
    
    def add_holiday(self):
        try:
            holiday_type = self.type_var.get()
            title = self.title_entry.get() or holiday_type
            start_str = self.start_entry.get()
            end_str = self.end_entry.get()
            description = self.desc_text.get(1.0, tk.END).strip()
            
            # Datum parsen (ganztägig)
            start = datetime.strptime(start_str, '%d.%m.%Y')
            end = datetime.strptime(end_str, '%d.%m.%Y')
            end = end.replace(hour=23, minute=59)
            
            if end <= start:
                messagebox.showerror("Fehler", "Das Enddatum muss nach dem Startdatum liegen!")
                return
            
            # Ferien erstellen
            holiday = HolidayEvent(title, start, end, holiday_type, description)
            self.calendar.add_event(holiday)
            
            self.main_gui.refresh_event_list()
            
            messagebox.showinfo("Erfolg", f"{holiday_type} '{title}' wurde hinzugefügt!")
            self.dialog.destroy()
            
        except ValueError:
            messagebox.showerror("Fehler", "Ungültiges Datumsformat!\nBitte verwende: DD.MM.YYYY")


class EditEventDialog:
    """Dialog zum Bearbeiten eines bestehenden Termins"""

    def __init__(self, parent, calendar: Calendar, main_gui, event: Event):
        self.calendar = calendar
        self.main_gui = main_gui
        self.original_event = event

        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Termin bearbeiten")
        self.dialog.geometry("400x380")
        self.dialog.resizable(False, False)

        self.dialog.transient(parent)
        self.dialog.grab_set()

        self._create_widgets()

    def _create_widgets(self):
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        ttk.Label(main_frame, text="✏️ Termin bearbeiten", font=('Arial', 12, 'bold')).grid(
            row=0, column=0, columnspan=2, pady=(0, 15))

        ttk.Label(main_frame, text="Titel:", font=('Arial', 10, 'bold')).grid(row=1, column=0, sticky=tk.W, pady=5)
        self.title_entry = ttk.Entry(main_frame, width=30)
        self.title_entry.grid(row=1, column=1, pady=5, sticky=tk.EW)
        self.title_entry.insert(0, self.original_event.summary)

        ttk.Label(main_frame, text="Start Datum:", font=('Arial', 10, 'bold')).grid(row=2, column=0, sticky=tk.W, pady=5)
        self.start_date_entry = ttk.Entry(main_frame, width=30)
        self.start_date_entry.grid(row=2, column=1, pady=5)
        self.start_date_entry.insert(0, self.original_event.start.strftime('%d.%m.%Y'))

        ttk.Label(main_frame, text="Start Zeit:", font=('Arial', 10, 'bold')).grid(row=3, column=0, sticky=tk.W, pady=5)
        self.start_time_entry = ttk.Entry(main_frame, width=30)
        self.start_time_entry.grid(row=3, column=1, pady=5)
        self.start_time_entry.insert(0, self.original_event.start.strftime('%H:%M'))

        ttk.Label(main_frame, text="End Datum:", font=('Arial', 10, 'bold')).grid(row=4, column=0, sticky=tk.W, pady=5)
        self.end_date_entry = ttk.Entry(main_frame, width=30)
        self.end_date_entry.grid(row=4, column=1, pady=5)
        self.end_date_entry.insert(0, self.original_event.end.strftime('%d.%m.%Y'))

        ttk.Label(main_frame, text="End Zeit:", font=('Arial', 10, 'bold')).grid(row=5, column=0, sticky=tk.W, pady=5)
        self.end_time_entry = ttk.Entry(main_frame, width=30)
        self.end_time_entry.grid(row=5, column=1, pady=5)
        self.end_time_entry.insert(0, self.original_event.end.strftime('%H:%M'))

        ttk.Label(main_frame, text="Beschreibung:", font=('Arial', 10, 'bold')).grid(row=6, column=0, sticky=tk.NW, pady=5)
        self.desc_text = tk.Text(main_frame, width=30, height=3)
        self.desc_text.grid(row=6, column=1, pady=5)
        self.desc_text.insert(1.0, self.original_event.description or "")

        info_label = ttk.Label(main_frame, text="Format: DD.MM.YYYY und HH:MM", font=('Arial', 8), foreground='gray')
        info_label.grid(row=7, column=0, columnspan=2, pady=3)

        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=8, column=0, columnspan=2, pady=15)

        ttk.Button(button_frame, text="💾 Speichern", command=self.save_event).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Abbrechen", command=self.dialog.destroy).pack(side=tk.LEFT, padx=5)

        main_frame.columnconfigure(1, weight=1)

    def save_event(self):
        try:
            title = self.title_entry.get()
            start_date_str = self.start_date_entry.get()
            start_time_str = self.start_time_entry.get()
            end_date_str = self.end_date_entry.get()
            end_time_str = self.end_time_entry.get()
            description = self.desc_text.get(1.0, tk.END).strip()

            if not title:
                messagebox.showerror("Fehler", "Bitte gib einen Titel ein!")
                return

            start = datetime.strptime(f"{start_date_str} {start_time_str}", '%d.%m.%Y %H:%M')
            end = datetime.strptime(f"{end_date_str} {end_time_str}", '%d.%m.%Y %H:%M')

            if end <= start:
                messagebox.showerror("Fehler", "Das Enddatum muss nach dem Startdatum liegen!")
                return

            if isinstance(self.original_event, HolidayEvent):
                updated = HolidayEvent(title, start, end, self.original_event.holiday_type, description)
            else:
                updated = Event(title, start, end, description)
            updated.uid = self.original_event.uid

            self.calendar.update_event(self.original_event, updated)
            self.main_gui.refresh_event_list()

            messagebox.showinfo("Gespeichert", f"Termin '{title}' wurde aktualisiert!")
            self.dialog.destroy()

        except ValueError:
            messagebox.showerror("Fehler", "Ungültiges Datumsformat!\nBitte verwende: DD.MM.YYYY und HH:MM")


# ============================================================================
# PROGRAMM STARTEN
# ============================================================================

def main():
    """Startet die GUI-Anwendung"""
    root = tk.Tk()
    CalendarGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()