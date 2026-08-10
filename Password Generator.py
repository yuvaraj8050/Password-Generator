import csv
import hashlib
import json
import math
import secrets
import string
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import urllib.request

# Built-in curated clean wordlist for XKCD Passphrases (Zero external files needed)
PASSPHRASE_WORDS = [
    "ability", "account", "accuracy", "action", "active", "actor", "adapter", "address",
    "advance", "adventure", "advice", "airport", "alarm", "alcohol", "alert", "algebra",
    "alliance", "alphabet", "alter", "altitude", "aluminum", "always", "amber", "ambient",
    "anchor", "ancient", "angel", "angle", "animal", "animate", "answer", "antenna",
    "antique", "aperture", "apology", "apparel", "appeal", "apple", "appliance", "archive",
    "arctic", "arena", "argon", "armored", "array", "arrow", "artifact", "artisan",
    "artist", "aspect", "asphalt", "assembly", "asset", "assist", "asterisk", "astronomy",
    "atlas", "atmosphere", "atom", "atomic", "atrium", "attic", "attitude", "attract",
    "auction", "audio", "audit", "august", "aura", "authentic", "author", "auto",
    "autumn", "avalanche", "avatar", "avenue", "average", "aviation", "avocado", "award",
    "aware", "awesome", "axis", "azimuth", "azure", "balance", "balcony", "ballot",
    "bamboo", "banner", "barley", "barometer", "barrier", "basalt", "baseline", "beacon",
    "beam", "bedroom", "bell", "benefit", "bicycle", "binary", "biography", "biology",
    "biscuit", "bishop", "bitter", "blanket", "blast", "blender", "blizzard", "blockade",
    "blossom", "blueprint", "border", "botany", "boulder", "bracket", "breeze", "brick",
    "bridge", "bronze", "bubble", "bucket", "buffer", "builder", "bulletin", "bundle",
    "bureau", "butter", "button", "cabin", "cable", "cactus", "cadet", "calcium",
    "calendar", "calibrate", "calm", "camera", "camp", "canopy", "canvas", "canyon",
    "capital", "capsule", "captain", "carbon", "cardinal", "cargo", "carousel", "carpet"
]


