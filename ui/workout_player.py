"""
Modul Pemutar Latihan Interaktif (Workout Player dengan Animasi & Timer)
"""

from datetime import date
from tkinter import messagebox
import customtkinter as ctk
from models.user import User
from models.workout import WorkoutCategory, WorkoutLog
from repositories.workout_repo import WorkoutRepository
from .animations import ExerciseAnimator


class WorkoutPlayerWindow(ctk.CTkToplevel):
    """Jendela interaktif untuk menjalankan sesi latihan dengan animasi dan timer."""

    def __init__(self, master, user: User, category: WorkoutCategory, on_complete_callback):
        super().__init__(master)
        self.user = user
        self.category = category
        self.on_complete_callback = on_complete_callback
        self.workout_repo = WorkoutRepository()

        self.exercises = self.workout_repo.get_exercises_by_category(category.id)
        self.current_idx = 0
        self.time_left = 0
        self.is_paused = False
        self.is_preparing = False
        self.is_resting = False
        self.prep_seconds = 10
        self.rest_seconds = 30
        self.timer_id = None

        self.total_seconds_done = 0
        self.total_calories_burned = 0.0
        self.exercises_completed = 0

        self.title(f"Sesi Latihan: {category.name}")
        self.geometry("620x640")
        self.resizable(False, False)
        self.configure(fg_color="#0F172A")
        self.transient(master)
        self.grab_set()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

        self._build_ui()
        if self.exercises:
            self._start_preparation()
        else:
            messagebox.showinfo("Info", "Belum ada gerakan pada kategori ini.", parent=self)
            self.destroy()

    def _build_ui(self):
        # Header
        header = ctk.CTkFrame(self, fg_color="#1E293B", corner_radius=0, height=60)
        header.pack(fill="x")
        ctk.CTkLabel(
            header,
            text=f"🔥 {self.category.name}",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#F8FAFC"
        ).pack(side="left", padx=20, pady=14)

        self.lbl_progress = ctk.CTkLabel(
            header,
            text="Gerakan 1 / 1",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=self.category.accent_color
        )
        self.lbl_progress.pack(side="right", padx=20)

        # Progress bar
        self.progress_bar = ctk.CTkProgressBar(self, height=8, progress_color=self.category.accent_color)
        self.progress_bar.pack(fill="x", padx=24, pady=(16, 8))
        self.progress_bar.set(0)

        # Canvas Animasi
        anim_card = ctk.CTkFrame(self, fg_color="#1E293B", corner_radius=16)
        anim_card.pack(padx=24, pady=10, fill="x")

        self.animator = ExerciseAnimator(anim_card, width=360, height=220, bg="#1E293B")
        self.animator.pack(pady=10)

        # Nama Gerakan & Otot
        self.lbl_ex_name = ctk.CTkLabel(self, text="Jumping Jacks", font=ctk.CTkFont(size=22, weight="bold"), text_color="#F8FAFC")
        self.lbl_ex_name.pack(pady=(8, 2))

        self.lbl_muscle = ctk.CTkLabel(self, text="Target: Seluruh Tubuh", font=ctk.CTkFont(size=13), text_color="#94A3B8")
        self.lbl_muscle.pack()

        # Instruksi
        self.lbl_instr = ctk.CTkLabel(
            self,
            text="",
            font=ctk.CTkFont(size=12),
            text_color="#CBD5E1",
            wraplength=520,
            justify="center"
        )
        self.lbl_instr.pack(pady=(8, 12), padx=24)

        # Timer & Live Kalori
        stats_row = ctk.CTkFrame(self, fg_color="transparent")
        stats_row.pack(pady=4)

        self.lbl_timer = ctk.CTkLabel(
            stats_row,
            text="00:30",
            font=ctk.CTkFont(family="Trebuchet MS", size=44, weight="bold"),
            text_color="#38BDF8"
        )
        self.lbl_timer.pack(side="left", padx=20)

        self.lbl_live_cal = ctk.CTkLabel(
            stats_row,
            text="🔥 0.0 Kkal",
            font=ctk.CTkFont(family="Trebuchet MS", size=18, weight="bold"),
            text_color="#F59E0B"
        )
        self.lbl_live_cal.pack(side="left", padx=20)

        self.lbl_next_ex = ctk.CTkLabel(
            self,
            text="Berikutnya: -",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#94A3B8"
        )
        self.lbl_next_ex.pack(pady=(2, 6))

        # Tombol Kontrol
        ctrl_frame = ctk.CTkFrame(self, fg_color="transparent")
        ctrl_frame.pack(pady=16)

        self.btn_pause = ctk.CTkButton(
            ctrl_frame,
            text="⏸ Jeda",
            width=140,
            height=42,
            corner_radius=10,
            fg_color="#F59E0B",
            hover_color="#D97706",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._toggle_pause
        )
        self.btn_pause.pack(side="left", padx=8)

        self.btn_skip = ctk.CTkButton(
            ctrl_frame,
            text="⏭ Lewati Gerakan",
            width=160,
            height=42,
            corner_radius=10,
            fg_color="#334155",
            hover_color="#475569",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._next_exercise
        )
        self.btn_skip.pack(side="left", padx=8)

    def _load_exercise(self, idx: int):
        if idx >= len(self.exercises):
            self._finish_workout()
            return

        self.current_idx = idx
        self.is_preparing = False
        self.is_resting = False
        ex = self.exercises[idx]
        self.time_left = ex.duration_sec
        self.is_paused = False
        self.btn_pause.configure(text="⏸ Jeda")

        self.lbl_progress.configure(text=f"Gerakan {idx + 1} / {len(self.exercises)}")
        self.progress_bar.set(idx / len(self.exercises))
        self.lbl_ex_name.configure(text=ex.name)
        self.lbl_muscle.configure(text=f"Target Otot: {ex.muscle_group}")
        self.lbl_instr.configure(text=ex.instructions)

        self.animator.set_exercise(ex.animation_type, self.category.accent_color)
        self.animator.start()

        if idx + 1 < len(self.exercises):
            next_ex = self.exercises[idx + 1]
            self.lbl_next_ex.configure(text=f"⏭ Gerakan Berikutnya: {next_ex.name} ({next_ex.duration_sec} dtk)")
        else:
            self.lbl_next_ex.configure(text="🏁 Ini adalah gerakan terakhir! Ayo selesaikan!")

        self._update_timer_display()
        self._tick()

    def _tick(self):
        if self.timer_id:
            self.after_cancel(self.timer_id)

        if not self.is_paused:
            if self.time_left > 0:
                self.time_left -= 1
                if not self.is_resting and not self.is_preparing:
                    self.total_seconds_done += 1
                    ex = self.exercises[self.current_idx]
                    self.total_calories_burned += (ex.calories_per_min / 60.0)
                self._update_timer_display()
                self.timer_id = self.after(1000, self._tick)
            else:
                if self.is_preparing:
                    self._load_exercise(0)
                elif self.is_resting:
                    self._load_exercise(self.current_idx + 1)
                else:
                    self.exercises_completed += 1
                    if self.current_idx + 1 < len(self.exercises):
                        self._start_rest()
                    else:
                        self._finish_workout()
        else:
            self.timer_id = self.after(500, self._tick)

    def _start_preparation(self):
        """Waktu persiapan sebelum memulai gerakan pertama agar pengguna siap pada posisi."""
        self.is_preparing = True
        self.is_resting = False
        self.time_left = self.prep_seconds
        first_ex = self.exercises[0]

        self.lbl_progress.configure(text=f"Persiapan • {len(self.exercises)} Gerakan")
        self.progress_bar.set(0)
        self.lbl_ex_name.configure(text=f"🏁 BERSIAP: {first_ex.name}")
        self.lbl_muscle.configure(text=f"Target Otot: {first_ex.muscle_group}")
        self.lbl_instr.configure(text=f"Ambil posisi: {first_ex.instructions}")
        self.lbl_next_ex.configure(text=f"⏱ Latihan dimulai dalam {self.prep_seconds} detik...")

        self.animator.set_exercise(first_ex.animation_type, self.category.accent_color)
        self.animator.start()
        self._update_timer_display()
        self._tick()

    def _start_rest(self):
        """Memulai jeda istirahat (Rest) sebelum gerakan selanjutnya."""
        self.is_resting = True
        self.time_left = self.rest_seconds
        self.animator.stop()
        next_ex = self.exercises[self.current_idx + 1]

        self.lbl_ex_name.configure(text="😮‍💨 WAKTU ISTIRAHAT (REST)")
        self.lbl_muscle.configure(text="Atur napas & siapkan posisi tubuh Anda")
        self.lbl_instr.configure(text=f"Bersiap untuk gerakan berikutnya: {next_ex.name} ({next_ex.duration_sec} detik)")
        self.lbl_next_ex.configure(text=f"⏭ Berikutnya: {next_ex.name}")
        self._update_timer_display()
        self._tick()

    def _update_timer_display(self):
        mins, secs = divmod(self.time_left, 60)
        self.lbl_timer.configure(text=f"{mins:02d}:{secs:02d}")
        self.lbl_live_cal.configure(text=f"🔥 {self.total_calories_burned:.1f} Kkal")

    def _toggle_pause(self):
        self.is_paused = not self.is_paused
        if self.is_paused:
            self.btn_pause.configure(text="▶ Lanjutkan", fg_color="#10B981", hover_color="#059669")
            self.animator.stop()
        else:
            self.btn_pause.configure(text="⏸ Jeda", fg_color="#F59E0B", hover_color="#D97706")
            self.animator.start()

    def _next_exercise(self):
        if self.timer_id:
            self.after_cancel(self.timer_id)
            self.timer_id = None
        self.animator.stop()
        if self.is_preparing:
            self._load_exercise(0)
        elif self.is_resting:
            self._load_exercise(self.current_idx + 1)
        elif self.current_idx + 1 < len(self.exercises):
            self._start_rest()
        else:
            self._finish_workout()

    def _finish_workout(self):
        self.animator.stop()
        self.progress_bar.set(1.0)
        if self.total_seconds_done > 0:
            log = WorkoutLog(
                user_id=self.user.id,
                category_id=self.category.id,
                duration_seconds=self.total_seconds_done,
                calories_burned=round(self.total_calories_burned, 2),
                exercises_completed=max(1, self.exercises_completed),
                workout_date=date.today()
            )
            self.workout_repo.save_log(log)
            messagebox.showinfo(
                "Latihan Selesai! 🎉",
                f"Kerja bagus, {self.user.full_name}!\n\n"
                f"Program: {self.category.name}\n"
                f"Durasi: {self.total_seconds_done} detik\n"
                f"Kalori Terbakar: {self.total_calories_burned:.1f} kkal",
                parent=self
            )
            self.on_complete_callback()
        self.destroy()

    def _on_close(self):
        if self.timer_id:
            self.after_cancel(self.timer_id)
        self.animator.stop()
        self.destroy()
