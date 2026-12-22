from datetime import date, datetime
from tkinter import messagebox

import customtkinter as ctk
from ctkdateentry import CTkDateEntry

from models.equipment import Equipment
from models.event import Event
from services.auth_service import AuthService
from services.denda_service import DendaService
from services.equipment_service import EquipmentService
from services.gudang_service import GudangService
from services.laporan_service import LaporanService
from services.pengembalian_service import PengembalianService
from services.penyerahan_service import PenyerahanService
from services.penyimpanan_service import GudangStorage
from services.reservasi_service import ReservasiService

# --- Palet Warna Modern ---
COLORS = {
    "accent": "#3B82F6",
    "accent_hover": "#2563EB",
    "success": "#10B981",
    "success_bg": "#064E3B",
    "warning": "#F59E0B",
    "warning_bg": "#78350F",
    "danger": "#EF4444",
    "danger_bg": "#7F1D1D",
    "info": "#6366F1",
    "muted": "#64748B",
}

STATUS_STYLE = {
    "Active": ("#10B981", "#064E3B"),
    "Approved": ("#10B981", "#064E3B"),
    "Completed": ("#3B82F6", "#1E3A8A"),
    "Handed Over": ("#3B82F6", "#1E3A8A"),
    "Verified": ("#6366F1", "#312E81"),
    "Lunas": ("#10B981", "#064E3B"),
    "Pending": ("#F59E0B", "#78350F"),
    "Draft": ("#94A3B8", "#334155"),
    "Maintenance": ("#F59E0B", "#78350F"),
    "Inactive": ("#EF4444", "#7F1D1D"),
    "Rejected": ("#EF4444", "#7F1D1D"),
    "Cancelled": ("#EF4444", "#7F1D1D"),
    "Dibatalkan": ("#EF4444", "#7F1D1D"),
    "Belum Lunas": ("#EF4444", "#7F1D1D"),
}


def ambil_tanggal_widget(widget):
    """Ambil objek datetime dari CTkDateEntry dengan aman."""
    # 1. Coba method get_date()
    if hasattr(widget, "get_date"):
        val = widget.get_date()
        if isinstance(val, datetime):
            return val
        if isinstance(val, date):
            return datetime(val.year, val.month, val.day)
        if isinstance(val, str) and val.strip():
            teks = val.strip()
        else:
            teks = str(val).strip()
    # 2. Coba widget internal entry (CTkDateEntry versi tertentu memakai .entry)
    elif hasattr(widget, "entry") and hasattr(widget.entry, "get"):
        teks = widget.entry.get().strip()
    # 3. Coba date_entry / variable jika ada
    elif hasattr(widget, "date_entry") and hasattr(widget.date_entry, "get"):
        teks = widget.date_entry.get().strip()
    elif hasattr(widget, "get"):
        teks = widget.get().strip()
    else:
        raise ValueError(
            f"Tidak bisa membaca tanggal dari {type(widget).__name__}. "
            f"Atribut tersedia: {[a for a in dir(widget) if 'date' in a.lower() or 'get' in a.lower() or 'entry' in a.lower()]}"
        )

    for fmt in ("%Y-%m-%d", "%d-%m-%Y", "%d/%m/%Y", "%m/%d/%Y"):
        try:
            return datetime.strptime(teks, fmt)
        except ValueError:
            continue
    raise ValueError(f"Format tanggal tidak valid: '{teks}'")


# ==========================================================
# 1. HALAMAN LOGIN & REGISTER
# ==========================================================
class AuthView(ctk.CTkFrame):
    """Tampilan Login & Register modern sebelum masuk dashboard."""

    def __init__(self, master, auth_service, on_login_success):
        super().__init__(master, fg_color=("#F1F5F9", "#020617"))
        self.auth_service = auth_service
        self.on_login_success = on_login_success

        card = ctk.CTkFrame(
            self,
            width=440,
            corner_radius=18,
            border_width=1,
            border_color=("#E2E8F0", "#1E293B"),
        )
        card.place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            card,
            text="⬡  EventHub",
            font=ctk.CTkFont(size=26, weight="bold"),
        ).pack(pady=(32, 4))
        ctk.CTkLabel(
            card,
            text="Masuk atau buat akun untuk mengelola event & equipment",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["muted"],
        ).pack(pady=(0, 20), padx=32)

        self.mode_switch = ctk.CTkSegmentedButton(
            card,
            values=["Login", "Register"],
            command=self._switch_mode,
            height=38,
        )
        self.mode_switch.set("Login")
        self.mode_switch.pack(fill="x", padx=32, pady=(0, 18))

        self.form_container = ctk.CTkFrame(card, fg_color="transparent")
        self.form_container.pack(fill="x", padx=32, pady=(0, 24))

        self._build_login_form()

    def _clear_form(self):
        for w in self.form_container.winfo_children():
            w.destroy()

    def _switch_mode(self, mode):
        self._clear_form()
        if mode == "Login":
            self._build_login_form()
        else:
            self._build_register_form()

    def _build_login_form(self):
        self.in_login_email = ctk.CTkEntry(
            self.form_container, placeholder_text="Email", height=42
        )
        self.in_login_email.pack(fill="x", pady=6)

        self.in_login_pass = ctk.CTkEntry(
            self.form_container, placeholder_text="Password", show="•", height=42
        )
        self.in_login_pass.pack(fill="x", pady=6)

        ctk.CTkButton(
            self.form_container,
            text="Masuk",
            height=42,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=COLORS["accent"],
            hover_color=COLORS["accent_hover"],
            command=self._handle_login,
        ).pack(fill="x", pady=(14, 6))

        ctk.CTkLabel(
            self.form_container,
            text="Akun Admin default:\n• admin@kampus.ac.id / admin123\n(Register otomatis jadi Penanggung Jawab)",
            font=ctk.CTkFont(size=11),
            text_color=COLORS["muted"],
            justify="center",
        ).pack(pady=(8, 0))

    def _build_register_form(self):
        self.in_reg_user = ctk.CTkEntry(
            self.form_container, placeholder_text="Username", height=40
        )
        self.in_reg_user.pack(fill="x", pady=5)

        self.in_reg_email = ctk.CTkEntry(
            self.form_container, placeholder_text="Email", height=40
        )
        self.in_reg_email.pack(fill="x", pady=5)

        self.in_reg_telp = ctk.CTkEntry(
            self.form_container, placeholder_text="No. Telepon", height=40
        )
        self.in_reg_telp.pack(fill="x", pady=5)

        self.in_reg_pass = ctk.CTkEntry(
            self.form_container, placeholder_text="Password", show="•", height=40
        )
        self.in_reg_pass.pack(fill="x", pady=5)

        ctk.CTkButton(
            self.form_container,
            text="Daftar sebagai Penanggung Jawab",
            height=42,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color=COLORS["success"],
            command=self._handle_register,
        ).pack(fill="x", pady=(12, 4))

    def _handle_login(self):
        email = self.in_login_email.get().strip()
        password = self.in_login_pass.get().strip()
        if not email or not password:
            messagebox.showerror("Error", "Email dan password wajib diisi")
            return

        user = self.auth_service.login(email, password)
        if user is None:
            messagebox.showerror("Login Gagal", "Email atau password salah")
            return

        self.on_login_success(user)

    def _handle_register(self):
        username = self.in_reg_user.get().strip()
        email = self.in_reg_email.get().strip()
        no_telp = self.in_reg_telp.get().strip()
        password = self.in_reg_pass.get().strip()

        if not all([username, email, no_telp, password]):
            messagebox.showerror("Error", "Semua field wajib diisi")
            return

        try:
            user = self.auth_service.register(username, email, password, no_telp)
            messagebox.showinfo(
                "Berhasil",
                f"Akun Penanggung Jawab '{user.username}' berhasil dibuat! Silakan login.",
            )
            self.mode_switch.set("Login")
            self._switch_mode("Login")
            self.in_login_email.insert(0, email)
        except ValueError as e:
            messagebox.showerror("Registrasi Gagal", str(e))