class UltraPasswordGenerator:
    def __init__(self, root):
        self.root = root
        self.root.title("🛡️ Ultra Password Generator & Security Suite")
        self.root.geometry("620x750")
        self.root.resizable(False, False)

        # Theme Configuration
        self.dark_mode = True
        self.style = ttk.Style()
        self.style.theme_use('clam')

        # Character Sets
        self.UPPERCASE = string.ascii_uppercase
        self.LOWERCASE = string.ascii_lowercase
        self.DIGITS = string.digits
        self.SYMBOLS = "!@#$%^&*()_+-=[]{}|;:,.<>?"
        self.SIMILAR_CHARS = set("il1Lo0O|")

        # State Variables
        self.is_masked = False
        self.history = []
        self.clear_timer_id = None
        self.clipboard_countdown = 0

        # Build UI
        self._setup_theme()
        self._create_widgets()
        
        # Initial Generation
        self.generate_password()

    def _setup_theme(self):
        if self.dark_mode:
            self.colors = {
                "bg": "#1e1e2e", "fg": "#cdd6f4", "card": "#2a2a3c",
                "accent": "#89b4fa", "accent_hover": "#74c7ec", "success": "#a6e3a1",
                "warning": "#f9e2af", "danger": "#f38ba8", "entry_bg": "#11111b"
            }
        else:
            self.colors = {
                "bg": "#f4f6f9", "fg": "#1f2937", "card": "#ffffff",
                "accent": "#2563eb", "accent_hover": "#1d4ed8", "success": "#16a34a",
                "warning": "#d97706", "danger": "#dc2626", "entry_bg": "#ffffff"
            }

        self.root.configure(bg=self.colors["bg"])
        self.style.configure(".", background=self.colors["bg"], foreground=self.colors["fg"])
        self.style.configure("TLabelframe", background=self.colors["card"], foreground=self.colors["fg"])
        self.style.configure("TLabelframe.Label", background=self.colors["card"], foreground=self.colors["accent"], font=("Helvetica", 10, "bold"))
        self.style.configure("TFrame", background=self.colors["card"])
        self.style.configure("TButton", background=self.colors["accent"], foreground="#ffffff", font=("Helvetica", 9, "bold"))
        self.style.map("TButton", background=[("active", self.colors["accent_hover"])])

    def toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self._setup_theme()
        # Refresh history and listbox colors
        self.history_box.configure(bg=self.colors["entry_bg"], fg=self.colors["fg"])
        self.bulk_text.configure(bg=self.colors["entry_bg"], fg=self.colors["fg"])
        self.theme_btn.config(text="☀️ Light Mode" if self.dark_mode else "🌙 Dark Mode")

    def _create_widgets(self):
        # Header Bar
        header_frame = tk.Frame(self.root, bg=self.colors["bg"])
        header_frame.pack(fill="x", padx=20, pady=(15, 5))

        title_lbl = tk.Label(
            header_frame, 
            text="🛡️ Ultra Security Suite", 
            font=("Helvetica", 16, "bold"), 
            bg=self.colors["bg"], 
            fg=self.colors["accent"]
        )
        title_lbl.pack(side="left")

        self.theme_btn = tk.Button(
            header_frame, 
            text="☀️ Light Mode" if self.dark_mode else "🌙 Dark Mode", 
            command=self.toggle_theme,
            relief="flat",
            bg=self.colors["card"],
            fg=self.colors["fg"],
            font=("Helvetica", 8, "bold")
        )
        self.theme_btn.pack(side="right")

        # Tabbed Notebook UI
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=10)

        # TAB 1: Generator
        self.tab_gen = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(self.tab_gen, text=" 🔑 Password Generator ")
        self._build_generator_tab()

        # TAB 2: Security Analyzer & Breach Check
        self.tab_audit = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(self.tab_audit, text=" 📊 Security Audit & Breach Check ")
        self._build_audit_tab()

        # TAB 3: Bulk Generator
        self.tab_bulk = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(self.tab_bulk, text=" 📦 Bulk Generator ")
        self._build_bulk_tab()

    # --- TAB 1: GENERATOR BUILD ---
    def _build_generator_tab(self):
        # Output Box
        out_frame = ttk.LabelFrame(self.tab_gen, text=" Active Password ", padding=10)
        out_frame.pack(fill="x", pady=5)

        self.pwd_entry = tk.Entry(
            out_frame, 
            font=("Consolas", 14, "bold"), 
            justify="center", 
            bg=self.colors["entry_bg"], 
            fg=self.colors["fg"],
            insertbackground=self.colors["fg"],
            relief="flat"
        )
        self.pwd_entry.pack(side="left", fill="x", expand=True, padx=(0, 5), ipady=4)

        self.toggle_btn = ttk.Button(out_frame, text="👁️", width=3, command=self.toggle_visibility)
        self.toggle_btn.pack(side="left", padx=2)

        self.copy_btn = ttk.Button(out_frame, text="Copy", command=self.copy_to_clipboard)
        self.copy_btn.pack(side="left", padx=2)

        # Countdown Banner
        self.clipboard_lbl = tk.Label(self.tab_gen, text="", font=("Helvetica", 8, "italic"), bg=self.colors["card"], fg=self.colors["warning"])
        self.clipboard_lbl.pack(fill="x")

        # Mode Selection
        mode_frame = ttk.LabelFrame(self.tab_gen, text=" Generator Mode ", padding=10)
        mode_frame.pack(fill="x", pady=5)

        self.mode_var = tk.StringVar(value="char")
        rb1 = ttk.Radiobutton(mode_frame, text="Standard Character Password", value="char", variable=self.mode_var, command=self._on_mode_change)
        rb2 = ttk.Radiobutton(mode_frame, text="XKCD Passphrase (Multi-Word)", value="passphrase", variable=self.mode_var, command=self._on_mode_change)
        rb1.pack(anchor="w")
        rb2.pack(anchor="w")

        # Controls Container
        self.controls_frame = ttk.LabelFrame(self.tab_gen, text=" Configuration ", padding=10)
        self.controls_frame.pack(fill="x", pady=5)

        # Character Controls Frame
        self.char_controls = ttk.Frame(self.controls_frame)
        self.char_controls.pack(fill="x")

        slider_f = ttk.Frame(self.char_controls)
        slider_f.pack(fill="x", pady=2)
        ttk.Label(slider_f, text="Length:").pack(side="left")
        self.len_lbl = ttk.Label(slider_f, text="16", font=("Helvetica", 10, "bold"))
        self.len_lbl.pack(side="right")

        self.length_slider = ttk.Scale(self.char_controls, from_=6, to=64, orient="horizontal", command=self._on_slider_move)
        self.length_slider.set(16)
        self.length_slider.pack(fill="x", pady=(0, 5))

        self.inc_upper_var = tk.BooleanVar(value=True)
        self.inc_lower_var = tk.BooleanVar(value=True)
        self.inc_digits_var = tk.BooleanVar(value=True)
        self.inc_symbols_var = tk.BooleanVar(value=True)
        self.exc_similar_var = tk.BooleanVar(value=False)

        cbs = [
            ("Uppercase (A-Z)", self.inc_upper_var),
            ("Lowercase (a-z)", self.inc_lower_var),
            ("Numbers (0-9)", self.inc_digits_var),
            ("Symbols (!@#$)", self.inc_symbols_var),
            ("Exclude Similar (i, l, 1, O, 0)", self.exc_similar_var)
        ]
        for t, v in cbs:
            ttk.Checkbutton(self.char_controls, text=t, variable=v, command=self.generate_password).pack(anchor="w")

        # Passphrase Controls Frame (Hidden by default)
        self.passphrase_controls = ttk.Frame(self.controls_frame)
        
        word_f = ttk.Frame(self.passphrase_controls)
        word_f.pack(fill="x", pady=2)
        ttk.Label(word_f, text="Word Count:").pack(side="left")
        self.words_lbl = ttk.Label(word_f, text="4", font=("Helvetica", 10, "bold"))
        self.words_lbl.pack(side="right")

        self.words_slider = ttk.Scale(self.passphrase_controls, from_=3, to=10, orient="horizontal", command=self._on_passphrase_slider_move)
        self.words_slider.set(4)
        self.words_slider.pack(fill="x", pady=(0, 5))

        sep_f = ttk.Frame(self.passphrase_controls)
        sep_f.pack(fill="x", pady=2)
        ttk.Label(sep_f, text="Separator:").pack(side="left")
        self.sep_entry = ttk.Entry(sep_f, width=5)
        self.sep_entry.insert(0, "-")
        self.sep_entry.pack(side="right")

        self.pp_capitalize_var = tk.BooleanVar(value=True)
        self.pp_number_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(self.passphrase_controls, text="Capitalize Words", variable=self.pp_capitalize_var, command=self.generate_password).pack(anchor="w")
        ttk.Checkbutton(self.passphrase_controls, text="Append Random Number", variable=self.pp_number_var, command=self.generate_password).pack(anchor="w")

        # Generate Button
        ttk.Button(self.tab_gen, text="⚡ Generate New Password", command=self.generate_password).pack(fill="x", pady=10)

        # History Listbox
        hist_frame = ttk.LabelFrame(self.tab_gen, text=" History ", padding=5)
        hist_frame.pack(fill="x")
        self.history_box = tk.Listbox(hist_frame, height=3, font=("Consolas", 9), bg=self.colors["entry_bg"], fg=self.colors["fg"], relief="flat")
        self.history_box.pack(fill="x")

    def _on_mode_change(self):
        if self.mode_var.get() == "char":
            self.passphrase_controls.pack_forget()
            self.char_controls.pack(fill="x")
        else:
            self.char_controls.pack_forget()
            self.passphrase_controls.pack(fill="x")
        self.generate_password()

    def _on_slider_move(self, val):
        self.len_lbl.config(text=str(int(float(val))))
        self.generate_password()

    def _on_passphrase_slider_move(self, val):
        self.words_lbl.config(text=str(int(float(val))))
        self.generate_password()

    # --- TAB 2: AUDIT & BREACH TAB BUILD ---
    def _build_audit_tab(self):
        audit_frame = ttk.LabelFrame(self.tab_audit, text=" Password Strength Analytics ", padding=10)
        audit_frame.pack(fill="x", pady=5)

        self.audit_entropy_lbl = ttk.Label(audit_frame, text="Entropy: 0 bits", font=("Helvetica", 10, "bold"))
        self.audit_entropy_lbl.pack(anchor="w", pady=2)

        self.audit_pool_lbl = ttk.Label(audit_frame, text="Pool Size: 0 characters")
        self.audit_pool_lbl.pack(anchor="w", pady=2)

        # Crack Times
        crack_frame = ttk.LabelFrame(self.tab_audit, text=" Estimated Crack Times ", padding=10)
        crack_frame.pack(fill="x", pady=5)

        self.online_crack_lbl = ttk.Label(crack_frame, text="Online Attack (100 req/sec): Calculating...")
        self.online_crack_lbl.pack(anchor="w", pady=3)

        self.offline_crack_lbl = ttk.Label(crack_frame, text="Offline GPU Rig (100 Billion/sec): Calculating...")
        self.offline_crack_lbl.pack(anchor="w", pady=3)

        # HaveIBeenPwned API Check
        pwn_frame = ttk.LabelFrame(self.tab_audit, text=" HaveIBeenPwned Breach Check (k-Anonymity) ", padding=10)
        pwn_frame.pack(fill="x", pady=10)

        pwn_desc = ttk.Label(pwn_frame, text="Securely checks if password was leaked in data breaches.\n(Only first 5 characters of SHA-1 hash are sent).", wraplength=450)
        pwn_desc.pack(anchor="w", pady=2)

        self.pwn_result_lbl = tk.Label(pwn_frame, text="Status: Not Checked", font=("Helvetica", 10, "bold"), fg=self.colors["accent"], bg=self.colors["card"])
        self.pwn_result_lbl.pack(anchor="w", pady=5)

        ttk.Button(pwn_frame, text="🔍 Check Data Breaches", command=self.check_breach_async).pack(fill="x", pady=5)

    # --- TAB 3: BULK GENERATOR TAB BUILD ---
    def _build_bulk_tab(self):
        bulk_ctrl = ttk.Frame(self.tab_bulk)
        bulk_ctrl.pack(fill="x", pady=5)

        ttk.Label(bulk_ctrl, text="Quantity:").pack(side="left")
        self.bulk_count_spin = ttk.Spinbox(bulk_ctrl, from_=5, to=500, width=5)
        self.bulk_count_spin.set(20)
        self.bulk_count_spin.pack(side="left", padx=5)

        ttk.Button(bulk_ctrl, text="Generate Bulk", command=self.generate_bulk).pack(side="left", padx=5)
        ttk.Button(bulk_ctrl, text="💾 Export to File", command=self.export_bulk).pack(side="right")

        self.bulk_text = tk.Text(self.tab_bulk, font=("Consolas", 9), bg=self.colors["entry_bg"], fg=self.colors["fg"], relief="flat", height=20)
        self.bulk_text.pack(fill="both", expand=True, pady=5)

    # --- PASSWORD GENERATION LOGIC ---
    def generate_password(self):
        mode = self.mode_var.get()

        if mode == "char":
            length = int(self.length_slider.get())
            exc_similar = self.exc_similar_var.get()

            def clean_set(s):
                return "".join(c for c in s if c not in self.SIMILAR_CHARS) if exc_similar else s

            pool = ""
            guaranteed = []

            if self.inc_upper_var.get():
                s = clean_set(self.UPPERCASE)
                if s: pool += s; guaranteed.append(secrets.choice(s))
            if self.inc_lower_var.get():
                s = clean_set(self.LOWERCASE)
                if s: pool += s; guaranteed.append(secrets.choice(s))
            if self.inc_digits_var.get():
                s = clean_set(self.DIGITS)
                if s: pool += s; guaranteed.append(secrets.choice(s))
            if self.inc_symbols_var.get():
                s = clean_set(self.SYMBOLS)
                if s: pool += s; guaranteed.append(secrets.choice(s))

            if not pool:
                self.pwd_entry.delete(0, tk.END)
                self.pwd_entry.insert(0, "Select at least 1 set!")
                return ""

            if length < len(guaranteed):
                length = len(guaranteed)
                self.length_slider.set(length)

            remaining = [secrets.choice(pool) for _ in range(length - len(guaranteed))]
            full_list = guaranteed + remaining
            secrets.SystemRandom().shuffle(full_list)
            password = "".join(full_list)
            pool_size = len(set(pool))

        else: # XKCD Passphrase Mode
            count = int(self.words_slider.get())
            sep = self.sep_entry.get()
            selected_words = [secrets.choice(PASSPHRASE_WORDS) for _ in range(count)]
            
            if self.pp_capitalize_var.get():
                selected_words = [w.capitalize() for w in selected_words]

            password = sep.join(selected_words)

            if self.pp_number_var.get():
                password += sep + str(secrets.randbelow(90) + 10)

            pool_size = len(PASSPHRASE_WORDS)

        # Update Display & Analytics
        self.pwd_entry.delete(0, tk.END)
        self.pwd_entry.insert(0, password)
        self.add_to_history(password)
        self.update_analytics(password, pool_size, mode)

        # Reset Breach status on new pass
        self.pwn_result_lbl.config(text="Status: Not Checked (New Password)", fg=self.colors["accent"])

        return password

    # --- ANALYTICS & CRACK TIME CALCULATOR ---
    def update_analytics(self, password, pool_size, mode):
        if not password: return

        if mode == "char":
            entropy = len(password) * math.log2(pool_size) if pool_size > 0 else 0
        else:
            word_count = int(self.words_slider.get())
            entropy = word_count * math.log2(len(PASSPHRASE_WORDS))

        self.audit_entropy_lbl.config(text=f"Entropy: {entropy:.1f} bits")
        self.audit_pool_lbl.config(text=f"Pool Character/Word Space: {pool_size}")

        # Total combinations = 2^entropy
        combinations = 2 ** entropy

        # Crack Times
        online_seconds = combinations / 100
        gpu_seconds = combinations / 100_000_000_000  # 100 Billion guesses/sec

        self.online_crack_lbl.config(text=f"Online Attack (100 req/s): {self._format_time(online_seconds)}")
        self.offline_crack_lbl.config(text=f"Offline GPU Rig (100 Billion/s): {self._format_time(gpu_seconds)}")

    def _format_time(self, seconds):
        if seconds < 1: return "Instantaneous ⚡"
        if seconds < 60: return f"{int(seconds)} Seconds"
        if seconds < 3600: return f"{int(seconds // 60)} Minutes"
        if seconds < 86400: return f"{int(seconds // 3600)} Hours"
        if seconds < 31536000: return f"{int(seconds // 86400)} Days"
        if seconds < 3153600000: return f"{int(seconds // 31536000)} Years"
        return "Centuries / Trillions of Years 🛡️"

    # --- HAVE I BEEN PWNED BREACH CHECK (BACKGROUND THREAD) ---
    def check_breach_async(self):
        password = self.pwd_entry.get()
        if not password: return

        self.pwn_result_lbl.config(text="Status: Checking Breach Database...", fg=self.colors["warning"])
        threading.Thread(target=self._query_pwned_api, args=(password,), daemon=True).start()

    def _query_pwned_api(self, password):
        sha1 = hashlib.sha1(password.encode('utf-8')).hexdigest().upper()
        prefix, suffix = sha1[:5], sha1[5:]
        url = f"https://api.pwnedpasswords.com/range/{prefix}"

        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Python-Password-Gen"})
            with urllib.request.urlopen(req, timeout=5) as resp:
                data = resp.read().decode('utf-8')
                matches = [line.split(':') for line in data.splitlines()]
                
                count = 0
                for match_hash, match_count in matches:
                    if match_hash == suffix:
                        count = int(match_count)
                        break

                if count > 0:
                    msg = f"⚠️ LEAKED! Found {count:,} times in data breaches!"
                    color = self.colors["danger"]
                else:
                    msg = "✅ SAFE! No occurrences found in known breaches."
                    color = self.colors["success"]

                self.root.after(0, lambda: self.pwn_result_lbl.config(text=f"Status: {msg}", fg=color))

        except Exception as e:
            self.root.after(0, lambda: self.pwn_result_lbl.config(text="Status: Error connecting to breach API.", fg=self.colors["danger"]))

    # --- AUTO-CLEARING CLIPBOARD ---
    def copy_to_clipboard(self):
        password = self.pwd_entry.get()
        if password:
            self.root.clipboard_clear()
            self.root.clipboard_append(password)
            self.root.update()

            self.copy_btn.config(text="Copied!")
            self.root.after(1200, lambda: self.copy_btn.config(text="Copy"))

            # Start 30-Second Countdown to Auto-Clear
            self.clipboard_countdown = 30
            if self.clear_timer_id:
                self.root.after_cancel(self.clear_timer_id)
            self._update_clipboard_timer(password)

    def _update_clipboard_timer(self, copied_password):
        if self.clipboard_countdown > 0:
            self.clipboard_lbl.config(text=f"⏱️ Clipboard auto-clears in {self.clipboard_countdown}s")
            self.clipboard_countdown -= 1
            self.clear_timer_id = self.root.after(1000, lambda: self._update_clipboard_timer(copied_password))
        else:
            # Wipe Clipboard if it still contains the password
            try:
                if self.root.clipboard_get() == copied_password:
                    self.root.clipboard_clear()
                    self.clipboard_lbl.config(text="🧹 Clipboard cleared for security.")
            except:
                self.clipboard_lbl.config(text="")

    # --- BULK GENERATOR & EXPORTER ---
    def generate_bulk(self):
        try:
            count = int(self.bulk_count_spin.get())
        except ValueError:
            count = 20

        passwords = [self.generate_password() for _ in range(count)]
        self.bulk_text.delete("1.0", tk.END)
        self.bulk_text.insert(tk.END, "\n".join(passwords))

    def export_bulk(self):
        content = self.bulk_text.get("1.0", tk.END).strip()
        if not content:
            messagebox.showwarning("Warning", "No passwords generated to export!")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text File", "*.txt"), ("CSV File", "*.csv")]
        )

        if file_path:
            with open(file_path, "w", newline="", encoding="utf-8") as f:
                if file_path.endswith(".csv"):
                    writer = csv.writer(f)
                    writer.writerow(["Index", "Password"])
                    for idx, line in enumerate(content.splitlines(), start=1):
                        writer.writerow([idx, line])
                else:
                    f.write(content)
            messagebox.showinfo("Success", f"Exported to {file_path}")

    # --- AUXILIARY HELPERS ---
    def toggle_visibility(self):
        self.is_masked = not self.is_masked
        self.pwd_entry.config(show="*" if self.is_masked else "")
        self.toggle_btn.config(text="🙈" if self.is_masked else "👁️")

    def add_to_history(self, password):
        if self.history and self.history[0] == password: return
        self.history.insert(0, password)
        if len(self.history) > 5: self.history.pop()

        self.history_box.delete(0, tk.END)
        for p in self.history:
            self.history_box.insert(tk.END, p)


if __name__ == "__main__":
    root = tk.Tk()
    app = UltraPasswordGenerator(root)
    root.mainloop()