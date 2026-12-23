"""
Aplikasi Utama: Home Workout - Latihan Rumahan
Menggunakan CustomTkinter (Dark Mode Modern), Animasi Canvas, & MySQL.
"""

from datetime import date
from tkinter import messagebox
import customtkinter as ctk

from config.database import init_database
from models.user import User
from repositories.user_repo import UserRepository
from repositories.workout_repo import WorkoutRepository
from .auth_view import AuthFrame
from .animations import load_asset_image
from .workout_preview import WorkoutDetailWindow


ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class HomeWorkoutApp(ctk.CTk):
    """Main Window Aplikasi Home Workout - Latihan Rumahan."""

    def __init__(self):
        super().__init__()
        self.title("Home Workout - Latihan Rumahan (PBO & MySQL)")
        self.geometry("1060x740")
        self.minsize(940, 660)
        self.configure(fg_color="#0B1120")

        self.current_user: User = None
        self.user_repo = UserRepository()
        self.workout_repo = WorkoutRepository()
        self._banner_cache = {}

        if not init_database():
            messagebox.showerror(
                "Koneksi Database Gagal",
                "Tidak dapat terhubung ke MySQL Server.\n"
                "Pastikan Laragon / XAMPP (MySQL) sudah dijalankan pada port 3306."
            )

        self._show_auth_screen()

    def _clear_window(self):
        for widget in self.winfo_children():
            widget.destroy()

    def _show_auth_screen(self):
        self._clear_window()
        self.current_user = None
        auth = AuthFrame(self, on_login_success=self._on_login_success)
        auth.pack(fill="both", expand=True)

    def _on_login_success(self, user: User):
        self.current_user = user
        self._show_main_dashboard()

    def _show_main_dashboard(self):
        self._clear_window()

        # Top Bar
        topbar = ctk.CTkFrame(self, fg_color="#162032", height=64, corner_radius=0)
        topbar.pack(fill="x", side="top")
        topbar.pack_propagate(False)

        ctk.CTkLabel(
            topbar,
            text="💪 LATIHAN RUMAHAN",
            font=ctk.CTkFont(family="Trebuchet MS", size=19, weight="bold"),
            text_color="#38BDF8"
        ).pack(side="left", padx=24)

        bmi_val = self.current_user.calculate_bmi()
        bmi_cat, bmi_col = self.current_user.get_bmi_category()
        gender_icon = "👨" if self.current_user.gender == "Laki-laki" else "👩"

        user_badge = ctk.CTkFrame(topbar, fg_color="#0F172A", corner_radius=12, border_width=1, border_color="#26354D")
        user_badge.pack(side="right", padx=20, pady=12)
        ctk.CTkLabel(
            user_badge,
            text=f"{gender_icon} {self.current_user.full_name}  |  BMI: {bmi_val} ({bmi_cat})",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=bmi_col
        ).pack(padx=14, pady=6)

        # Tabview Utama
        self.tabview = ctk.CTkTabview(
            self,
            fg_color="#0B1120",
            segmented_button_fg_color="#162032",
            segmented_button_selected_color="#2563EB",
            segmented_button_unselected_color="#162032",
            segmented_button_selected_hover_color="#1D4ED8"
        )
        self.tabview.pack(fill="both", expand=True, padx=18, pady=(8, 16))

        self.tab_latihan = self.tabview.add("🏋️ Latihan")
        self.tab_jadwal = self.tabview.add("📅 Jadwal Latihan")
        self.tab_laporan = self.tabview.add("📊 Laporan & BMI")
        self.tab_info = self.tabview.add("ℹ️ Informasi & Profil")

        self._build_latihan_tab()
        self._build_jadwal_tab()
        self._build_laporan_tab()
        self._build_info_tab()

    # =========================================================================
    # TAB 1: LATIHAN (BERANDA)
    # =========================================================================
    def _build_latihan_tab(self):
        scroll = ctk.CTkScrollableFrame(self.tab_latihan, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=6, pady=6)

        today_str = date.today().strftime("%d %B %Y")
        ctk.CTkLabel(
            scroll,
            text=f"HARI INI • {today_str}",
            font=ctk.CTkFont(family="Trebuchet MS", size=13, weight="bold"),
            text_color="#94A3B8"
        ).pack(anchor="w", padx=10, pady=(6, 6))

        stats_card = ctk.CTkFrame(scroll, fg_color="#162032", corner_radius=16, border_width=1, border_color="#26354D")
        stats_card.pack(fill="x", padx=10, pady=(0, 18))

        stats = self.workout_repo.get_today_stats(self.current_user.id)
        mins, secs = divmod(stats["duration_seconds"], 60)

        self._create_today_metric(stats_card, "SELESAI", f"{stats['exercises_completed']}", "Gerakan Selesai", "#38BDF8", 0)
        self._create_today_metric(stats_card, "TERBAKAR", f"{stats['calories_burned']:.1f}", "Kkal (Kilokalori)", "#F59E0B", 1)
        self._create_today_metric(stats_card, "WAKTU", f"{mins:02d}:{secs:02d}", "MM:SS (Menit:Detik)", "#10B981", 2)

        ctk.CTkLabel(
            scroll,
            text="PROGRAM LATIHAN RUMAHAN (Klik untuk melihat gerakan & animasi)",
            font=ctk.CTkFont(family="Trebuchet MS", size=14, weight="bold"),
            text_color="#F8FAFC"
        ).pack(anchor="w", padx=10, pady=(4, 10))

        categories = self.workout_repo.get_all()
        for cat in categories:
            self._create_category_card(scroll, cat)

    def _create_today_metric(self, parent, title, value, unit, color, col_idx):
        box = ctk.CTkFrame(parent, fg_color="transparent")
        box.grid(row=0, column=col_idx, padx=20, pady=16, sticky="nsew")
        parent.grid_columnconfigure(col_idx, weight=1)

        ctk.CTkLabel(box, text=title, font=ctk.CTkFont(size=11, weight="bold"), text_color="#94A3B8").pack()
        ctk.CTkLabel(box, text=value, font=ctk.CTkFont(family="Trebuchet MS", size=28, weight="bold"), text_color=color).pack(pady=(2, 0))
        ctk.CTkLabel(box, text=unit, font=ctk.CTkFont(size=11), text_color="#64748B").pack()

    def _create_category_card(self, parent, cat):
        card = ctk.CTkFrame(parent, fg_color="#162032", corner_radius=16, border_width=1, border_color="#26354D")
        card.pack(fill="x", padx=10, pady=8)

        if cat.code not in self._banner_cache:
            self._banner_cache[cat.code] = load_asset_image(f"banner_{cat.code}.jpg", 220, 124, cat.accent_color)

        banner_lbl = ctk.CTkLabel(card, text="", image=self._banner_cache[cat.code])
        banner_lbl.pack(side="left", padx=12, pady=12)

        info = ctk.CTkFrame(card, fg_color="transparent")
        info.pack(side="left", fill="both", expand=True, padx=10, pady=12)

        ctk.CTkLabel(
            info,
            text=cat.name.upper(),
            font=ctk.CTkFont(family="Trebuchet MS", size=16, weight="bold"),
            text_color="#F8FAFC"
        ).pack(anchor="w")

        ctk.CTkLabel(
            info,
            text=cat.description,
            font=ctk.CTkFont(size=12),
            text_color="#94A3B8",
            wraplength=420,
            justify="left"
        ).pack(anchor="w", pady=(4, 8))

        meta_text = f"⚡ {cat.difficulty}   •   ⏱ {cat.duration_minutes} Menit   •   🔥 ~{cat.estimated_calories} Kkal"
        ctk.CTkLabel(info, text=meta_text, font=ctk.CTkFont(size=12, weight="bold"), text_color=cat.accent_color).pack(anchor="w")

        ctk.CTkButton(
            card,
            text="LIHAT & MULAI ▶",
            width=145,
            height=42,
            corner_radius=10,
            fg_color=cat.accent_color,
            hover_color="#1D4ED8",
            font=ctk.CTkFont(family="Trebuchet MS", size=13, weight="bold"),
            command=lambda c=cat: self._open_workout_detail(c)
        ).pack(side="right", padx=18)

    def _open_workout_detail(self, category):
        WorkoutDetailWindow(self, self.current_user, category, on_complete_callback=self._refresh_after_workout)

    def _refresh_after_workout(self):
        self._show_main_dashboard()

    # =========================================================================
    # TAB 2: JADWAL LATIHAN MINGGUAN
    # =========================================================================
    def _build_jadwal_tab(self):
        scroll = ctk.CTkScrollableFrame(self.tab_jadwal, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=6, pady=6)

        ctk.CTkLabel(
            scroll,
            text="📅 JADWAL PROGRAM LATIHAN MINGGUAN",
            font=ctk.CTkFont(family="Trebuchet MS", size=16, weight="bold"),
            text_color="#38BDF8"
        ).pack(anchor="w", padx=10, pady=(8, 4))

        ctk.CTkLabel(
            scroll,
            text=f"Rekomendasi jadwal berdasarkan target Anda: {self.current_user.goal}",
            font=ctk.CTkFont(size=12),
            text_color="#94A3B8"
        ).pack(anchor="w", padx=10, pady=(0, 12))

        categories = {c.code: c for c in self.workout_repo.get_all()}
        weekly_plan = [
            ("Senin", "full_body", "Mulai minggu dengan melatih seluruh otot tubuh."),
            ("Selasa", "abs", "Fokus pembentukan otot perut & inti tubuh."),
            ("Rabu", "chest_arms", "Latihan kekuatan otot dada, bahu, dan lengan."),
            ("Kamis", None, "Hari Istirahat (Pemulihan otot & peregangan ringan)."),
            ("Jumat", "legs", "Melatih kekuatan otot paha, betis, dan pinggul."),
            ("Sabtu", "lose_fat", "Kardio intensitas tinggi untuk membakar lemak maksimal."),
            ("Minggu", None, "Hari Istirahat & relaksasi tubuh."),
        ]

        for day_name, cat_code, note in weekly_plan:
            card = ctk.CTkFrame(scroll, fg_color="#162032", corner_radius=14, border_width=1, border_color="#26354D")
            card.pack(fill="x", padx=10, pady=5)

            left = ctk.CTkFrame(card, fg_color="transparent")
            left.pack(side="left", padx=16, pady=12, fill="x", expand=True)

            if cat_code and cat_code in categories:
                cat = categories[cat_code]
                ctk.CTkLabel(left, text=f"{day_name}  •  {cat.name}", font=ctk.CTkFont(size=14, weight="bold"), text_color="#F8FAFC").pack(anchor="w")
                ctk.CTkLabel(left, text=note, font=ctk.CTkFont(size=12), text_color="#94A3B8").pack(anchor="w")

                ctk.CTkButton(
                    card,
                    text="Mulai ▶",
                    width=95,
                    height=34,
                    corner_radius=8,
                    fg_color=cat.accent_color,
                    command=lambda c=cat: self._open_workout_detail(c)
                ).pack(side="right", padx=16)
            else:
                ctk.CTkLabel(left, text=f"{day_name}  •  Hari Istirahat 🛌", font=ctk.CTkFont(size=14, weight="bold"), text_color="#10B981").pack(anchor="w")
                ctk.CTkLabel(left, text=note, font=ctk.CTkFont(size=12), text_color="#64748B").pack(anchor="w")

    # =========================================================================
    # TAB 3: LAPORAN & BMI
    # =========================================================================
    def _build_laporan_tab(self):
        scroll = ctk.CTkScrollableFrame(self.tab_laporan, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=6, pady=6)

        bmi_card = ctk.CTkFrame(scroll, fg_color="#162032", corner_radius=16, border_width=1, border_color="#26354D")
        bmi_card.pack(fill="x", padx=10, pady=10)

        bmi = self.current_user.calculate_bmi()
        bmi_cat, bmi_col = self.current_user.get_bmi_category()
        bmr = self.current_user.calculate_daily_bmr()

        ctk.CTkLabel(bmi_card, text="INDEKS MASSA TUBUH (BMI) & METABOLISME", font=ctk.CTkFont(size=14, weight="bold"), text_color="#94A3B8").pack(anchor="w", padx=20, pady=(16, 4))
        ctk.CTkLabel(
            bmi_card,
            text="BMI adalah ukuran standar untuk menilai apakah berat badan Anda sudah ideal dibandingkan tinggi badan Anda.",
            font=ctk.CTkFont(size=11),
            text_color="#64748B"
        ).pack(anchor="w", padx=20, pady=(0, 10))

        row = ctk.CTkFrame(bmi_card, fg_color="transparent")
        row.pack(fill="x", padx=20, pady=(0, 16))

        ctk.CTkLabel(row, text=f"{bmi}", font=ctk.CTkFont(family="Trebuchet MS", size=42, weight="bold"), text_color=bmi_col).pack(side="left")
        ctk.CTkLabel(row, text=f"  {bmi_cat}\n  Berat: {self.current_user.weight_kg} kg | Tinggi: {self.current_user.height_cm} cm", font=ctk.CTkFont(size=13), text_color="#CBD5E1", justify="left").pack(side="left", padx=12)

        ctk.CTkLabel(row, text=f"Kebutuhan Kalori Harian (BMR)\n{bmr} Kkal / hari", font=ctk.CTkFont(size=13, weight="bold"), text_color="#38BDF8", justify="right").pack(side="right")

        tot = self.workout_repo.get_total_stats(self.current_user.id)
        tot_card = ctk.CTkFrame(scroll, fg_color="#162032", corner_radius=16, border_width=1, border_color="#26354D")
        tot_card.pack(fill="x", padx=10, pady=8)
        ctk.CTkLabel(
            tot_card,
            text=f"🏆 Total Sesi: {tot['total_sessions']}   |   Total Gerakan: {tot['exercises_completed']}   |   Total Kalori: {tot['calories_burned']:.1f} Kkal",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#F8FAFC"
        ).pack(pady=16)

        ctk.CTkLabel(scroll, text="RIWAYAT LATIHAN TERBARU", font=ctk.CTkFont(size=14, weight="bold"), text_color="#F8FAFC").pack(anchor="w", padx=10, pady=(12, 6))

        logs = self.workout_repo.get_user_logs(self.current_user.id)
        if not logs:
            ctk.CTkLabel(scroll, text="Belum ada riwayat latihan. Ayo mulai latihan pertama Anda!", font=ctk.CTkFont(size=12), text_color="#64748B").pack(pady=20)
        else:
            for lg in logs:
                item = ctk.CTkFrame(scroll, fg_color="#162032", corner_radius=12)
                item.pack(fill="x", padx=10, pady=4)
                ctk.CTkLabel(item, text=f"📅 {lg.workout_date}  •  {lg.category_name}", font=ctk.CTkFont(size=13, weight="bold")).pack(side="left", padx=16, pady=12)
                ctk.CTkLabel(item, text=f"🔥 {lg.calories_burned:.1f} Kkal  |  ⏱ {lg.duration_seconds} dtk", font=ctk.CTkFont(size=12), text_color="#38BDF8").pack(side="right", padx=16)

    # =========================================================================
    # TAB 4: INFORMASI & PROFIL
    # =========================================================================
    def _build_info_tab(self):
        scroll = ctk.CTkScrollableFrame(self.tab_info, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=6, pady=6)

        # Kamus Istilah Kebugaran
        guide_card = ctk.CTkFrame(scroll, fg_color="#162032", corner_radius=16, border_width=1, border_color="#26354D")
        guide_card.pack(fill="x", padx=10, pady=(10, 6))
        ctk.CTkLabel(guide_card, text="📖 PANDUAN ISTILAH KEBUGARAN", font=ctk.CTkFont(size=15, weight="bold"), text_color="#38BDF8").pack(anchor="w", padx=20, pady=(14, 6))
        guide_text = (
            "• Kkal (Kilokalori): Satuan energi yang dibakar tubuh Anda selama berolahraga.\n"
            "• MM:SS (Menit : Detik): Format penunjuk durasi waktu latihan Anda.\n"
            "• BMI (Body Mass Index): Indeks Massa Tubuh untuk mengetahui apakah berat badan ideal."
        )
        ctk.CTkLabel(guide_card, text=guide_text, font=ctk.CTkFont(size=12), text_color="#CBD5E1", justify="left").pack(anchor="w", padx=20, pady=(0, 14))

        # Form Edit Profil Fisik
        prof_card = ctk.CTkFrame(scroll, fg_color="#162032", corner_radius=16, border_width=1, border_color="#26354D")
        prof_card.pack(fill="x", padx=10, pady=10)

        ctk.CTkLabel(prof_card, text="⚙️ PENGATURAN PROFIL & DATA FISIK", font=ctk.CTkFont(size=15, weight="bold"), text_color="#38BDF8").pack(anchor="w", padx=20, pady=(16, 10))

        form = ctk.CTkFrame(prof_card, fg_color="transparent")
        form.pack(fill="x", padx=20, pady=6)

        ctk.CTkLabel(form, text="Nama Lengkap:").grid(row=0, column=0, sticky="w", pady=6)
        ent_name = ctk.CTkEntry(form, width=260)
        ent_name.insert(0, self.current_user.full_name)
        ent_name.grid(row=0, column=1, padx=12, pady=6)

        ctk.CTkLabel(form, text="Berat Badan (kg):").grid(row=1, column=0, sticky="w", pady=6)
        ent_weight = ctk.CTkEntry(form, width=260)
        ent_weight.insert(0, str(self.current_user.weight_kg))
        ent_weight.grid(row=1, column=1, padx=12, pady=6)

        ctk.CTkLabel(form, text="Tinggi Badan (cm):").grid(row=2, column=0, sticky="w", pady=6)
        ent_height = ctk.CTkEntry(form, width=260)
        ent_height.insert(0, str(self.current_user.height_cm))
        ent_height.grid(row=2, column=1, padx=12, pady=6)

        ctk.CTkLabel(form, text="Umur (tahun):").grid(row=3, column=0, sticky="w", pady=6)
        ent_age = ctk.CTkEntry(form, width=260)
        ent_age.insert(0, str(self.current_user.age))
        ent_age.grid(row=3, column=1, padx=12, pady=6)

        def save_profile():
            try:
                self.current_user.full_name = ent_name.get().strip()
                self.current_user.weight_kg = float(ent_weight.get().strip())
                self.current_user.height_cm = float(ent_height.get().strip())
                self.current_user.age = int(ent_age.get().strip())
                self.user_repo.update_profile(self.current_user)
                messagebox.showinfo("Sukses", "Profil fisik berhasil diperbarui!")
                self._show_main_dashboard()
            except ValueError as ve:
                messagebox.showerror("Validasi Gagal", str(ve))
            except Exception as e:
                messagebox.showerror("Error", str(e))

        ctk.CTkButton(prof_card, text="💾 SIMPAN PERUBAHAN", fg_color="#10B981", hover_color="#059669", command=save_profile).pack(anchor="w", padx=20, pady=(10, 18))

        ctk.CTkButton(
            scroll,
            text="🚪 KELUAR DARI AKUN",
            fg_color="#DC2626",
            hover_color="#B91C1C",
            height=42,
            corner_radius=10,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._show_auth_screen
        ).pack(fill="x", padx=10, pady=14)


def launch_app():
    app = HomeWorkoutApp()
    app.mainloop()
