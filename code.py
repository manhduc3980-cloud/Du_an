import tkinter as tk
from tkinter import messagebox
import random

WIDTH = 800
HEIGHT = 600
GAME_TIME = 30

class WhackAMole:
    def __init__(self, root):
        self.root = root
        self.root.title("Game đập chuột")
        self.root.geometry(f"{WIDTH}x{HEIGHT}")
        self.root.resizable(False, False)
        self.root.configure(bg="#dff5d8")
        self.score = 0
        self.time_left = GAME_TIME
        self.running = False
        self.paused = False
        self.current_hole = -1
        self.mole_job = None
        self.timer_job = None
        self.speed = 900
        self.holes = []
        # [SỬA] Khai báo trước các thuộc tính giao diện trong __init__ để hết cảnh báo "defined outside __init__"
        self.score_label = None
        self.time_label = None
        self.canvas = None
        self.start_button = None
        self.pause_button = None
        self.create_interface()
        self.draw_holes()
        self.show_message("Nhấn BẮT ĐẦU để chơi", "#2e7d32")
        self.root.protocol("WM_DELETE_WINDOW", self.close_game)

    def create_interface(self):
        header = tk.Frame(self.root, bg="#2e7d32", height=70)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(
            header,
            text="GAME ĐẬP CHUỘT",
            font=("Arial", 25, "bold"),
            bg="#2e7d32",
            fg="white"
        ).pack(pady=18)
        info = tk.Frame(self.root, bg="#263238", height=65)
        info.pack(fill="x")
        info.pack_propagate(False)
        self.score_label = tk.Label(
            info, text="Điểm: 0", font=("Arial", 17, "bold"),
            bg="#263238", fg="#ffd54f"
        )
        self.score_label.pack(side="left", padx=100)
        self.time_label = tk.Label(
            info, text=f"Thời gian: {GAME_TIME}",
            font=("Arial", 17, "bold"), bg="#263238", fg="#81d4fa"
        )
        self.time_label.pack(side="left", padx=80)
        self.canvas = tk.Canvas(
            self.root, width=760, height=380,
            bg="#dff5d8", highlightthickness=0
        )
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.click_canvas)
        controls = tk.Frame(self.root, bg="#eceff1", height=85)
        controls.pack(fill="x")
        controls.pack_propagate(False)
        self.start_button = tk.Button(
            controls, text="BẮT ĐẦU", width=11,
            font=("Arial", 12, "bold"), bg="#43a047", fg="white",
            command=self.start_game
        )
        self.start_button.pack(side="left", padx=20, pady=18)
        self.pause_button = tk.Button(
            controls, text="TẠM DỪNG", width=11,
            font=("Arial", 12, "bold"), bg="#fb8c00", fg="white",
            state="disabled", command=self.pause_game
        )
        self.pause_button.pack(side="left", padx=5, pady=18)
        tk.Button(
            controls, text="THOÁT", width=9,
            font=("Arial", 12, "bold"), bg="#e53935", fg="white",
            command=self.close_game
        ).pack(side="right", padx=25, pady=18)

    def draw_holes(self):
        for row in range(3):
            for column in range(4):
                x = 110 + column * 180
                y = 80 + row * 120
                self.canvas.create_oval(
                    x - 65, y - 25, x + 65, y + 25,
                    fill="#795548", outline="#4e342e", width=3
                )
                self.canvas.create_oval(
                    x - 55, y - 18, x + 55, y + 18,
                    fill="#1b0f0a", outline="#3e2723", width=2
                )
                self.holes.append((x, y))

    def draw_mole(self, index):
        self.remove_mole()
        self.current_hole = index
        x, y = self.holes[index]
        y -= 28
        shapes = [
            (x - 38, y - 35, x - 8, y - 5, "#a1887f"),
            (x + 8, y - 35, x + 38, y - 5, "#a1887f"),
            (x - 44, y - 15, x + 44, y + 52, "#8d6e63"),
            (x - 24, y + 3, x - 10, y + 18, "white"),
            (x + 10, y + 3, x + 24, y + 18, "white"),
            (x - 19, y + 8, x - 14, y + 14, "black"),
            (x + 14, y + 8, x + 19, y + 14, "black"),
            (x - 8, y + 25, x + 8, y + 37, "#f06292")
        ]
        for x1, y1, x2, y2, color in shapes:
            self.canvas.create_oval(
                x1, y1, x2, y2, fill=color,
                outline="#4e342e", width=2, tags="mole"
            )
        self.canvas.create_line(
            x, y + 37, x - 12, y + 45, width=2, tags="mole"
        )
        self.canvas.create_line(
            x, y + 37, x + 12, y + 45, width=2, tags="mole"
        )
        for offset in (-4, 5):
            self.canvas.create_line(
                x - 8, y + 32 + offset, x - 48, y + 27 + offset,
                width=2, tags="mole"
            )
            self.canvas.create_line(
                x + 8, y + 32 + offset, x + 48, y + 27 + offset,
                width=2, tags="mole"
            )

    def show_mole(self):
        if not self.running or self.paused:
            return
        new_hole = random.randrange(len(self.holes))
        while new_hole == self.current_hole:
            new_hole = random.randrange(len(self.holes))
        self.draw_mole(new_hole)
        self.mole_job = self.root.after(self.speed, self.show_mole)

    def click_canvas(self, event):
        if not self.running or self.paused or self.current_hole == -1:
            return
        x, y = self.holes[self.current_hole]
        dx = event.x - x
        dy = event.y - (y - 5)
        if dx * dx + dy * dy <= 58 * 58:
            self.score += 10
            self.score_label.config(text=f"Điểm: {self.score}")
            self.show_effect(x, y - 70, "BONK! +10", "#d32f2f")
            self.root.bell()
            self.remove_mole()
            if self.mole_job is not None:
                self.root.after_cancel(self.mole_job)
            self.mole_job = self.root.after(180, self.show_mole)
        else:
            self.show_effect(event.x, event.y, "Trượt!", "#616161")

    def show_effect(self, x, y, text, color):
        item = self.canvas.create_text(
            x, y, text=text, font=("Arial", 14, "bold"), fill=color
        )
        self.root.after(400, lambda: self.canvas.delete(item))

    def remove_mole(self):
        self.canvas.delete("mole")
        self.current_hole = -1

    def start_game(self):
        self.cancel_jobs()
        self.score = 0
        self.time_left = GAME_TIME
        self.running = True
        self.paused = False
        self.remove_mole()
        self.canvas.delete("message")
        self.canvas.delete("pause")
        self.score_label.config(text="Điểm: 0")
        self.time_label.config(text=f"Thời gian: {GAME_TIME}")
        self.start_button.config(state="disabled")
        self.pause_button.config(state="normal", text="TẠM DỪNG")
        self.show_mole()
        self.update_timer()

    def update_timer(self):
        if not self.running or self.paused:
            return
        self.time_label.config(text=f"Thời gian: {self.time_left}")
        if self.time_left <= 0:
            self.end_game()
            return
        self.time_left -= 1
        self.timer_job = self.root.after(1000, self.update_timer)

    def pause_game(self):
        if not self.running:
            return
        if not self.paused:
            self.paused = True
            self.cancel_jobs()
            self.remove_mole()
            self.pause_button.config(text="TIẾP TỤC")
            self.show_message("ĐANG TẠM DỪNG", "#d32f2f", "pause")
        else:
            self.paused = False
            self.canvas.delete("pause")
            self.pause_button.config(text="TẠM DỪNG")
            self.show_mole()
            self.update_timer()

    def end_game(self):
        self.running = False
        self.cancel_jobs()
        self.remove_mole()
        self.start_button.config(state="normal", text="CHƠI LẠI")
        self.pause_button.config(state="disabled")
        messagebox.showinfo("Kết thúc", f"Hết giờ!\nĐiểm: {self.score}")
        self.show_message(f"HẾT GIỜ!  Điểm: {self.score}", "#d32f2f")

    def cancel_jobs(self):
        for name in ("mole_job", "timer_job"):
            job = getattr(self, name)
            if job is not None:
                try:
                    self.root.after_cancel(job)
                except tk.TclError:
                    pass
                setattr(self, name, None)

    def show_message(self, text, color, tag="message"):
        self.canvas.delete(tag)
        self.canvas.create_text(
            380, 190, text=text, font=("Arial", 24, "bold"),
            fill=color, tags=tag
        )

    def close_game(self):
        if self.running:
            if not messagebox.askyesno("Thoát", "Bạn có chắc muốn thoát?"):
                return
        self.cancel_jobs()
        self.root.destroy()

# [SỬA] Đổi tên biến root -> window ở khối chạy chính để hết cảnh báo "Shadows name 'root' from outer scope"
if __name__ == "__main__":
    window = tk.Tk()
    game = WhackAMole(window)
    window.mainloop()
