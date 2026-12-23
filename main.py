import csv, secrets, string, threading, time
from pathlib import Path
from kivy.app import App
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.properties import NumericProperty, StringProperty, BooleanProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.popup import Popup
from kivy.uix.label import Label

WORDS = ["shadow","matrix","nova","ghost","storm","pixel","nexus","phantom","zero","vortex","comet","cipher","orbit","echo","blaze","raven","quantum","neon","ember","frost","solar","lunar","delta","atlas"]
SYMBOLS = "!@#$%&*_-"
DEFAULT_NAME = "zero_credentials"

KV = r"""
#:import dp kivy.metrics.dp
<ZeroRoot>:
    orientation: "vertical"
    padding: "16dp"
    spacing: "9dp"
    canvas.before:
        Color:
            rgba: 0.027, 0.043, 0.031, 1
        Rectangle:
            pos: self.pos
            size: self.size
    ScrollView:
        do_scroll_x: False
        BoxLayout:
            orientation: "vertical"
            size_hint_y: None
            height: self.minimum_height
            spacing: "9dp"
            Label:
                text: "[b]ZERO // THE ARCHITECT[/b]"
                markup: True
                color: 0.22, 1, 0.45, 1
                size_hint_y: None
                height: "28dp"
                halign: "left"
                text_size: self.size
            Label:
                text: "[b]CREDENTIAL LAB V2[/b]"
                markup: True
                color: 0.91, 0.97, 0.92, 1
                font_size: "25sp"
                size_hint_y: None
                height: "40dp"
                halign: "left"
                text_size: self.size
            Label:
                text: "SYNTHETIC LOCAL TEST DATA • OFFLINE"
                color: 0.55, 0.64, 0.57, 1
                size_hint_y: None
                height: "22dp"
            Label:
                text: "[b]SAFE TEST MODE[/b] • No network / no login attempts"
                markup: True
                color: 0.22, 1, 0.45, 1
                size_hint_y: None
                height: "32dp"
            Label:
                text: "Number of records [1 - 1,000,000]"
                color: 0.91, 0.97, 0.92, 1
                size_hint_y: None
                height: "24dp"
                halign: "left"
                text_size: self.size
            TextInput:
                id: count_input
                text: "1000"
                input_filter: "int"
                multiline: False
                size_hint_y: None
                height: "44dp"
            Label:
                text: "Password length [12 - 128]"
                color: 0.91, 0.97, 0.92, 1
                size_hint_y: None
                height: "24dp"
                halign: "left"
                text_size: self.size
            TextInput:
                id: length_input
                text: "20"
                input_filter: "int"
                multiline: False
                size_hint_y: None
                height: "44dp"
            Label:
                text: "Progress update interval [1 - 10,000]"
                color: 0.91, 0.97, 0.92, 1
                size_hint_y: None
                height: "24dp"
                halign: "left"
                text_size: self.size
            TextInput:
                id: batch_input
                text: "100"
                input_filter: "int"
                multiline: False
                size_hint_y: None
                height: "44dp"
            Spinner:
                id: format_spinner
                text: "Both (CSV + TXT)"
                values: ["CSV", "TXT", "Both (CSV + TXT)"]
                size_hint_y: None
                height: "46dp"
            TextInput:
                id: filename_input
                text: "zero_credentials"
                hint_text: "Output filename"
                multiline: False
                size_hint_y: None
                height: "44dp"
            BoxLayout:
                size_hint_y: None
                height: "48dp"
                spacing: "8dp"
                Button:
                    text: "GENERATE"
                    bold: True
                    background_normal: ""
                    background_color: 0.22, 1, 0.45, 1
                    color: 0.02, 0.05, 0.03, 1
                    disabled: root.running
                    on_release: root.start_generation()
                Button:
                    text: "STOP SAFELY"
                    bold: True
                    background_normal: ""
                    background_color: 0.48, 0.13, 0.13, 1
                    disabled: not root.running
                    on_release: root.stop_generation()
            ProgressBar:
                max: 100
                value: root.progress
                size_hint_y: None
                height: "9dp"
            Label:
                text: root.status
                color: 0.22, 1, 0.45, 1
                size_hint_y: None
                height: "45dp"
                text_size: self.width, None
                halign: "left"
                valign: "middle"
            Label:
                text: root.output_info
                color: 0.68, 0.78, 0.70, 1
                size_hint_y: None
                height: self.texture_size[1] + dp(16)
                text_size: self.width, None
                halign: "left"
                valign: "top"
            Label:
                text: "Synthetic test data only. Never enter real account credentials. No Instagram connection or login attempts."
                color: 0.55, 0.64, 0.57, 1
                size_hint_y: None
                height: "48dp"
                text_size: self.width, None
                halign: "left"
                valign: "middle"
"""

def make_username(existing):
    while True:
        name = f"{secrets.choice(WORDS)}_{secrets.choice(WORDS)}{secrets.randbelow(10_000_000):07d}"
        if name not in existing:
            existing.add(name)
            return name

