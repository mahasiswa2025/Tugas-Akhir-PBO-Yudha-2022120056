"""
Modul Animasi Gerakan Latihan & Generator Gambar Banner Modern
Menggunakan Tkinter Canvas (animasi vektor real-time) dan Pillow (banner gradien).
"""

import math
import os
import tkinter as tk
from PIL import Image, ImageDraw
import customtkinter as ctk


ASSETS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")


def load_asset_image(filename: str, width: int, height: int, fallback_color: str = "#3B82F6") -> ctk.CTkImage:
    """Memuat gambar modern dari folder assets/ atau membuat banner gradien sebagai cadangan."""
    path = os.path.join(ASSETS_DIR, filename)
    if os.path.exists(path):
        img = Image.open(path).convert("RGB")
        img = img.resize((width, height), Image.Resampling.LANCZOS)
        return ctk.CTkImage(light_image=img, dark_image=img, size=(width, height))
    return create_gradient_banner(width, height, fallback_color)


def create_gradient_banner(width: int, height: int, color_hex: str) -> ctk.CTkImage:
    """
    Membuat gambar banner gradien modern dengan aksen geometris menggunakan Pillow.
    """
    r = int(color_hex[1:3], 16)
    g = int(color_hex[3:5], 16)
    b = int(color_hex[5:7], 16)

    img = Image.new("RGB", (width, height), (15, 23, 42))
    draw = ImageDraw.Draw(img)

    # Gradien horizontal dari gelap (#0F172A) ke warna aksen
    for x in range(width):
        ratio = (x / width) ** 1.4
        nr = int(15 + (r - 15) * ratio * 0.65)
        ng = int(23 + (g - 23) * ratio * 0.65)
        nb = int(42 + (b - 42) * ratio * 0.65)
        draw.line([(x, 0), (x, height)], fill=(nr, ng, nb))

    # Aksen lingkaran dekoratif transparan (simulasi modern UI)
    draw.ellipse([width - 110, -30, width + 30, 110], outline=(r, g, b), width=3)
    draw.ellipse([width - 75, 20, width + 15, 110], outline=(255, 255, 255), width=1)

    return ctk.CTkImage(light_image=img, dark_image=img, size=(width, height))