# ==========================================================
# 2. DASHBOARD UTAMA (ROLE-BASED: ADMIN vs PENANGGUNG JAWAB)
# ==========================================================
class DashboardView(ctk.CTkFrame):
    def __init__(self, master, current_user, on_logout, services):
        super().__init__(master, fg_color="transparent")
        self.current_user = current_user
        self.is_admin = getattr(current_user, "role", "penanggung_jawab") == "admin"
        self.on_logout = on_logout

        # Gunakan shared services dari MainApp agar data tetap ada saat ganti akun
        self.gudang_service = services["gudang"]
        self.equipment_service = services["equipment"]
        self.reservasi_service = services["reservasi"]
        self.penyerahan_service = services["penyerahan"]
        self.pengembalian_service = services["pengembalian"]
        self.denda_service = services["denda"]
        self.gudang_storage = services["storage"]
        self.laporan_service = services["laporan"]
        self.events = services["events"]
        self.state_ids = services["ids"]

        # Grid Utama: Sidebar (0) + Area Konten (1)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self.nav_buttons = {}
        self.pages = {}

        self._build_sidebar()
        self._build_header()

        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.grid(row=1, column=1, sticky="nsew", padx=24, pady=(0, 20))
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(0, weight=1)

        self._build_page_dashboard()
        self._build_page_event()
        self._build_page_reservasi()

        if self.is_admin:
            self._build_page_gudang()
            self._build_page_penyerahan()
            self._build_page_pengembalian()
            self._build_page_denda()

        self.show_page("dashboard")

    # ----------------------------------------------------------
    # HELPER GUARD HAK AKSES
    # ----------------------------------------------------------
    def _wajib_admin(self, aksi_nama="Aksi ini"):
        if not self.is_admin:
            messagebox.showwarning(
                "Akses Ditolak", f"{aksi_nama} hanya diizinkan untuk Admin."
            )
            return False
        return True

    def _wajib_pj(self, aksi_nama="Aksi ini"):
        if self.is_admin:
            messagebox.showwarning(
                "Akses Ditolak",
                f"{aksi_nama} hanya diizinkan untuk Penanggung Jawab.",
            )
            return False
        return True

    # ----------------------------------------------------------
    # HELPER UI MODERN
    # ----------------------------------------------------------
    def _badge(self, parent, text):
        fg, bg = STATUS_STYLE.get(text, ("#CBD5E1", "#334155"))
        return ctk.CTkLabel(
            parent,
            text=f"  {text}  ",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=fg,
            fg_color=bg,
            corner_radius=10,
            height=24,
        )

    def _card(self, parent, corner_radius=14):
        return ctk.CTkFrame(
            parent,
            corner_radius=corner_radius,
            border_width=1,
            border_color=("#E2E8F0", "#1E293B"),
        )

    def _clear(self, widget):
        for child in widget.winfo_children():
            child.destroy()

    def _cari_equipment_by_id(self, eq_id):
        """Cari equipment secara aman tanpa bergantung pada nama method di GudangService."""
        for eq in self.gudang_service.list_semua_equipment():
            if eq.equipment_id == eq_id:
                return eq
        return None

    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(
            self, width=230, corner_radius=0, fg_color=("#F8FAFC", "#0F172A")
        )
        sidebar.grid(row=0, column=0, rowspan=2, sticky="nsew")
        sidebar.grid_rowconfigure(9, weight=1)

        ctk.CTkLabel(
            sidebar,
            text="⬡  EventHub",
            font=ctk.CTkFont(size=22, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, padx=22, pady=(26, 4), sticky="ew")

        ctk.CTkLabel(
            sidebar,
            text="Event & Equipment Manager",
            font=ctk.CTkFont(size=11),
            text_color=COLORS["muted"],
            anchor="w",
        ).grid(row=1, column=0, padx=22, pady=(0, 22), sticky="ew")

        if self.is_admin:
            menu_items = [
                ("dashboard", "📊  Dashboard"),
                ("gudang", "📦  Gudang"),
                ("event", "📅  Event"),
                ("reservasi", "⚡  Reservasi"),
                ("penyerahan", "🤝  Penyerahan"),
                ("pengembalian", "↩️  Pengembalian"),
                ("denda", "💳  Denda & Laporan"),
            ]
        else:
            menu_items = [
                ("dashboard", "📊  Dashboard"),
                ("event", "📅  Event"),
                ("reservasi", "⚡  Reservasi"),
            ]

        for idx, (key, label) in enumerate(menu_items, start=2):
            btn = ctk.CTkButton(
                sidebar,
                text=label,
                anchor="w",
                height=42,
                corner_radius=10,
                font=ctk.CTkFont(size=13, weight="bold"),
                fg_color="transparent",
                text_color=("#334155", "#CBD5E1"),
                hover_color=("#E2E8F0", "#1E293B"),
                command=lambda k=key: self.show_page(k),
            )
            btn.grid(row=idx, column=0, padx=14, pady=3, sticky="ew")
            self.nav_buttons[key] = btn

        # Info User yang sedang login + Role + tombol Logout
        user_box = ctk.CTkFrame(
            sidebar, fg_color=("#E2E8F0", "#1E293B"), corner_radius=10
        )
        user_box.grid(row=9, column=0, padx=14, pady=(10, 6), sticky="sew")

        ctk.CTkLabel(
            user_box,
            text=f"👤  {self.current_user.username}",
            font=ctk.CTkFont(size=12, weight="bold"),
            anchor="w",
        ).pack(fill="x", padx=12, pady=(10, 0))
        ctk.CTkLabel(
            user_box,
            text=self.current_user.email,
            font=ctk.CTkFont(size=10),
            text_color=COLORS["muted"],
            anchor="w",
        ).pack(fill="x", padx=12, pady=(0, 2))

        role_label = "Admin" if self.is_admin else "Penanggung Jawab"
        ctk.CTkLabel(
            user_box,
            text=f"Role: {role_label}",
            font=ctk.CTkFont(size=10, weight="bold"),
            text_color=COLORS["accent"] if self.is_admin else COLORS["success"],
            anchor="w",
        ).pack(fill="x", padx=12, pady=(0, 8))

        ctk.CTkButton(
            user_box,
            text="Logout",
            height=28,
            fg_color=COLORS["danger"],
            command=self.on_logout,
        ).pack(fill="x", padx=10, pady=(0, 10))

        # Footer toggle tema
        theme_row = ctk.CTkFrame(sidebar, fg_color="transparent")
        theme_row.grid(row=10, column=0, padx=18, pady=14, sticky="ew")
        ctk.CTkLabel(
            theme_row,
            text="Dark Mode",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["muted"],
        ).pack(side="left")
        self.theme_switch = ctk.CTkSwitch(
            theme_row,
            text="",
            width=44,
            command=lambda: ctk.set_appearance_mode(
                "Dark" if self.theme_switch.get() else "Light"
            ),
        )
        if ctk.get_appearance_mode() == "Dark":
            self.theme_switch.select()
        self.theme_switch.pack(side="right")

    def _build_header(self):
        header = ctk.CTkFrame(self, height=70, fg_color="transparent")
        header.grid(row=0, column=1, sticky="ew", padx=24, pady=(16, 12))
        header.grid_columnconfigure(0, weight=1)

        self.header_title = ctk.CTkLabel(
            header, text="Dashboard", font=ctk.CTkFont(size=24, weight="bold")
        )
        self.header_title.grid(row=0, column=0, sticky="w")

        self.header_sub = ctk.CTkLabel(
            header,
            text="Ringkasan sistem peminjaman & inventaris",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["muted"],
        )
        self.header_sub.grid(row=1, column=0, sticky="w")

    def show_page(self, key):
        if not self.is_admin and key not in ("dashboard", "event", "reservasi"):
            messagebox.showwarning("Akses Ditolak", "Halaman ini hanya untuk Admin.")
            return

        titles = {
            "dashboard": ("Dashboard", "Ringkasan sistem peminjaman & inventaris"),
            "gudang": (
                "Gudang & Equipment",
                "Kelola stok, kategori, status, dan penyimpanan JSON",
            ),
            "event": (
                ("Daftar Event (Pantau Admin)", "Admin hanya memantau jadwal event")
                if self.is_admin
                else ("Manajemen Event", "Buat dan kelola jadwal event")
            ),
            "reservasi": (
                (
                    "Priority Queue Reservasi",
                    "Setujui atau tolak pengajuan berdasarkan bobot + FIFO",
                )
                if self.is_admin
                else (
                    "Reservasi & Priority Queue",
                    "Ajukan reservasi dan tambahkan item equipment",
                )
            ),
            "penyerahan": (
                "Penyerahan Barang",
                "Serah terima equipment untuk reservasi Approved",
            ),
            "pengembalian": (
                "Pengembalian Barang",
                "Catat kondisi barang & deteksi keterlambatan",
            ),
            "denda": (
                "Denda & Laporan",
                "Hitung denda, pelunasan, dan ekspor CSV",
            ),
        }
        t, s = titles[key]
        self.header_title.configure(text=t)
        self.header_sub.configure(text=s)

        for k, btn in self.nav_buttons.items():
            if k == key:
                btn.configure(fg_color=COLORS["accent"], text_color="#FFFFFF")
            else:
                btn.configure(
                    fg_color="transparent", text_color=("#334155", "#CBD5E1")
                )

        for frame in self.pages.values():
            frame.grid_forget()
        self.pages[key].grid(row=0, column=0, sticky="nsew")
        self.refresh_all()

    # ----------------------------------------------------------
    # HALAMAN 1: DASHBOARD
    # ----------------------------------------------------------
    def _build_page_dashboard(self):
        page = ctk.CTkFrame(self.content, fg_color="transparent")
        page.grid_columnconfigure((0, 1, 2, 3), weight=1)
        page.grid_rowconfigure(1, weight=1)
        self.pages["dashboard"] = page

        self.kpi_eq = self._create_kpi_card(
            page, 0, "Total Equipment", "0", COLORS["accent"]
        )
        self.kpi_ev = self._create_kpi_card(
            page, 1, "Event Aktif", "0", COLORS["info"]
        )
        self.kpi_res = self._create_kpi_card(
            page, 2, "Reservasi Pending", "0", COLORS["warning"]
        )
        self.kpi_denda = self._create_kpi_card(
            page, 3, "Denda Belum Lunas", "Rp0", COLORS["danger"]
        )

        bottom = self._card(page)
        bottom.grid(row=1, column=0, columnspan=4, sticky="nsew", pady=(18, 0))
        ctk.CTkLabel(
            bottom,
            text="Antrean Prioritas Terbaru (Pending)",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).pack(anchor="w", padx=18, pady=(14, 6))
        self.dash_queue_list = ctk.CTkScrollableFrame(
            bottom, fg_color="transparent"
        )
        self.dash_queue_list.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    def _create_kpi_card(self, parent, col, label, value, color):
        card = self._card(parent)
        card.grid(
            row=0,
            column=col,
            sticky="ew",
            padx=(0 if col == 0 else 8, 8 if col < 3 else 0),
        )
        bar = ctk.CTkFrame(card, height=4, fg_color=color, corner_radius=2)
        bar.pack(fill="x", padx=14, pady=(12, 8))
        ctk.CTkLabel(
            card, text=label, font=ctk.CTkFont(size=12), text_color=COLORS["muted"]
        ).pack(anchor="w", padx=16)
        val_lbl = ctk.CTkLabel(
            card, text=value, font=ctk.CTkFont(size=24, weight="bold")
        )
        val_lbl.pack(anchor="w", padx=16, pady=(2, 14))
        return val_lbl

    # ----------------------------------------------------------
    # HALAMAN 2: GUDANG (KHUSUS ADMIN)
    # ----------------------------------------------------------
    def _build_page_gudang(self):
        page = ctk.CTkFrame(self.content, fg_color="transparent")
        page.grid_columnconfigure(0, weight=1)
        page.grid_columnconfigure(1, weight=2)
        page.grid_rowconfigure(0, weight=1)
        self.pages["gudang"] = page

        form = self._card(page)
        form.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        ctk.CTkLabel(
            form,
            text="Tambah Equipment",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).pack(anchor="w", padx=18, pady=(16, 10))
        self.in_eq_nama = ctk.CTkEntry(
            form, placeholder_text="Nama Equipment", height=38
        )
        self.in_eq_nama.pack(fill="x", padx=18, pady=5)
        self.in_eq_kategori = ctk.CTkComboBox(
            form, values=["Umum", "Audio", "Visual", "Furniture"], height=38
        )
        self.in_eq_kategori.set("Umum")
        self.in_eq_kategori.pack(fill="x", padx=18, pady=5)
        self.in_eq_detail = ctk.CTkEntry(
            form,
            placeholder_text="Detail (Tipe/Ukuran Layar/Material)",
            height=38,
        )
        self.in_eq_detail.pack(fill="x", padx=18, pady=5)
        self.in_eq_stok = ctk.CTkEntry(
            form, placeholder_text="Stok Total", height=38
        )
        self.in_eq_stok.pack(fill="x", padx=18, pady=5)
        self.in_eq_status = ctk.CTkComboBox(
            form, values=["Active", "Maintenance", "Inactive"], height=38
        )
        self.in_eq_status.set("Active")
        self.in_eq_status.pack(fill="x", padx=18, pady=5)

        ctk.CTkButton(
            form,
            text="+  Tambah Equipment",
            height=40,
            command=self.aksi_tambah_equipment,
        ).pack(fill="x", padx=18, pady=(12, 6))
        ctk.CTkButton(
            form,
            text="💾  Simpan ke JSON",
            height=38,
            fg_color="transparent",
            border_width=1,
            command=self.aksi_simpan_json,
        ).pack(fill="x", padx=18, pady=6)

        right = self._card(page)
        right.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        header = ctk.CTkFrame(right, fg_color="transparent")
        header.pack(fill="x", padx=18, pady=(14, 6))
        ctk.CTkLabel(
            header,
            text="Daftar Inventaris",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).pack(side="left")
        self.search_eq = ctk.CTkEntry(
            header, placeholder_text="Cari barang...", width=200, height=34
        )
        self.search_eq.pack(side="right")
        self.search_eq.bind("<KeyRelease>", lambda _: self.refresh_gudang())

        self.list_gudang = ctk.CTkScrollableFrame(right, fg_color="transparent")
        self.list_gudang.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    # ----------------------------------------------------------
    # HALAMAN 3: EVENT (FORM HANYA UNTUK PJ + CTkDateEntry)
    # ----------------------------------------------------------
    def _build_page_event(self):
        page = ctk.CTkFrame(self.content, fg_color="transparent")
        page.grid_rowconfigure(0, weight=1)
        self.pages["event"] = page

        if not self.is_admin:
            page.grid_columnconfigure(0, weight=1)
            page.grid_columnconfigure(1, weight=2)

            form = self._card(page)
            form.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
            ctk.CTkLabel(
                form,
                text="Tambah Event Baru",
                font=ctk.CTkFont(size=16, weight="bold"),
            ).pack(anchor="w", padx=18, pady=(16, 10))
            self.in_ev_nama = ctk.CTkEntry(
                form, placeholder_text="Nama Event", height=38
            )
            self.in_ev_nama.pack(fill="x", padx=18, pady=5)
            self.in_ev_prodi = ctk.CTkEntry(
                form, placeholder_text="Prodi / Unit", height=38
            )
            self.in_ev_prodi.pack(fill="x", padx=18, pady=5)
            self.in_ev_lokasi = ctk.CTkEntry(
                form, placeholder_text="Lokasi", height=38
            )
            self.in_ev_lokasi.pack(fill="x", padx=18, pady=5)

            ctk.CTkLabel(
                form,
                text="Tanggal Mulai",
                font=ctk.CTkFont(size=12),
                text_color=COLORS["muted"],
            ).pack(anchor="w", padx=18, pady=(6, 0))
            self.in_ev_start = CTkDateEntry(form, width=220)
            self.in_ev_start.pack(fill="x", padx=18, pady=(2, 5))

            ctk.CTkLabel(
                form,
                text="Tanggal Selesai",
                font=ctk.CTkFont(size=12),
                text_color=COLORS["muted"],
            ).pack(anchor="w", padx=18, pady=(4, 0))
            self.in_ev_end = CTkDateEntry(form, width=220)
            self.in_ev_end.pack(fill="x", padx=18, pady=(2, 5))

            ctk.CTkButton(
                form,
                text="+  Simpan Event",
                height=40,
                command=self.aksi_tambah_event,
            ).pack(fill="x", padx=18, pady=(12, 8))

            right_col, right_padx = 1, (10, 0)
        else:
            page.grid_columnconfigure(0, weight=1)
            right_col, right_padx = 0, (0, 0)

        right = self._card(page)
        right.grid(row=0, column=right_col, sticky="nsew", padx=right_padx)
        header_lbl = (
            "Daftar Event (Mode Pantau Admin)"
            if self.is_admin
            else "Daftar Event"
        )
        ctk.CTkLabel(
            right, text=header_lbl, font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", padx=18, pady=(14, 6))
        self.list_event = ctk.CTkScrollableFrame(right, fg_color="transparent")
        self.list_event.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    # ----------------------------------------------------------
    # HALAMAN 4: RESERVASI & PRIORITY QUEUE (FORM HANYA UNTUK PJ)
    # ----------------------------------------------------------
    def _build_page_reservasi(self):
        page = ctk.CTkFrame(self.content, fg_color="transparent")
        page.grid_rowconfigure(0, weight=1)
        self.pages["reservasi"] = page

        if not self.is_admin:
            page.grid_columnconfigure(0, weight=1)
            page.grid_columnconfigure(1, weight=2)

            form = self._card(page)
            form.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
            ctk.CTkLabel(
                form, text="Buat Reservasi", font=ctk.CTkFont(size=16, weight="bold")
            ).pack(anchor="w", padx=18, pady=(16, 8))
            self.cb_res_event = ctk.CTkComboBox(form, values=[""], height=38)
            self.cb_res_event.pack(fill="x", padx=18, pady=4)
            ctk.CTkButton(
                form,
                text="+  Buat Reservasi",
                height=38,
                command=self.aksi_buat_reservasi,
            ).pack(fill="x", padx=18, pady=(6, 16))

            ctk.CTkLabel(
                form,
                text="Tambah Item Equipment",
                font=ctk.CTkFont(size=15, weight="bold"),
            ).pack(anchor="w", padx=18, pady=(6, 6))
            self.cb_res_id = ctk.CTkComboBox(form, values=[""], height=38)
            self.cb_res_id.pack(fill="x", padx=18, pady=4)
            self.cb_res_eq = ctk.CTkComboBox(form, values=[""], height=38)
            self.cb_res_eq.pack(fill="x", padx=18, pady=4)
            self.in_res_qty = ctk.CTkEntry(
                form, placeholder_text="Jumlah pinjam", height=38
            )
            self.in_res_qty.pack(fill="x", padx=18, pady=4)
            ctk.CTkButton(
                form,
                text="Tambah ke Reservasi",
                height=38,
                command=self.aksi_tambah_item_reservasi,
            ).pack(fill="x", padx=18, pady=8)

            right_col, right_padx = 1, (10, 0)
        else:
            page.grid_columnconfigure(0, weight=1)
            right_col, right_padx = 0, (0, 0)

        right = self._card(page)
        right.grid(row=0, column=right_col, sticky="nsew", padx=right_padx)
        ctk.CTkLabel(
            right,
            text="Priority Queue & Daftar Reservasi",
            font=ctk.CTkFont(size=16, weight="bold"),
        ).pack(anchor="w", padx=18, pady=(14, 6))
        self.list_reservasi = ctk.CTkScrollableFrame(
            right, fg_color="transparent"
        )
        self.list_reservasi.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    # ----------------------------------------------------------
    # HALAMAN 5: PENYERAHAN (KHUSUS ADMIN)
    # ----------------------------------------------------------
    def _build_page_penyerahan(self):
        page = self._card(self.content)
        self.pages["penyerahan"] = page

        top = ctk.CTkFrame(page, fg_color="transparent")
        top.pack(fill="x", padx=18, pady=16)
        self.cb_serah_res = ctk.CTkComboBox(
            top, values=[""], width=280, height=38
        )
        self.cb_serah_res.pack(side="left", padx=(0, 8))
        self.in_serah_penerima = ctk.CTkEntry(
            top, placeholder_text="Nama Penerima", width=180, height=38
        )
        self.in_serah_penerima.pack(side="left", padx=4)
        self.in_serah_petugas = ctk.CTkEntry(
            top, placeholder_text="Nama Petugas", width=180, height=38
        )
        self.in_serah_petugas.pack(side="left", padx=4)
        ctk.CTkButton(
            top,
            text="+ Buat Penyerahan",
            height=38,
            command=self.aksi_buat_penyerahan,
        ).pack(side="left", padx=(8, 0))

        self.list_penyerahan = ctk.CTkScrollableFrame(
            page, fg_color="transparent"
        )
        self.list_penyerahan.pack(
            fill="both", expand=True, padx=14, pady=(0, 14)
        )

    # ----------------------------------------------------------
    # HALAMAN 6: PENGEMBALIAN (KHUSUS ADMIN + CTkDateEntry)
    # ----------------------------------------------------------
    def _build_page_pengembalian(self):
        page = self._card(self.content)
        self.pages["pengembalian"] = page

        top = ctk.CTkFrame(page, fg_color="transparent")
        top.pack(fill="x", padx=18, pady=16)
        self.cb_kembali_res = ctk.CTkComboBox(
            top, values=[""], width=280, height=38
        )
        self.cb_kembali_res.pack(side="left", padx=(0, 8))
        ctk.CTkLabel(
            top,
            text="Tgl Kembali:",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["muted"],
        ).pack(side="left", padx=(4, 4))
        self.in_kembali_tgl = CTkDateEntry(top, width=160)
        self.in_kembali_tgl.pack(side="left", padx=4)
        ctk.CTkButton(
            top,
            text="+ Catat Pengembalian",
            height=38,
            command=self.aksi_buat_pengembalian,
        ).pack(side="left", padx=(8, 0))

        self.list_pengembalian = ctk.CTkScrollableFrame(
            page, fg_color="transparent"
        )
        self.list_pengembalian.pack(
            fill="both", expand=True, padx=14, pady=(0, 14)
        )

    # ----------------------------------------------------------
    # HALAMAN 7: DENDA & LAPORAN (KHUSUS ADMIN)
    # ----------------------------------------------------------
    def _build_page_denda(self):
        page = self._card(self.content)
        self.pages["denda"] = page

        top = ctk.CTkFrame(page, fg_color="transparent")
        top.pack(fill="x", padx=18, pady=16)
        self.cb_denda_pgb = ctk.CTkComboBox(
            top, values=[""], width=240, height=38
        )
        self.cb_denda_pgb.pack(side="left", padx=(0, 8))
        self.in_denda_tarif = ctk.CTkEntry(
            top, placeholder_text="Tarif/hari (50000)", width=150, height=38
        )
        self.in_denda_tarif.pack(side="left", padx=4)
        ctk.CTkButton(
            top, text="+ Denda Telat", height=38, command=self.aksi_denda_telat
        ).pack(side="left", padx=6)
        ctk.CTkButton(
            top,
            text="📄 Export CSV Gudang & Denda",
            height=38,
            fg_color=COLORS["success"],
            command=self.aksi_export_csv,
        ).pack(side="right")

        self.list_denda = ctk.CTkScrollableFrame(page, fg_color="transparent")
        self.list_denda.pack(fill="both", expand=True, padx=14, pady=(0, 14))

    # ----------------------------------------------------------
    # AKSI (EVENT HANDLERS)
    # ----------------------------------------------------------
    def aksi_tambah_equipment(self):
        if not self._wajib_admin("Menambah equipment"):
            return
        try:
            nama = self.in_eq_nama.get().strip()
            kategori = self.in_eq_kategori.get()
            detail = self.in_eq_detail.get().strip()
            stok = int(self.in_eq_stok.get().strip())
            bobot_str = self.in_eq_bobot.get().strip()
            bobot = int(bobot_str) if bobot_str else None
            status = self.in_eq_status.get()

            self.equipment_service.buat_equipment(
                nama=nama,
                stok_total=stok,
                kategori=kategori,
                detail_khusus=detail,
                status=status,
                bobot=bobot,
                user=self.current_user,
            )
            self.in_eq_nama.delete(0, "end")
            self.in_eq_detail.delete(0, "end")
            self.in_eq_stok.delete(0, "end")
            self.in_eq_bobot.delete(0, "end")
            self.refresh_all()
        except Exception as e:
            messagebox.showerror("Gagal", str(e))

    def aksi_simpan_json(self):
        if not self._wajib_admin("Menyimpan data gudang"):
            return
        self.gudang_storage.simpan_equipment(
            self.gudang_service.list_semua_equipment()
        )
        messagebox.showinfo(
            "Tersimpan", "Data gudang berhasil disimpan ke data/gudang.json"
        )

    def aksi_tambah_event(self):
        if not self._wajib_pj("Membuat event"):
            return
        try:
            nama = self.in_ev_nama.get().strip()
            prodi = self.in_ev_prodi.get().strip()
            lokasi = self.in_ev_lokasi.get().strip()
            start = ambil_tanggal_widget(self.in_ev_start)
            end = ambil_tanggal_widget(self.in_ev_end)
            if end < start:
                raise ValueError(
                    "Tanggal selesai tidak boleh sebelum tanggal mulai"
                )
            if not all([nama, prodi, lokasi]):
                raise ValueError("Nama, prodi, dan lokasi wajib diisi")
            ev = Event(
                self.state_ids["ev"],
                nama,
                "-",
                prodi,
                lokasi,
                start,
                end,
                "Draft",
            )
            self.events.append(ev)
            self.state_ids["ev"] += 1
            self.in_ev_nama.delete(0, "end")
            self.in_ev_prodi.delete(0, "end")
            self.in_ev_lokasi.delete(0, "end")
            self.refresh_all()
        except Exception as e:
            import traceback
            traceback.print_exc()
            messagebox.showerror("Gagal", str(e))

    def aksi_buat_reservasi(self):
        if not self._wajib_pj("Membuat reservasi"):
            return
        try:
            pilihan = self.cb_res_event.get().strip()
            if not pilihan:
                raise ValueError("Belum ada event yang dipilih")
            ev_id = int(pilihan.split(" - ")[0])
            ev = next(e for e in self.events if e.event_id == ev_id)
            self.reservasi_service.buat_reservasi(ev)
            self.refresh_all()
        except Exception as e:
            messagebox.showerror("Gagal", str(e))

    def aksi_tambah_item_reservasi(self):
        if not self._wajib_pj("Menambah item reservasi"):
            return
        try:
            res_pilihan = self.cb_res_id.get().strip()
            eq_pilihan = self.cb_res_eq.get().strip()
            qty_str = self.in_res_qty.get().strip()

            if not res_pilihan:
                raise ValueError("Buat dan pilih reservasi terlebih dahulu")
            if not eq_pilihan:
                raise ValueError("Pilih equipment terlebih dahulu")
            if not qty_str:
                raise ValueError("Jumlah pinjam wajib diisi")

            res_id = int(res_pilihan.split(" - ")[0].replace("#", ""))
            eq_id = int(eq_pilihan.split(" - ")[0])
            qty = int(qty_str)
            if qty <= 0:
                raise ValueError("Jumlah pinjam harus lebih dari 0")

            eq = self._cari_equipment_by_id(eq_id)
            if eq is None:
                raise ValueError(f"Equipment ID {eq_id} tidak ditemukan")
            if qty > eq.stok_total:
                raise ValueError(
                    f"Jumlah pinjam ({qty}) melebihi stok total ({eq.stok_total})"
                )

            self.reservasi_service.tambah_equipment_ke_reservasi(res_id, eq, qty)
            self.in_res_qty.delete(0, "end")
            self.refresh_all()
        except Exception as e:
            messagebox.showerror("Gagal", str(e))

    def aksi_setujui(self, res_id):
        if not self._wajib_admin("Menyetujui reservasi"):
            return
        try:
            self.reservasi_service.setujui_reservasi(res_id)
            self.refresh_all()
        except Exception as e:
            messagebox.showerror("Gagal Menyetujui", str(e))

    def aksi_tolak(self, res_id):
        if not self._wajib_admin("Menolak reservasi"):
            return
        try:
            self.reservasi_service.tolak_reservasi(res_id)
            self.refresh_all()
        except Exception as e:
            messagebox.showerror("Gagal", str(e))

    def aksi_buat_penyerahan(self):
        if not self._wajib_admin("Mencatat penyerahan"):
            return
        try:
            res_id = int(
                self.cb_serah_res.get().split(" - ")[0].replace("#", "")
            )
            res = self.reservasi_service.get_by_id(res_id)
            penerima = self.in_serah_penerima.get().strip() or "PJ Event"
            petugas = (
                self.in_serah_petugas.get().strip()
                or self.current_user.username
            )
            p = self.penyerahan_service.buat_penyerahan(res, penerima, petugas)
            for item in res.detail_items:
                self.penyerahan_service.catat_barang_diserahkan(
                    p.penyerahan_id, item.equipment, item.jumlah
                )
            self.penyerahan_service.konfirmasi_penyerahan(p.penyerahan_id)
            self.refresh_all()
        except Exception as e:
            messagebox.showerror("Gagal", str(e))

    def aksi_buat_pengembalian(self):
        if not self._wajib_admin("Mencatat pengembalian"):
            return
        try:
            res_id = int(
                self.cb_kembali_res.get().split(" - ")[0].replace("#", "")
            )
            res = self.reservasi_service.get_by_id(res_id)
            tgl = ambil_tanggal_widget(self.in_kembali_tgl)
            p = self.pengembalian_service.buat_pengembalian(
                res, tanggal_kembali=tgl
            )
            for item in res.detail_items:
                self.pengembalian_service.catat_barang_kembali(
                    p.pengembalian_id, item.equipment, item.jumlah, "Baik"
                )
            self.pengembalian_service.selesaikan_pengembalian(p.pengembalian_id)
            self.refresh_all()
        except Exception as e:
            messagebox.showerror("Gagal", str(e))

    def aksi_denda_telat(self):
        if not self._wajib_admin("Membuat denda"):
            return
        try:
            pgb_id = int(
                self.cb_denda_pgb.get().split(" - ")[0].replace("#", "")
            )
            pgb = self.pengembalian_service.get_by_id(pgb_id)
            tarif = int(self.in_denda_tarif.get().strip() or 50000)
            self.denda_service.buat_denda_keterlambatan(
                pgb, tarif_per_hari=tarif
            )
            self.refresh_all()
        except Exception as e:
            messagebox.showerror("Gagal", str(e))

    def aksi_lunasi(self, denda_id):
        if not self._wajib_admin("Melunasi denda"):
            return
        try:
            self.denda_service.lunasi_denda(denda_id)
            self.refresh_all()
        except Exception as e:
            messagebox.showerror("Gagal", str(e))

    def aksi_export_csv(self):
        if not self._wajib_admin("Mengekspor laporan CSV"):
            return
        p1 = self.laporan_service.export_laporan_gudang_csv(
            self.gudang_service.list_semua_equipment()
        )
        p2 = self.laporan_service.export_laporan_denda_csv(
            self.denda_service.list_denda()
        )
        messagebox.showinfo(
            "Export Berhasil", f"Laporan disimpan:\n- {p1}\n- {p2}"
        )

    # ----------------------------------------------------------
    # REFRESH SEMUA TAMPILAN
    # ----------------------------------------------------------
    def refresh_all(self):
        eq_list = self.gudang_service.list_semua_equipment()
        queue = self.reservasi_service.get_priority_queue()
        total_denda = self.denda_service.hitung_total_denda_belum_lunas()

        self.kpi_eq.configure(text=str(len(eq_list)))
        self.kpi_ev.configure(text=str(len(self.events)))
        self.kpi_res.configure(text=str(len(queue)))
        self.kpi_denda.configure(text=f"Rp{total_denda:,}")

        self._clear(self.dash_queue_list)
        if not queue:
            ctk.CTkLabel(
                self.dash_queue_list,
                text="Belum ada reservasi Pending.",
                text_color=COLORS["muted"],
            ).pack(pady=20)
        for idx, r in enumerate(queue, start=1):
            row = self._card(self.dash_queue_list, corner_radius=10)
            row.pack(fill="x", pady=4, padx=4)
            ctk.CTkLabel(
                row,
                text=f"#{idx}   Res #{r.reservasi_id} — {r.event.nama}   |   Bobot: {r.hitung_bobot_kerugian()}",
                font=ctk.CTkFont(size=13, weight="bold"),
            ).pack(side="left", padx=14, pady=12)
            self._badge(row, r.status).pack(side="right", padx=14)

        self.refresh_event()
        self.refresh_reservasi()

        if self.is_admin:
            self.refresh_gudang()
            self.refresh_penyerahan()
            self.refresh_pengembalian()
            self.refresh_denda()

    def refresh_gudang(self):
        self._clear(self.list_gudang)
        kw = self.search_eq.get().strip().lower()
        for eq in self.gudang_service.list_semua_equipment():
            if kw and kw not in eq.nama.lower():
                continue
            row = self._card(self.list_gudang, corner_radius=10)
            row.pack(fill="x", pady=4, padx=4)
            kategori = eq.get_kategori() if hasattr(eq, "get_kategori") else "Umum"
            ctk.CTkLabel(
                row,
                text=f"[{eq.equipment_id}]  {eq.nama}  ({kategori})",
                font=ctk.CTkFont(size=13, weight="bold"),
            ).pack(side="left", padx=14, pady=12)
            self._badge(row, eq.status).pack(side="right", padx=14)
            ctk.CTkLabel(
                row,
                text=f"Stok: {eq.stok_total}   •   Bobot: {eq.bobot}",
                text_color=COLORS["muted"],
                font=ctk.CTkFont(size=12),
            ).pack(side="right", padx=10)

    def refresh_event(self):
        self._clear(self.list_event)
        for ev in self.events:
            row = self._card(self.list_event, corner_radius=10)
            row.pack(fill="x", pady=4, padx=4)
            ctk.CTkLabel(
                row,
                text=f"[{ev.event_id}] {ev.nama}  •  {ev.lokasi} ({ev.start_date.strftime('%d %b %Y')})",
                font=ctk.CTkFont(size=13, weight="bold"),
            ).pack(side="left", padx=14, pady=12)
            self._badge(row, ev.status).pack(side="right", padx=14)

    def refresh_reservasi(self):
        if not self.is_admin:
            ev_vals = [f"{e.event_id} - {e.nama}" for e in self.events] or [""]
            self.cb_res_event.configure(values=ev_vals)
            self.cb_res_event.set(ev_vals[0])

            res_vals = [
                f"#{r.reservasi_id} - {r.event.nama}"
                for r in self.reservasi_service.reservasi_list
            ] or [""]
            self.cb_res_id.configure(values=res_vals)
            self.cb_res_id.set(res_vals[0])

            eq_vals = [
                f"{e.equipment_id} - {e.nama}"
                for e in self.gudang_service.list_semua_equipment()
            ] or [""]
            self.cb_res_eq.configure(values=eq_vals)
            self.cb_res_eq.set(eq_vals[0])

        self._clear(self.list_reservasi)
        ordered = self.reservasi_service.get_priority_queue() + [
            r
            for r in self.reservasi_service.reservasi_list
            if r.status != "Pending"
        ]
        for r in ordered:
            row = self._card(self.list_reservasi, corner_radius=10)
            row.pack(fill="x", pady=4, padx=4)
            items_txt = (
                ", ".join(
                    f"{i.equipment.nama} ({i.jumlah})" for i in r.detail_items
                )
                or "Belum ada item"
            )
            info = ctk.CTkFrame(row, fg_color="transparent")
            info.pack(side="left", padx=14, pady=10)
            ctk.CTkLabel(
                info,
                text=f"Res #{r.reservasi_id} — {r.event.nama}   |   Bobot: {r.hitung_bobot_kerugian()}",
                font=ctk.CTkFont(size=13, weight="bold"),
            ).pack(anchor="w")
            ctk.CTkLabel(
                info,
                text=items_txt,
                font=ctk.CTkFont(size=11),
                text_color=COLORS["muted"],
            ).pack(anchor="w")

            self._badge(row, r.status).pack(side="right", padx=(6, 14))
            if r.status == "Pending" and self.is_admin:
                ctk.CTkButton(
                    row,
                    text="Tolak",
                    width=62,
                    height=28,
                    fg_color=COLORS["danger"],
                    command=lambda rid=r.reservasi_id: self.aksi_tolak(rid),
                ).pack(side="right", padx=3)
                ctk.CTkButton(
                    row,
                    text="Setujui",
                    width=68,
                    height=28,
                    fg_color=COLORS["success"],
                    command=lambda rid=r.reservasi_id: self.aksi_setujui(rid),
                ).pack(side="right", padx=3)

    def refresh_penyerahan(self):
        approved = [
            f"#{r.reservasi_id} - {r.event.nama}"
            for r in self.reservasi_service.reservasi_list
            if r.status == "Approved"
        ] or [""]
        self.cb_serah_res.configure(values=approved)
        self.cb_serah_res.set(approved[0])
        self._clear(self.list_penyerahan)
        for p in self.penyerahan_service.list_penyerahan():
            row = self._card(self.list_penyerahan, corner_radius=10)
            row.pack(fill="x", pady=4, padx=4)
            ctk.CTkLabel(
                row,
                text=f"Penyerahan #{p.penyerahan_id}  •  Res #{p.reservasi.reservasi_id}  •  Penerima: {p.penerima}",
                font=ctk.CTkFont(size=13, weight="bold"),
            ).pack(side="left", padx=14, pady=12)
            self._badge(row, p.status).pack(side="right", padx=14)

    def refresh_pengembalian(self):
        approved = [
            f"#{r.reservasi_id} - {r.event.nama}"
            for r in self.reservasi_service.reservasi_list
            if r.status == "Approved"
        ] or [""]
        self.cb_kembali_res.configure(values=approved)
        self.cb_kembali_res.set(approved[0])
        self._clear(self.list_pengembalian)
        for p in self.pengembalian_service.list_pengembalian():
            row = self._card(self.list_pengembalian, corner_radius=10)
            row.pack(fill="x", pady=4, padx=4)
            telat = (
                f"Terlambat {p.hitung_hari_terlambat()} hari"
                if p.is_terlambat()
                else "Tepat waktu"
            )
            ctk.CTkLabel(
                row,
                text=f"Pengembalian #{p.pengembalian_id}  •  Res #{p.reservasi.reservasi_id}  •  {telat}",
                font=ctk.CTkFont(size=13, weight="bold"),
            ).pack(side="left", padx=14, pady=12)
            self._badge(row, p.status).pack(side="right", padx=14)

    def refresh_denda(self):
        pgb_vals = [
            f"#{p.pengembalian_id} - Res #{p.reservasi.reservasi_id}"
            for p in self.pengembalian_service.list_pengembalian()
        ] or [""]
        self.cb_denda_pgb.configure(values=pgb_vals)
        self.cb_denda_pgb.set(pgb_vals[0])
        self._clear(self.list_denda)
        for d in self.denda_service.list_denda():
            row = self._card(self.list_denda, corner_radius=10)
            row.pack(fill="x", pady=4, padx=4)
            ctk.CTkLabel(
                row,
                text=f"Denda #{d.denda_id} ({d.get_jenis_denda()})  •  Rp{d.nominal:,}",
                font=ctk.CTkFont(size=13, weight="bold"),
            ).pack(side="left", padx=14, pady=12)
            self._badge(row, d.status).pack(side="right", padx=14)
            if d.status == "Belum Lunas":
                ctk.CTkButton(
                    row,
                    text="Lunasi",
                    width=70,
                    height=28,
                    fg_color=COLORS["success"],
                    command=lambda did=d.denda_id: self.aksi_lunasi(did),
                ).pack(side="right", padx=6)


# ==========================================================
# 3. CONTROLLER UTAMA (AUTH <-> DASHBOARD)
# ==========================================================
class MainApp(ctk.CTk):
    """Window utama yang mengatur perpindahan AuthView <-> Dashboard."""

    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("blue")

        self.title("Event & Equipment Hub")
        self.geometry("1280x800")
        self.minsize(1100, 700)

        self.auth_service = AuthService()

        gudang_svc = GudangService()
        self.services = {
            "gudang": gudang_svc,
            "equipment": EquipmentService(gudang_svc),
            "reservasi": ReservasiService(),
            "penyerahan": PenyerahanService(),
            "pengembalian": PengembalianService(),
            "denda": DendaService(),
            "storage": GudangStorage("data/gudang.json"),
            "laporan": LaporanService("laporan"),
            "events": [],
            "ids": {"ev": 1},
        }
        self._seed_data_awal()

        self.current_view = None
        self.show_auth()

    def _seed_data_awal(self):
        loaded = self.services["storage"].muat_equipment()
        if loaded:
            for eq in loaded:
                self.services["gudang"].tambah_equipment(eq)
                self.services["equipment"].equipment_list.append(eq)
                self.services["equipment"].next_id = max(
                    self.services["equipment"].next_id, eq.equipment_id + 1
                )
        else:
            for eq in [
                Equipment(1, "Mic Wireless", stok_total=5, status="Active", bobot=3),
                Equipment(2, "Proyektor 4K", stok_total=3, status="Active", bobot=5),
                Equipment(3, "Kursi Lipat", stok_total=50, status="Active", bobot=1),
                Equipment(
                    4, "Speaker Portable", stok_total=2, status="Maintenance", bobot=4
                ),
            ]:
                self.services["gudang"].tambah_equipment(eq)
                self.services["equipment"].equipment_list.append(eq)
            self.services["equipment"].next_id = 5

        ev = Event(
            event_id=1,
            nama="Seminar Nasional TI",
            deskripsi="Seminar teknologi tahunan",
            prodi="Informatika",
            lokasi="Auditorium",
            start_date=datetime(2026, 12, 25),
            end_date=datetime(2026, 12, 25),
            bobot_prioritas=10,
            status="Draft",
        )
        self.services["events"].append(ev)
        self.services["ids"]["ev"] = 2

    def _clear_view(self):
        if self.current_view is not None:
            self.current_view.destroy()
            self.current_view = None

    def show_auth(self):
        self._clear_view()
        self.current_view = AuthView(
            self,
            auth_service=self.auth_service,
            on_login_success=self.show_dashboard,
        )
        self.current_view.pack(fill="both", expand=True)

    def show_dashboard(self, user):
        self._clear_view()
        self.current_view = DashboardView(
            self,
            current_user=user,
            on_logout=self.show_auth,
            services=self.services,
        )
        self.current_view.pack(fill="both", expand=True)


def jalankan_gui():
    app = MainApp()
    app.mainloop()


if __name__ == "__main__":
    jalankan_gui()
