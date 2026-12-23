"""
Modul Jendela Detail Program Latihan
Menampilkan daftar gerakan, animasi bergerak, posisi tubuh, dan panduan langkah demi langkah
sebelum pengguna memulai sesi latihan.
"""

import customtkinter as ctk
from models.user import User
from models.workout import WorkoutCategory
from repositories.workout_repo import WorkoutRepository
from .animations import ExerciseAnimator, load_asset_image
from .workout_player import WorkoutPlayerWindow


class WorkoutDetailWindow(ctk.CTkToplevel):
    """Jendela pratinjau program latihan beserta animasi setiap gerakan."""

    def __init__(self, master, user: User, category: WorkoutCategory, on_complete_callback):
        super().__init__(master)
        self.user = user
        self.category = category
        self.on_complete_callback = on_complete_callback
        self.workout_repo = WorkoutRepository()
        self.exercises = self.workout_repo.get_exercises_by_category(category.id)
        self._animators = []

        self.title(f"Detail Program: {category.name}")
        self.geometry("720x660")
        self.resizable(False, False)
        self.configure(fg_color="#0B1120")
        self.transient(master)
        self.grab_set()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        self._build_ui()

    def _build_ui(self):
        # Header Program dengan Banner Visual
        header = ctk.CTkFrame(self, fg_color="#162032", corner_radius=0)
        header.pack(fill="x")

        banner_img = load_asset_image(f"banner_{self.category.code}.jpg", 180, 100, self.category.accent_color)
        banner_lbl = ctk.CTkLabel(header, text="", image=banner_img)
        banner_lbl.pack(side="left", padx=(20, 12), pady=14)

        h_info = ctk.CTkFrame(header, fg_color="transparent")
        h_info.pack(side="left", fill="both", expand=True, padx=(0, 20), pady=14)

        ctk.CTkLabel(
            h_info,
            text=f"🔥 {self.category.name.upper()}",
            font=ctk.CTkFont(family="Trebuchet MS", size=19, weight="bold"),
            text_color=self.category.accent_color
        ).pack(anchor="w")

        ctk.CTkLabel(
            h_info,
            text=self.category.description,
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color="#CBD5E1",
            wraplength=460,
            justify="left"
        ).pack(anchor="w", pady=(4, 6))

        meta = f"⚡ {self.category.difficulty}  •  ⏱ {self.category.duration_minutes} Menit  •  🔥 ~{self.category.estimated_calories} Kkal  •  📋 {len(self.exercises)} Gerakan"
        ctk.CTkLabel(
            h_info,
            text=meta,
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#94A3B8"
        ).pack(anchor="w")

        # Tips Persiapan
        tips_bar = ctk.CTkFrame(self, fg_color="#1E293B", corner_radius=10)
        tips_bar.pack(fill="x", padx=20, pady=(10, 2))
        ctk.CTkLabel(
            tips_bar,
            text="💡 Tips: Siapkan matras atau ruang gerak 2x2 meter, dan siapkan air minum di dekat Anda.",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#38BDF8"
        ).pack(padx=14, pady=8)

        # Footer Tombol Mulai (harus di-pack sebelum scroll agar tidak tertutup)
        footer = ctk.CTkFrame(self, fg_color="#162032", corner_radius=0, height=70)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)

        ctk.CTkButton(
            footer,
            text="MULAI SESI LATIHAN SEKARANG  ▶",
            height=44,
            corner_radius=12,
            fg_color=self.category.accent_color,
            hover_color="#1D4ED8",
            font=ctk.CTkFont(family="Trebuchet MS", size=14, weight="bold"),
            command=self._start_session
        ).pack(fill="x", padx=24, pady=13)

        # Daftar Gerakan + Animasi
        scroll = ctk.CTkScrollableFrame(self, fg_color="#0B1120")
        scroll.pack(fill="both", expand=True, padx=16, pady=10)

        for idx, ex in enumerate(self.exercises, start=1):
            card = ctk.CTkFrame(scroll, fg_color="#162032", corner_radius=16, border_width=1, border_color="#26354D")
            card.pack(fill="x", pady=6, padx=4)

            # Animasi mini di sebelah kiri
            anim = ExerciseAnimator(card, width=150, height=115, bg="#0F172A")
            anim.pack(side="left", padx=12, pady=12)
            anim.set_exercise(ex.animation_type, self.category.accent_color)
            anim.start()
            self._animators.append(anim)

            # Detail & Petunjuk Posisi di kanan
            info = ctk.CTkFrame(card, fg_color="transparent")
            info.pack(side="left", fill="both", expand=True, padx=(4, 14), pady=12)

            ctk.CTkLabel(
                info,
                text=f"{idx}. {ex.name}  ({ex.duration_sec} Detik)",
                font=ctk.CTkFont(family="Trebuchet MS", size=15, weight="bold"),
                text_color="#F8FAFC"
            ).pack(anchor="w")

            ctk.CTkLabel(
                info,
                text=f"🎯 Target Otot: {ex.muscle_group}   •   🔥 ~{ex.estimate_calories():.1f} Kkal",
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=self.category.accent_color
            ).pack(anchor="w", pady=(2, 4))

            ctk.CTkLabel(
                info,
                text=f"📌 Cara & Posisi: {ex.instructions}",
                font=ctk.CTkFont(size=12),
                text_color="#CBD5E1",
                wraplength=460,
                justify="left"
            ).pack(anchor="w")

        self.update_idletasks()

    def _stop_all_animations(self):
        for anim in self._animators:
            anim.stop()

    def _start_session(self):
        self._stop_all_animations()
        master_ref = self.master
        self.destroy()
        WorkoutPlayerWindow(master_ref, self.user, self.category, self.on_complete_callback)

    def _on_close(self):
        self._stop_all_animations()
        self.destroy()