class ExerciseAnimator(tk.Canvas):
    """
    Canvas animasi vektor yang menampilkan peragaan gerakan latihan secara real-time.
    """

    def __init__(self, master, width=320, height=220, bg="#0F172A", **kwargs):
        super().__init__(master, width=width, height=height, bg=bg, highlightthickness=0, **kwargs)
        self._canvas_w = width
        self._canvas_h = height
        self._anim_type = "jumping_jacks"
        self._phase = 0.0
        self._running = False
        self._after_id = None
        self._accent = "#38BDF8"

    def set_exercise(self, anim_type: str, accent_color: str = "#38BDF8"):
        self._anim_type = anim_type
        self._accent = accent_color
        self._phase = 0.0
        self._draw_frame()

    def start(self):
        if not self._running:
            self._running = True
            self._animate()

    def stop(self):
        self._running = False
        if self._after_id:
            self.after_cancel(self._after_id)
            self._after_id = None

    def _animate(self):
        if not self._running:
            return
        self._phase += 0.12
        self._draw_frame()
        self._after_id = self.after(33, self._animate)  # ~30 FPS

    def _draw_frame(self):
        self.delete("all")
        cx, cy = self._canvas_w // 2, self._canvas_h // 2

        # Matras 3D Perspektif (Trapesium + Garis Grid)
        floor_y = self._canvas_h - 32
        mat_top = floor_y - 14
        mat_bot = floor_y + 12
        self.create_polygon(
            55, mat_top, self._canvas_w - 55, mat_top,
            self._canvas_w - 25, mat_bot, 25, mat_bot,
            fill="#1E293B", outline="#38BDF8", width=1
        )
        # Garis perspektif matras
        self.create_line(40, floor_y, self._canvas_w - 40, floor_y, fill="#334155", width=1, dash=(4, 4))

        t = (math.sin(self._phase) + 1) / 2  # Nilai osilasi 0.0 -> 1.0

        # Bayangan 3D dinamis di atas matras
        shadow_w = 34 - t * 8
        self.create_oval(cx - shadow_w, floor_y - 5, cx + shadow_w, floor_y + 6, fill="#090D16", outline="")

        if self._anim_type == "jumping_jacks":
            self._draw_jumping_jacks(cx, floor_y, t)
        elif self._anim_type == "push_up":
            self._draw_push_up(cx, floor_y, t)
        elif self._anim_type == "incline_push_up":
            self._draw_incline_push_up(cx, floor_y, t)
        elif self._anim_type == "squat":
            self._draw_squat(cx, floor_y, t)
        elif self._anim_type == "plank":
            self._draw_plank(cx, floor_y, t)
        elif self._anim_type == "crunches":
            self._draw_crunches(cx, floor_y, t)
        elif self._anim_type == "sit_up":
            self._draw_sit_up(cx, floor_y, t)
        elif self._anim_type == "mountain_climber":
            self._draw_mountain_climber(cx, floor_y, t)
        elif self._anim_type == "lunge":
            self._draw_lunge(cx, floor_y, t)
        elif self._anim_type == "high_knees":
            self._draw_high_knees(cx, floor_y, t)
        elif self._anim_type == "burpees":
            self._draw_burpees(cx, floor_y, t)
        else:
            self._draw_jumping_jacks(cx, floor_y, t)

    def _draw_head(self, x, y, r=14):
        # Leher atletis
        self.create_rectangle(x - 5, y + r - 3, x + 5, y + r + 8, fill="#FDBA74", outline="")
        # Kepala flat vector modern
        self.create_oval(x - r, y - r, x + r, y + r, fill="#FDBA74", outline="#EA580C", width=1)
        # Rambut
        self.create_arc(x - r, y - r - 2, x + r, y + r // 2, start=0, extent=180, fill="#1E293B", outline="")

    def _draw_torso(self, x1, y1, x2, y2, shoulder_w=17, waist_w=11):
        # Torso dengan pakaian olahraga berlapis (jersey + celana)
        dx = x2 - x1
        dy = y2 - y1
        length = max(1.0, math.hypot(dx, dy))
        nx, ny = -dy / length, dx / length

        pts = [
            x1 + nx * shoulder_w, y1 + ny * shoulder_w,
            x1 - nx * shoulder_w, y1 - ny * shoulder_w,
            x2 - nx * waist_w, y2 - ny * waist_w,
            x2 + nx * waist_w, y2 + ny * waist_w,
        ]
        # Jersey olahraga
        self.create_polygon(pts, fill=self._accent, outline="#F8FAFC", width=1, smooth=True)
        # Garis kerah
        self.create_oval(x1 - 7, y1 - 4, x1 + 7, y1 + 5, fill="#0F172A", outline="")
        # Celana olahraga di pinggul
        self.create_oval(x2 - waist_w - 2, y2 - 8, x2 + waist_w + 2, y2 + 10, fill="#1E293B", outline="#38BDF8", width=1)

    def _draw_limb(self, x1, y1, x2, y2, width=11, color="#FDBA74", is_leg=False):
        # Kurva Bezier/Spline organik (tanpa garis lurus) untuk siluet otot lengan & kaki
        dx = x2 - x1
        dy = y2 - y1
        length = max(1.0, math.hypot(dx, dy))
        nx, ny = -dy / length, dx / length

        w_top = width * 0.65
        w_mid = width * 0.52
        w_end = width * 0.34

        mx, my = (x1 + x2) * 0.5, (y1 + y2) * 0.5
        qx, qy = x1 + dx * 0.25, y1 + dy * 0.25
        tx, ty = x1 + dx * 0.75, y1 + dy * 0.75

        pts = [
            x1 + nx * w_top, y1 + ny * w_top,
            qx + nx * (w_top * 1.05), qy + ny * (w_top * 1.05),
            mx + nx * w_mid, my + ny * w_mid,
            tx + nx * (w_end * 1.1), ty + ny * (w_end * 1.1),
            x2 + nx * w_end, y2 + ny * w_end,
            x2 - nx * w_end, y2 - ny * w_end,
            tx - nx * (w_end * 1.1), ty - ny * (w_end * 1.1),
            mx - nx * w_mid, my - ny * w_mid,
            qx - nx * (w_top * 1.05), qy - ny * (w_top * 1.05),
            x1 - nx * w_top, y1 - ny * w_top,
        ]
        limb_col = "#1E293B" if is_leg else color
        outline_col = "#334155" if is_leg else "#EA580C"
        self.create_polygon(pts, fill=limb_col, outline=outline_col, width=1, smooth=True, splinesteps=24)

        if is_leg:
            # Sepatu olahraga melengkung
            self.create_polygon(
                x2 - 8, y2 - 2, x2 + 12, y2 - 1, x2 + 13, y2 + 6, x2 - 9, y2 + 6,
                fill="#F8FAFC", outline=self._accent, width=2, smooth=True, splinesteps=16
            )
        else:
            # Tangan membulat
            self.create_oval(x2 - 5, y2 - 5, x2 + 5, y2 + 5, fill="#FDBA74", outline="#EA580C", width=1)

    def _draw_jumping_jacks(self, cx, floor_y, t):
        jump_y = t * 14
        hip_y = floor_y - 62 - jump_y
        shoulder_y = hip_y - 48
        head_y = shoulder_y - 20

        # Kaki membuka & menutup
        leg_spread = 10 + t * 28
        self._draw_limb(cx - 5, hip_y, cx - leg_spread, floor_y - jump_y, width=11, is_leg=True)
        self._draw_limb(cx + 5, hip_y, cx + leg_spread, floor_y - jump_y, width=11, is_leg=True)

        # Badan karakter
        self._draw_torso(cx, shoulder_y, cx, hip_y)

        # Tangan mengangkat ke atas
        arm_angle_y = shoulder_y + 35 - t * 75
        arm_x = 24 + (1 - abs(t - 0.5) * 2) * 18
        self._draw_limb(cx - 10, shoulder_y, cx - arm_x, arm_angle_y, width=9)
        self._draw_limb(cx + 10, shoulder_y, cx + arm_x, arm_angle_y, width=9)

        self._draw_head(cx, head_y)

    def _draw_push_up(self, cx, floor_y, t):
        drop = t * 22
        hand_x = cx + 48
        foot_x = cx - 58
        shoulder_y = floor_y - 36 + drop
        hip_y = floor_y - 22 + drop * 0.6

        # Kaki -> Pinggul -> Bahu
        self._draw_limb(cx - 10, hip_y, foot_x, floor_y - 4, width=11, is_leg=True)
        self._draw_torso(hand_x - 10, shoulder_y, cx - 10, hip_y, shoulder_w=13, waist_w=9)
        # Lengan menopang
        self._draw_limb(hand_x - 10, shoulder_y, hand_x, floor_y - 2, width=9)
        self._draw_head(hand_x + 8, shoulder_y - 10, r=12)

    def _draw_incline_push_up(self, cx, floor_y, t):
        # Bangku 3D di sebelah kanan
        bx1, bx2 = cx + 32, cx + 82
        by = floor_y - 34
        self.create_rectangle(bx1, by, bx2, floor_y - 2, fill="#1E293B", outline="#38BDF8", width=1)
        drop = t * 18
        hand_x = bx1 + 12
        foot_x = cx - 64
        shoulder_y = by - 24 + drop
        hip_y = floor_y - 20 + drop * 0.5
        self._draw_limb(cx - 12, hip_y, foot_x, floor_y - 4, width=11, is_leg=True)
        self._draw_torso(hand_x - 8, shoulder_y, cx - 12, hip_y, shoulder_w=13, waist_w=9)
        self._draw_limb(hand_x - 8, shoulder_y, hand_x, by, width=9)
        self._draw_head(hand_x + 10, shoulder_y - 10, r=12)

    def _draw_squat(self, cx, floor_y, t):
        drop = t * 34
        hip_y = floor_y - 60 + drop
        shoulder_y = hip_y - 44
        knee_x = cx + 22 * t
        knee_y = floor_y - 32 + drop * 0.3

        self._draw_limb(cx, hip_y, knee_x, knee_y, width=11, is_leg=True)
        self._draw_limb(knee_x, knee_y, cx - 6, floor_y - 2, width=11, is_leg=True)
        self._draw_torso(cx - 8 * t, shoulder_y, cx, hip_y, shoulder_w=14, waist_w=10)
        self._draw_limb(cx - 8 * t, shoulder_y, cx + 34 * t + 10, shoulder_y + 10 * (1 - t), width=9)
        self._draw_head(cx - 8 * t, shoulder_y - 18)

    def _draw_plank(self, cx, floor_y, t):
        pulse = math.sin(self._phase * 2) * 2
        foot_x = cx - 62
        elbow_x = cx + 45
        shoulder_y = floor_y - 32 + pulse
        hip_y = floor_y - 30 + pulse

        self._draw_limb(cx, hip_y, foot_x, floor_y - 4, width=11, is_leg=True)
        self._draw_torso(elbow_x, shoulder_y, cx, hip_y, shoulder_w=13, waist_w=9)
        self._draw_limb(elbow_x, shoulder_y, elbow_x + 6, floor_y - 2, width=9)
        self._draw_head(elbow_x + 18, shoulder_y - 8, r=12)

    def _draw_crunches(self, cx, floor_y, t):
        hip_x = cx - 10
        hip_y = floor_y - 8
        angle = math.radians(10 + t * 28)
        torso_len = 50
        sh_x = hip_x - math.cos(angle) * torso_len
        sh_y = hip_y - math.sin(angle) * torso_len

        self._draw_limb(hip_x, hip_y, hip_x + 28, floor_y - 32, width=11, is_leg=True)
        self._draw_limb(hip_x + 28, floor_y - 32, hip_x + 54, floor_y - 2, width=11, is_leg=True)
        self._draw_torso(sh_x, sh_y, hip_x, hip_y, shoulder_w=13, waist_w=10)
        self._draw_limb(sh_x, sh_y, sh_x + 12, sh_y - 14, width=9)
        self._draw_head(sh_x - 8, sh_y - 12, r=12)

    def _draw_sit_up(self, cx, floor_y, t):
        hip_x = cx - 10
        hip_y = floor_y - 8
        angle = math.radians(15 + t * 65)
        torso_len = 52
        sh_x = hip_x - math.cos(angle) * torso_len
        sh_y = hip_y - math.sin(angle) * torso_len

        self._draw_limb(hip_x, hip_y, hip_x + 28, floor_y - 32, width=11, is_leg=True)
        self._draw_limb(hip_x + 28, floor_y - 32, hip_x + 54, floor_y - 2, width=11, is_leg=True)
        self._draw_torso(sh_x, sh_y, hip_x, hip_y, shoulder_w=13, waist_w=10)
        self._draw_limb(sh_x, sh_y, sh_x + 18, sh_y - 10, width=9)
        self._draw_head(sh_x - 8, sh_y - 12, r=12)

    def _draw_mountain_climber(self, cx, floor_y, t):
        hand_x = cx + 48
        shoulder_y = floor_y - 38
        hip_y = floor_y - 34

        self._draw_limb(cx - 10, hip_y, cx - 58, floor_y - 4, width=11, is_leg=True)
        knee_x = cx - 10 + t * 36
        self._draw_limb(cx - 10, hip_y, knee_x, floor_y - 12, width=11, is_leg=True)
        self._draw_torso(hand_x - 6, shoulder_y, cx - 10, hip_y, shoulder_w=13, waist_w=9)
        self._draw_limb(hand_x - 6, shoulder_y, hand_x, floor_y - 2, width=9)
        self._draw_head(hand_x + 10, shoulder_y - 10, r=12)

    def _draw_lunge(self, cx, floor_y, t):
        drop = t * 24
        hip_y = floor_y - 58 + drop
        shoulder_y = hip_y - 44

        self._draw_limb(cx, hip_y, cx + 26, floor_y - 26 + drop * 0.2, width=11, is_leg=True)
        self._draw_limb(cx + 26, floor_y - 26 + drop * 0.2, cx + 26, floor_y - 2, width=11, is_leg=True)
        self._draw_limb(cx, hip_y, cx - 26, floor_y - 12, width=11, is_leg=True)
        self._draw_torso(cx, shoulder_y, cx, hip_y, shoulder_w=14, waist_w=10)
        self._draw_limb(cx, shoulder_y, cx + 16, shoulder_y + 24, width=9)
        self._draw_head(cx, shoulder_y - 18)

    def _draw_high_knees(self, cx, floor_y, t):
        hip_y = floor_y - 62
        shoulder_y = hip_y - 46

        lift_r = t * 38
        lift_l = (1 - t) * 38
        self._draw_limb(cx, hip_y, cx + 14, floor_y - 28 - lift_r * 0.5, width=11, is_leg=True)
        self._draw_limb(cx + 14, floor_y - 28 - lift_r * 0.5, cx + 10, floor_y - lift_r, width=11, is_leg=True)

        self._draw_limb(cx, hip_y, cx - 14, floor_y - 28 - lift_l * 0.5, width=11, is_leg=True)
        self._draw_limb(cx - 14, floor_y - 28 - lift_l * 0.5, cx - 10, floor_y - lift_l, width=11, is_leg=True)

        self._draw_torso(cx, shoulder_y, cx, hip_y, shoulder_w=14, waist_w=10)
        self._draw_limb(cx - 10, shoulder_y, cx - 18, shoulder_y + 26 - t * 20, width=9)
        self._draw_limb(cx + 10, shoulder_y, cx + 18, shoulder_y + 6 + t * 20, width=9)
        self._draw_head(cx, shoulder_y - 18)

    def _draw_burpees(self, cx, floor_y, t):
        if t < 0.5:
            self._draw_squat(cx, floor_y, t * 2)
        else:
            self._draw_jumping_jacks(cx, floor_y, (t - 0.5) * 2)
