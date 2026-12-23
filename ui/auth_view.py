"""
Modul Antarmuka Masuk & Buat Akun (Login & Register)
Dilengkapi fitur Lihat Kata Sandi, Pilihan Karakter Cowok/Cewek, dan tipografi modern.
"""

from tkinter import messagebox
import customtkinter as ctk
from models.user import User
from repositories.user_repo import UserRepository
from .animations import load_asset_image


class AuthFrame(ctk.CTkFrame):
    """Halaman Masuk dan Pendaftaran Akun Pengguna."""

    def __init__(self, master, on_login_success):
        super().__init__(master, fg_color="#0B1120")
        self.on_login_success = on_login_success
        self.user_repo = UserRepository()

        self._show_login_pw = False
        self._show_reg_pw = False
        self._selected_gender = "Laki-laki"

        self._build_ui()

    def _build_ui(self):
        self.card = ctk.CTkFrame(
            self,
            fg_color="#162032",
            corner_radius=24,
            border_width=1,
            border_color="#26354D",
            width=490
        )
        self.card.place(relx=0.5, rely=0.5, anchor="center")

        # Logo & Judul Modern
        ctk.CTkLabel(
            self.card,
            text="💪 LATIHAN RUMAHAN",
            font=ctk.CTkFont(family="Trebuchet MS", size=26, weight="bold"),
            text_color="#38BDF8"
        ).pack(pady=(26, 2), padx=32)

        ctk.CTkLabel(
            self.card,
            text="Aplikasi Kebugaran Pribadi • Python & MySQL",
            font=ctk.CTkFont(family="Segoe UI", size=12, weight="bold"),
            text_color="#94A3B8"
        ).pack(pady=(0, 14))

        self.tabview = ctk.CTkTabview(
            self.card,
            width=430,
            height=470,
            fg_color="#0F172A",
            corner_radius=16,
            segmented_button_fg_color="#1E293B",
            segmented_button_selected_color="#2563EB",
            segmented_button_unselected_color="#1E293B"
        )
        self.tabview.pack(padx=26, pady=(0, 22))

        self.tab_login = self.tabview.add("Masuk")
        self.tab_register = self.tabview.add("Buat Akun")

        self._build_login_tab()
        self._build_register_tab()

    def _build_login_tab(self):
        frame = self.tab_login

        ctk.CTkLabel(
            frame,
            text="Selamat Datang Kembali!",
            font=ctk.CTkFont(family="Trebuchet MS", size=18, weight="bold"),
            text_color="#F8FAFC"
        ).pack(pady=(28, 4))

        ctk.CTkLabel(
            frame,
            text="Masuk untuk melanjutkan program latihan Anda",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color="#94A3B8"
        ).pack(pady=(0, 24))

        self.login_user = ctk.CTkEntry(
            frame,
            placeholder_text="Username Anda",
            width=340,
            height=44,
            corner_radius=12,
            font=ctk.CTkFont(family="Segoe UI", size=13)
        )
        self.login_user.pack(pady=8)

        # Baris Kata Sandi + Tombol Lihat
        pw_frame = ctk.CTkFrame(frame, fg_color="transparent", width=340, height=44)
        pw_frame.pack(pady=8)
        pw_frame.pack_propagate(False)

        self.login_pass = ctk.CTkEntry(
            pw_frame,
            placeholder_text="Kata Sandi",
            show="•",
            width=288,
            height=44,
            corner_radius=12,
            font=ctk.CTkFont(family="Segoe UI", size=13)
        )
        self.login_pass.pack(side="left")
        self.login_pass.bind("<Return>", lambda e: self._handle_login())

        self.btn_eye_login = ctk.CTkButton(
            pw_frame,
            text="👁",
            width=44,
            height=44,
            corner_radius=12,
            fg_color="#1E293B",
            hover_color="#334155",
            font=ctk.CTkFont(size=15),
            command=self._toggle_login_pw
        )
        self.btn_eye_login.pack(side="right")

        ctk.CTkButton(
            frame,
            text="MASUK SEKARANG  ▶",
            width=340,
            height=46,
            corner_radius=12,
            font=ctk.CTkFont(family="Trebuchet MS", size=14, weight="bold"),
            fg_color="#2563EB",
            hover_color="#1D4ED8",
            command=self._handle_login
        ).pack(pady=(26, 10))

    def _toggle_login_pw(self):
        self._show_login_pw = not self._show_login_pw
        self.login_pass.configure(show="" if self._show_login_pw else "•")
        self.btn_eye_login.configure(fg_color="#2563EB" if self._show_login_pw else "#1E293B")

    def _build_register_tab(self):
        scroll = ctk.CTkScrollableFrame(self.tab_register, fg_color="transparent", width=390, height=400)
        scroll.pack(fill="both", expand=True, padx=4, pady=4)

        self.reg_name = ctk.CTkEntry(scroll, placeholder_text="Nama Lengkap", width=350, height=40, corner_radius=10)
        self.reg_name.pack(pady=5)

        self.reg_user = ctk.CTkEntry(scroll, placeholder_text="Username (min. 3 karakter)", width=350, height=40, corner_radius=10)
        self.reg_user.pack(pady=5)

        # Baris Kata Sandi Register + Tombol Lihat
        reg_pw_frame = ctk.CTkFrame(scroll, fg_color="transparent", width=350, height=40)
        reg_pw_frame.pack(pady=5)
        reg_pw_frame.pack_propagate(False)

        self.reg_pass = ctk.CTkEntry(reg_pw_frame, placeholder_text="Kata Sandi (min. 4 karakter)", show="•", width=300, height=40, corner_radius=10)
        self.reg_pass.pack(side="left")

        self.btn_eye_reg = ctk.CTkButton(
            reg_pw_frame,
            text="👁",
            width=42,
            height=40,
            corner_radius=10,
            fg_color="#1E293B",
            hover_color="#334155",
            font=ctk.CTkFont(size=14),
            command=self._toggle_reg_pw
        )
        self.btn_eye_reg.pack(side="right")

        # Baris Umur, Berat, Tinggi
        row_phys = ctk.CTkFrame(scroll, fg_color="transparent")
        row_phys.pack(fill="x", pady=6, padx=14)

        self.reg_age = ctk.CTkEntry(row_phys, placeholder_text="Umur (thn)", width=110, height=40, corner_radius=10)
        self.reg_age.pack(side="left", padx=(0, 6))

        self.reg_weight = ctk.CTkEntry(row_phys, placeholder_text="Berat (kg)", width=110, height=40, corner_radius=10)
        self.reg_weight.pack(side="left", padx=6)

        self.reg_height = ctk.CTkEntry(row_phys, placeholder_text="Tinggi (cm)", width=110, height=40, corner_radius=10)
        self.reg_height.pack(side="left", padx=(6, 0))

        # Pilihan Karakter Cowok / Cewek
        ctk.CTkLabel(scroll, text="Pilih Karakter Anda:", font=ctk.CTkFont(size=12, weight="bold"), text_color="#CBD5E1").pack(anchor="w", padx=16, pady=(6, 4))

        char_frame = ctk.CTkFrame(scroll, fg_color="transparent")
        char_frame.pack(fill="x", padx=16, pady=4)

        self._img_male = load_asset_image("avatar_male.jpg", 68, 68, "#2563EB")
        self._img_female = load_asset_image("avatar_female.jpg", 68, 68, "#DB2777")

        self.btn_male = ctk.CTkButton(
            char_frame,
            text="Cowok\n(Laki-laki)",
            image=self._img_male,
            compound="top",
            width=165,
            height=115,
            corner_radius=14,
            fg_color="#2563EB",
            border_width=2,
            border_color="#60A5FA",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=lambda: self._select_gender("Laki-laki")
        )
        self.btn_male.pack(side="left", padx=(0, 8))

        self.btn_female = ctk.CTkButton(
            char_frame,
            text="Cewek\n(Perempuan)",
            image=self._img_female,
            compound="top",
            width=165,
            height=115,
            corner_radius=14,
            fg_color="#1E293B",
            border_width=1,
            border_color="#334155",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=lambda: self._select_gender("Perempuan")
        )
        self.btn_female.pack(side="left", padx=(8, 0))

        # Target Latihan
        ctk.CTkLabel(scroll, text="Target Utama:", font=ctk.CTkFont(size=12, weight="bold"), text_color="#CBD5E1").pack(anchor="w", padx=16, pady=(8, 2))
        self.reg_goal = ctk.CTkComboBox(
            scroll,
            values=["Menjaga Kebugaran", "Menurunkan Berat Badan", "Membentuk Otot", "Meningkatkan Stamina"],
            width=350,
            height=38,
            state="readonly"
        )
        self.reg_goal.set("Menjaga Kebugaran")
        self.reg_goal.pack(pady=4)

        ctk.CTkButton(
            scroll,
            text="DAFTAR & MULAI LATIHAN 🚀",
            width=350,
            height=44,
            corner_radius=12,
            font=ctk.CTkFont(family="Trebuchet MS", size=13, weight="bold"),
            fg_color="#10B981",
            hover_color="#059669",
            command=self._handle_register
        ).pack(pady=(14, 8))

    def _toggle_reg_pw(self):
        self._show_reg_pw = not self._show_reg_pw
        self.reg_pass.configure(show="" if self._show_reg_pw else "•")
        self.btn_eye_reg.configure(fg_color="#2563EB" if self._show_reg_pw else "#1E293B")

    def _select_gender(self, gender: str):
        self._selected_gender = gender
        if gender == "Laki-laki":
            self.btn_male.configure(fg_color="#2563EB", border_color="#60A5FA", border_width=2)
            self.btn_female.configure(fg_color="#1E293B", border_color="#334155", border_width=1)
        else:
            self.btn_female.configure(fg_color="#DB2777", border_color="#F472B6", border_width=2)
            self.btn_male.configure(fg_color="#1E293B", border_color="#334155", border_width=1)

    def _handle_login(self):
        username = self.login_user.get().strip()
        password = self.login_pass.get().strip()
        if not username or not password:
            messagebox.showwarning("Peringatan", "Masukkan username dan kata sandi Anda.")
            return
        try:
            user = self.user_repo.authenticate(username, password)
            if user:
                self.on_login_success(user)
            else:
                messagebox.showerror("Gagal Masuk", "Username atau kata sandi salah.")
        except Exception as e:
            messagebox.showerror("Error Database", str(e))

    def _handle_register(self):
        try:
            name = self.reg_name.get().strip()
            username = self.reg_user.get().strip()
            password = self.reg_pass.get().strip()
            age = int(self.reg_age.get().strip())
            weight = float(self.reg_weight.get().strip())
            height = float(self.reg_height.get().strip())
            gender = self._selected_gender
            goal = self.reg_goal.get()

            pw_hash = User.hash_password(password)
            new_user = User(
                username=username,
                password_hash=pw_hash,
                full_name=name,
                age=age,
                weight_kg=weight,
                height_cm=height,
                gender=gender,
                goal=goal
            )
            saved_user = self.user_repo.register(new_user)
            messagebox.showinfo("Berhasil!", f"Akun '{saved_user.full_name}' berhasil dibuat!\nBMI Anda saat ini: {saved_user.calculate_bmi()}")
            self.on_login_success(saved_user)
        except ValueError as ve:
            messagebox.showerror("Validasi Gagal", str(ve))
        except Exception as e:
            messagebox.showerror("Error", f"Gagal mendaftarkan akun:\n{e}")