def make_password(length):
    alphabet = string.ascii_letters + string.digits + SYMBOLS
    chars = [secrets.choice(string.ascii_lowercase), secrets.choice(string.ascii_uppercase),
             secrets.choice(string.digits), secrets.choice(SYMBOLS)]
    chars.extend(secrets.choice(alphabet) for _ in range(length - 4))
    secrets.SystemRandom().shuffle(chars)
    return "".join(chars)

class ZeroRoot(BoxLayout):
    progress = NumericProperty(0)
    status = StringProperty("Ready. Configure settings and press GENERATE.")
    output_info = StringProperty("Files will be saved in the app's private documents folder.")
    running = BooleanProperty(False)

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.stop_event = threading.Event()

    def popup(self, title, message):
        Popup(title=title, content=Label(text=message), size_hint=(.88, .35)).open()

    def settings(self):
        try:
            count = int(self.ids.count_input.text or "1000")
            length = int(self.ids.length_input.text or "20")
            batch = int(self.ids.batch_input.text or "100")
            if not 1 <= count <= 1_000_000: raise ValueError("Number of records must be 1..1,000,000.")
            if not 12 <= length <= 128: raise ValueError("Password length must be 12..128.")
            if not 1 <= batch <= 10_000: raise ValueError("Progress interval must be 1..10,000.")
            choice = {"CSV":"1", "TXT":"2", "Both (CSV + TXT)":"3"}.get(self.ids.format_spinner.text)
            if choice not in {"1","2","3"}: raise ValueError("Choose CSV, TXT, or Both.")
            base = Path(self.ids.filename_input.text.strip() or DEFAULT_NAME).name
            if base.lower().endswith((".csv",".txt")): base = str(Path(base).with_suffix(""))
            if not base or base in {".",".."}: raise ValueError("Invalid output filename.")
            return count, length, batch, choice, base
        except ValueError as exc:
            self.popup("Invalid input", str(exc))
            return None

    def start_generation(self):
        if self.running: return
        args = self.settings()
        if args is None: return
        self.stop_event.clear()
        self.running, self.progress = True, 0
        self.status, self.output_info = "Starting generator...", "Preparing files..."
        threading.Thread(target=self.worker, args=args, daemon=True).start()

    def stop_generation(self):
        self.stop_event.set()
        self.status = "Stop requested; finishing the current batch safely..."

    def update_ui(self, **kwargs):
        def apply(_dt):
            for key, value in kwargs.items(): setattr(self, key, value)
        Clock.schedule_once(apply, 0)

    def worker(self, count, length, batch_size, choice, base):
        generated, started, existing = 0, time.time(), set()
        folder = Path(App.get_running_app().user_data_dir) / "documents"
        csv_path, txt_path = folder / (base + ".csv"), folder / (base + ".txt")
        write_csv, write_txt = choice in {"1","3"}, choice in {"2","3"}
        csv_file = txt_file = None
        try:
            folder.mkdir(parents=True, exist_ok=True)
            if write_csv: csv_file = csv_path.open("w", newline="", encoding="utf-8-sig")
            if write_txt: txt_file = txt_path.open("w", encoding="utf-8")
            writer = csv.writer(csv_file) if csv_file else None
            if writer: writer.writerow(["synthetic_username", "synthetic_password"])
            if txt_file: txt_file.write("SYNTHETIC TEST DATA - LOCAL USE ONLY\n")
            while generated < count and not self.stop_event.is_set():
                batch = min(batch_size, count - generated)
                rows = [(make_username(existing), make_password(length)) for _ in range(batch)]
                if writer:
                    writer.writerows(rows)
                    csv_file.flush()
                if txt_file:
                    for username, password in rows: txt_file.write(f"{username}:{password}\n")
                    txt_file.flush()
                generated += len(rows)
                elapsed = max(time.time() - started, 0.001)
                rate = generated / elapsed
                pct = generated * 100 / count
                self.update_ui(progress=pct, status=f"Progress: {generated:,}/{count:,} ({pct:.1f}%) | {rate:.0f} records/sec")
            stopped = self.stop_event.is_set() and generated < count
            paths = []
            if write_csv: paths.append(f"CSV: {csv_path}")
            if write_txt: paths.append(f"TXT: {txt_path}")
            self.update_ui(running=False,
                status=f"Stopped. Generated records saved: {generated:,}" if stopped else "DONE. All requested records saved.",
                output_info=f"Records created: {generated:,}\n" + "\n".join(paths),
                progress=generated * 100 / count)
        except (ValueError, OSError) as exc:
            self.update_ui(running=False, status=f"Error: {exc}", output_info=f"Records created: {generated:,}")
        finally:
            if csv_file: csv_file.close()
            if txt_file: txt_file.close()

class ZeroCredentialLabApp(App):
    title = "ZERO CREDENTIAL LAB V2"
    def build(self):
        Builder.load_string(KV)
        return ZeroRoot()

if __name__ == "__main__":
    ZeroCredentialLabApp().run()
