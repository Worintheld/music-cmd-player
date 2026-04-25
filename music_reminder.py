import datetime
import time
import pygame
import os
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from tkinter.scrolledtext import ScrolledText

class MusicReminderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("🎵 音乐定时播放器")
        self.root.geometry("900x700")
        self.root.resizable(True, True)

        self.font = ("Microsoft YaHei UI", 10)
        self.bold_font = ("Microsoft YaHei UI", 10, "bold")
        self.large_font = ("Microsoft YaHei UI", 14, "bold")
        self.title_font = ("Microsoft YaHei UI", 20, "bold")
        self.countdown_font = ("Microsoft YaHei UI", 48, "bold")
        self.small_font = ("Microsoft YaHei UI", 9)

        self.bg_color = "#f5f5f5"
        self.card_bg = "#ffffff"
        self.accent_color = "#28a745"
        self.accent_hover = "#218838"
        self.text_primary = "#333333"
        self.text_secondary = "#666666"
        self.success_color = "#28a745"
        self.warning_color = "#ffc107"
        self.input_bg = "#e8f5e9"
        self.border_color = "#c8e6c9"

        self.root.configure(bg=self.bg_color)

        self.target_datetime = None
        self.music_path = ""
        self.countdown_id = None
        self.is_counting = False
        self.playlist = []
        self.next_id = 1

        self.setup_styles()
        self.create_widgets()
        self.load_playlist()
        self.update_playlist_info()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')

        style.configure("MainFrame.TFrame", background=self.bg_color)
        style.configure("Card.TFrame", background=self.card_bg, relief=tk.FLAT)
        style.configure("Inner.TFrame", background=self.card_bg)

        style.configure("Card.TLabelframe", background=self.card_bg, relief=tk.FLAT, borderwidth=0)
        style.configure("Card.TLabelframe.Label", background=self.card_bg, foreground=self.accent_color,
                        font=self.bold_font, borderwidth=0)

        style.configure("Title.TLabel", background=self.bg_color, foreground=self.accent_color,
                        font=self.title_font)
        style.configure("Subtitle.TLabel", background=self.bg_color, foreground=self.text_secondary,
                        font=self.small_font)
        style.configure("Accent.TButton", background=self.accent_color, foreground="#ffffff",
                        font=self.bold_font, padding=(20, 10), borderwidth=0)
        style.map("Accent.TButton", background=[("active", self.accent_hover), ("pressed", self.accent_hover)])
        style.configure("Secondary.TButton", background="#e8f5e9", foreground="#333333",
                        font=self.bold_font, padding=(20, 10), borderwidth=0)
        style.map("Secondary.TButton", background=[("active", "#c8e6c9")])
        style.configure("Danger.TButton", background="#dc3545", foreground="#ffffff",
                        font=self.bold_font, padding=(15, 8), borderwidth=0)
        style.map("Danger.TButton", background=[("active", "#c82333")])

        style.configure("Modern.TEntry", fieldbackground=self.input_bg, foreground=self.text_primary,
                        font=self.font, borderwidth=0, padding=10)
        style.configure("Modern.TCombobox", fieldbackground=self.input_bg, foreground=self.text_primary,
                        font=self.font, borderwidth=0, padding=8)
        style.configure("Countdown.TLabel", background=self.card_bg, foreground=self.accent_color,
                        font=self.countdown_font)
        style.configure("Status.TLabel", background=self.card_bg, foreground=self.success_color,
                        font=self.large_font)
        style.configure("Time.TLabel", background=self.card_bg, foreground=self.text_primary, font=self.bold_font)
        style.configure("Label.TLabel", background=self.card_bg, foreground=self.text_primary, font=self.bold_font)
        style.configure("Modern.Treeview", background=self.card_bg, foreground=self.text_primary,
                        font=self.font, fieldbackground=self.card_bg, borderwidth=0)
        style.configure("Modern.Treeview.Heading", background=self.input_bg, foreground=self.text_primary,
                        font=self.bold_font, borderwidth=0)
        style.configure("Modern.Treeview.Item", background=self.card_bg, foreground=self.text_primary)

        style.configure("Log.TFrame", background=self.card_bg)
        style.configure("LogText.TText", background="#0a0a1a", foreground=self.success_color,
                        font=("Consolas", 9), borderwidth=0)

    def create_widgets(self):
        self.main_frame = ttk.Frame(self.root, style="MainFrame.TFrame", padding="20")
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        self.create_title()
        self.create_input_section()
        self.create_countdown_display()
        self.create_playlist_section()
        self.create_control_buttons()
        self.create_log_section()

    def create_title(self):
        # 移除标题和副标题，节省空间
        pass

    def create_input_section(self):
        input_card = tk.Frame(self.main_frame, bg=self.card_bg, bd=0, highlightthickness=0,
                             relief=tk.FLAT)
        input_card.pack(fill=tk.X, pady=(0, 15))

        date_label = tk.Label(input_card, text="📅 设置播放日期和时间", bg=self.card_bg,
                              fg=self.accent_color, font=self.bold_font)
        date_label.pack(anchor=tk.W, pady=(0, 10))

        # 日期和时间在同一行
        datetime_frame = tk.Frame(input_card, bg=self.card_bg, bd=0)
        datetime_frame.pack(fill=tk.X, pady=5)

        # 日期部分
        tk.Label(datetime_frame, text="日期:", bg=self.card_bg, fg=self.text_primary,
                font=self.bold_font, width=6, anchor=tk.W).pack(side=tk.LEFT, padx=(0, 5))

        self.year_var = tk.StringVar(value=str(datetime.datetime.now().year))
        self.year_combo = ttk.Combobox(datetime_frame, textvariable=self.year_var,
                                       values=[str(y) for y in range(2026, 2031)],
                                       width=8, font=self.font, style="Modern.TCombobox")
        self.year_combo.pack(side=tk.LEFT, padx=2)
        tk.Label(datetime_frame, text="年", bg=self.card_bg, fg=self.text_primary,
                font=self.font).pack(side=tk.LEFT, padx=2)

        self.month_var = tk.StringVar(value=str(datetime.datetime.now().month).zfill(2))
        self.month_combo = ttk.Combobox(datetime_frame, textvariable=self.month_var,
                                        values=[str(m).zfill(2) for m in range(1, 13)],
                                        width=5, font=self.font, style="Modern.TCombobox")
        self.month_combo.pack(side=tk.LEFT, padx=2)
        tk.Label(datetime_frame, text="月", bg=self.card_bg, fg=self.text_primary,
                font=self.font).pack(side=tk.LEFT, padx=2)

        self.day_var = tk.StringVar(value=str(datetime.datetime.now().day).zfill(2))
        self.day_combo = ttk.Combobox(datetime_frame, textvariable=self.day_var,
                                      values=[str(d).zfill(2) for d in range(1, 32)],
                                      width=5, font=self.font, style="Modern.TCombobox")
        self.day_combo.pack(side=tk.LEFT, padx=2)
        tk.Label(datetime_frame, text="日", bg=self.card_bg, fg=self.text_primary,
                font=self.font).pack(side=tk.LEFT, padx=2)

        # 时间部分
        tk.Label(datetime_frame, text="时间:", bg=self.card_bg, fg=self.text_primary,
                font=self.bold_font, width=6, anchor=tk.W).pack(side=tk.LEFT, padx=(20, 5))

        self.hour_var = tk.StringVar(value=str(datetime.datetime.now().hour).zfill(2))
        self.hour_combo = ttk.Combobox(datetime_frame, textvariable=self.hour_var,
                                       values=[str(h).zfill(2) for h in range(24)],
                                       width=5, font=self.font, style="Modern.TCombobox")
        self.hour_combo.pack(side=tk.LEFT, padx=2)
        tk.Label(datetime_frame, text=":", bg=self.card_bg, fg=self.text_primary,
                font=self.bold_font).pack(side=tk.LEFT, padx=2)

        self.minute_var = tk.StringVar(value=str(datetime.datetime.now().minute).zfill(2))
        self.minute_combo = ttk.Combobox(datetime_frame, textvariable=self.minute_var,
                                         values=[str(m).zfill(2) for m in range(60)],
                                         width=5, font=self.font, style="Modern.TCombobox")
        self.minute_combo.pack(side=tk.LEFT, padx=2)
        tk.Label(datetime_frame, text=":", bg=self.card_bg, fg=self.text_primary,
                font=self.bold_font).pack(side=tk.LEFT, padx=2)

        self.second_var = tk.StringVar(value=str(datetime.datetime.now().second).zfill(2))
        self.second_combo = ttk.Combobox(datetime_frame, textvariable=self.second_var,
                                         values=[str(s).zfill(2) for s in range(60)],
                                         width=5, font=self.font, style="Modern.TCombobox")
        self.second_combo.pack(side=tk.LEFT, padx=2)
        tk.Label(datetime_frame, text="秒", bg=self.card_bg, fg=self.text_primary,
                font=self.font).pack(side=tk.LEFT, padx=2)

        music_label = tk.Label(input_card, text="🎵 选择音乐文件", bg=self.card_bg,
                              fg=self.accent_color, font=self.bold_font)
        music_label.pack(anchor=tk.W, pady=(15, 10))

        music_frame = tk.Frame(input_card, bg=self.card_bg, bd=0)
        music_frame.pack(fill=tk.X, pady=5)

        self.music_path_var = tk.StringVar()
        self.music_entry = ttk.Entry(music_frame, textvariable=self.music_path_var,
                                    font=self.font, style="Modern.TEntry")
        self.music_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))

        browse_btn = ttk.Button(music_frame, text="浏览文件", command=self.browse_music,
                               style="Accent.TButton")
        browse_btn.pack(side=tk.RIGHT, padx=0)

    def create_countdown_display(self):
        countdown_card = tk.Frame(self.main_frame, bg=self.card_bg, bd=0)
        countdown_card.pack(fill=tk.X, pady=(0, 15))

        title_label = tk.Label(countdown_card, text="⏰ 倒计时显示", bg=self.card_bg,
                               fg=self.accent_color, font=self.bold_font)
        title_label.pack(anchor=tk.W, pady=(0, 10))

        display_frame = tk.Frame(countdown_card, bg=self.card_bg, bd=0)
        display_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        # 当前日期时间显示
        self.current_time_var = tk.StringVar()
        current_time_label = tk.Label(display_frame, textvariable=self.current_time_var,
                                      bg=self.card_bg, fg=self.text_secondary,
                                      font=("Microsoft YaHei UI", 11))
        current_time_label.pack(anchor=tk.CENTER, pady=(0, 5))

        # 倒计时显示
        self.countdown_var = tk.StringVar(value="00 : 00 : 00")
        countdown_label = tk.Label(display_frame, textvariable=self.countdown_var,
                                    bg=self.card_bg, fg=self.accent_color,
                                    font=self.countdown_font)
        countdown_label.pack(anchor=tk.CENTER, pady=10)

        # 状态行：前一条指令 | 就绪 | 下一条指令
        status_frame = tk.Frame(display_frame, bg=self.card_bg, bd=0)
        status_frame.pack(anchor=tk.CENTER, pady=5)

        # 前一条指令播放时间
        self.prev_time_var = tk.StringVar(value="")
        prev_label = tk.Label(status_frame, textvariable=self.prev_time_var,
                              bg=self.card_bg, fg=self.text_secondary,
                              font=("Microsoft YaHei UI", 9))
        prev_label.pack(side=tk.LEFT, padx=10)

        # 分隔符
        sep_label1 = tk.Label(status_frame, text="|", bg=self.card_bg,
                              fg=self.text_secondary, font=("Microsoft YaHei UI", 9))
        sep_label1.pack(side=tk.LEFT, padx=5)

        # 就绪状态
        self.status_var = tk.StringVar(value="✓ 就绪")
        status_label = tk.Label(status_frame, textvariable=self.status_var,
                                 bg=self.card_bg, fg=self.success_color,
                                 font=self.large_font)
        status_label.pack(side=tk.LEFT, padx=5)

        # 分隔符
        sep_label2 = tk.Label(status_frame, text="|", bg=self.card_bg,
                              fg=self.text_secondary, font=("Microsoft YaHei UI", 9))
        sep_label2.pack(side=tk.LEFT, padx=5)

        # 下一条指令
        self.next_time_var = tk.StringVar(value="")
        next_label = tk.Label(status_frame, textvariable=self.next_time_var,
                              bg=self.card_bg, fg=self.text_secondary,
                              font=("Microsoft YaHei UI", 9))
        next_label.pack(side=tk.LEFT, padx=10)

        # 启动当前时间更新
        self.update_current_time()

    def create_playlist_section(self):
        playlist_card = tk.Frame(self.main_frame, bg=self.card_bg, bd=0)
        playlist_card.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        title_label = tk.Label(playlist_card, text="📋 播放列表", bg=self.card_bg,
                               fg=self.accent_color, font=self.bold_font)
        title_label.pack(anchor=tk.W, pady=(0, 10))

        controls_frame = tk.Frame(playlist_card, bg=self.card_bg, bd=0)
        controls_frame.pack(fill=tk.X, pady=5)

        add_btn = ttk.Button(controls_frame, text="添加到列表", command=self.add_to_playlist,
                            style="Accent.TButton")
        add_btn.pack(side=tk.LEFT, padx=(0, 8))

        edit_btn = ttk.Button(controls_frame, text="编辑选中", command=self.edit_playlist_item,
                              style="Secondary.TButton")
        edit_btn.pack(side=tk.LEFT, padx=8)

        delete_btn = ttk.Button(controls_frame, text="删除选中", command=self.delete_playlist_item,
                               style="Danger.TButton")
        delete_btn.pack(side=tk.LEFT, padx=8)

        clear_btn = ttk.Button(controls_frame, text="清空列表", command=self.clear_playlist,
                              style="Danger.TButton")
        clear_btn.pack(side=tk.RIGHT, padx=0)

        list_frame = tk.Frame(playlist_card, bg=self.card_bg, bd=0)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        columns = ("id", "datetime", "music")
        self.playlist_tree = ttk.Treeview(list_frame, columns=columns, show="headings",
                                          style="Modern.Treeview", height=5)

        self.playlist_tree.heading("id", text="序号", anchor=tk.CENTER)
        self.playlist_tree.heading("datetime", text="播放时间", anchor=tk.CENTER)
        self.playlist_tree.heading("music", text="音乐文件", anchor=tk.W)

        self.playlist_tree.column("id", width=60, anchor=tk.CENTER)
        self.playlist_tree.column("datetime", width=200, anchor=tk.CENTER)
        self.playlist_tree.column("music", width=500, anchor=tk.W)

        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.playlist_tree.yview)
        self.playlist_tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.playlist_tree.pack(fill=tk.BOTH, expand=True)

    def create_control_buttons(self):
        controls_card = tk.Frame(self.main_frame, bg=self.card_bg, bd=0)
        controls_card.pack(fill=tk.X, pady=(0, 15))

        btn_frame = tk.Frame(controls_card, bg=self.card_bg, bd=0)
        btn_frame.pack(fill=tk.X, pady=10)

        self.start_button = ttk.Button(btn_frame, text="▶ 开始倒计时",
                                       command=self.start_countdown,
                                       style="Accent.TButton")
        self.start_button.pack(side=tk.LEFT, expand=True, padx=5, ipadx=20, ipady=8)

        self.stop_button = ttk.Button(btn_frame, text="⏹ 停止",
                                      command=self.stop_countdown,
                                      state=tk.DISABLED, style="Secondary.TButton")
        self.stop_button.pack(side=tk.LEFT, expand=True, padx=5, ipadx=20, ipady=8)

        self.reset_button = ttk.Button(btn_frame, text="🔄 重置",
                                       command=self.reset_app,
                                       style="Secondary.TButton")
        self.reset_button.pack(side=tk.LEFT, expand=True, padx=5, ipadx=20, ipady=8)

    def create_log_section(self):
        log_card = tk.Frame(self.main_frame, bg=self.card_bg, bd=0)
        log_card.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        title_label = tk.Label(log_card, text="📝 操作日志", bg=self.card_bg,
                              fg=self.accent_color, font=self.bold_font)
        title_label.pack(anchor=tk.W, pady=(0, 10))

        self.log_text = ScrolledText(log_card, height=5, font=("Consolas", 9),
                                      bg="#f5f5f5", fg="#28a745",
                                      bd=0, relief=tk.FLAT, state=tk.DISABLED)
        self.log_text.pack(fill=tk.BOTH, expand=True, pady=5)

        self.add_log("应用已启动，系统就绪")

    def update_current_time(self):
        """更新当前日期时间显示"""
        now = datetime.datetime.now()
        weekday_names = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
        weekday = weekday_names[now.weekday()]
        self.current_time_var.set(f"{now.strftime('%Y年%m月%d日')} {weekday} {now.strftime('%H:%M:%S')}")
        # 每秒更新
        self.root.after(1000, self.update_current_time)

    def update_playlist_info(self):
        """更新前一条和下一条指令信息"""
        if not self.playlist:
            self.prev_time_var.set("")
            self.next_time_var.set("")
            return

        current_time = datetime.datetime.now()
        # 按时间排序
        sorted_playlist = sorted(self.playlist, key=lambda x: x["datetime"])

        # 找到当前时间之前的最近一条
        prev_item = None
        for item in sorted_playlist:
            if item["datetime"] < current_time:
                prev_item = item
            else:
                break

        # 找到当前时间之后的最近一条
        next_item = None
        for item in sorted_playlist:
            if item["datetime"] > current_time:
                next_item = item
                break

        # 更新显示
        if prev_item:
            self.prev_time_var.set(f"上一条: {prev_item['datetime'].strftime('%m-%d %H:%M')}")
        else:
            self.prev_time_var.set("")

        if next_item:
            self.next_time_var.set(f"下一条: {next_item['datetime'].strftime('%m-%d %H:%M')}")
        else:
            self.next_time_var.set("")

    def browse_music(self):
        filetypes = [
            ("音频文件", "*.mp3 *.wav *.ogg *.flac *.m4a"),
            ("所有文件", "*.*")
        ]

        filename = filedialog.askopenfilename(
            title="选择音乐文件",
            filetypes=filetypes
        )

        if filename:
            self.music_path_var.set(filename)
            self.music_path = filename
            self.add_log(f"✓ 已选择音乐: {os.path.basename(filename)}")

    def get_selected_datetime(self):
        try:
            year = int(self.year_combo.get())
            month = int(self.month_combo.get())
            day = int(self.day_combo.get())
            hour = int(self.hour_combo.get())
            minute = int(self.minute_combo.get())
            second = int(self.second_combo.get())

            return datetime.datetime(year, month, day, hour, minute, second)
        except ValueError:
            return None

    def start_countdown(self):
        self.target_datetime = self.get_selected_datetime()
        if not self.target_datetime:
            messagebox.showerror("错误", "请输入有效的日期时间")
            return

        self.music_path = self.music_path_var.get()
        if not self.music_path:
            messagebox.showerror("错误", "请选择音乐文件")
            return

        if not os.path.exists(self.music_path):
            messagebox.showerror("错误", "音乐文件不存在")
            return

        current_time = datetime.datetime.now()
        if self.target_datetime <= current_time:
            messagebox.showerror("错误", "指定的时间已经过去")
            return

        self.is_counting = True
        self.start_button.config(state=tk.DISABLED)
        self.stop_button.config(state=tk.NORMAL)
        self.status_var.set("⏳ 倒计时中...")

        self.update_countdown()

        self.add_log(f"▶ 开始倒计时，目标时间: {self.target_datetime.strftime('%Y-%m-%d %H:%M:%S')}")

    def update_countdown(self):
        self.check_playlist()

        if not self.is_counting:
            return

        current_time = datetime.datetime.now()
        time_diff = self.target_datetime - current_time

        if time_diff.total_seconds() <= 0:
            if self.countdown_id:
                self.root.after_cancel(self.countdown_id)
                self.countdown_id = None

            self.is_counting = False
            self.start_button.config(state=tk.NORMAL)
            self.stop_button.config(state=tk.DISABLED)

            self.play_music()
            return

        hours, remainder = divmod(time_diff.total_seconds(), 3600)
        minutes, seconds = divmod(remainder, 60)
        self.countdown_var.set(f"{int(hours):02d} : {int(minutes):02d} : {int(seconds):02d}")

        self.countdown_id = self.root.after(1000, self.update_countdown)

    def stop_countdown(self):
        if self.countdown_id:
            self.root.after_cancel(self.countdown_id)
            self.countdown_id = None

        self.is_counting = False
        self.start_button.config(state=tk.NORMAL)
        self.stop_button.config(state=tk.DISABLED)
        self.status_var.set("⏹ 已停止")

        self.add_log("⏹ 倒计时已停止")

    def reset_app(self):
        if self.is_counting:
            self.stop_countdown()

        now = datetime.datetime.now()
        self.year_combo.set(str(now.year))
        self.month_combo.set(str(now.month).zfill(2))
        self.day_combo.set(str(now.day).zfill(2))
        self.hour_combo.set(str(now.hour).zfill(2))
        self.minute_combo.set(str(now.minute).zfill(2))
        self.second_combo.set(str(now.second).zfill(2))

        self.music_path_var.set("")
        self.music_path = ""

        self.countdown_var.set("00 : 00 : 00")
        self.status_var.set("✓ 就绪")
        self.update_playlist_info()

        self.add_log("🔄 应用已重置")

    def play_music(self):
        try:
            try:
                pygame.mixer.quit()
            except:
                pass

            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=4096)
            pygame.mixer.music.load(self.music_path)
            pygame.mixer.music.play()

            self.status_var.set("🎵 正在播放...")
            self.add_log(f"🎵 正在播放: {os.path.basename(self.music_path)}")

            self.check_music_playing()
        except Exception as e:
            messagebox.showerror("错误", f"播放音乐时出错: {str(e)}")
            self.add_log(f"✗ 播放错误: {str(e)}")
            self.status_var.set("✗ 播放失败")

    def check_music_playing(self):
        if pygame.mixer.music.get_busy():
            self.root.after(1000, self.check_music_playing)
        else:
            self.status_var.set("✓ 播放完成")
            self.add_log("✓ 音乐播放完成")

            self.start_button.config(state=tk.NORMAL)
            self.stop_button.config(state=tk.DISABLED)

    def add_log(self, message):
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"

        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, log_entry)
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    def add_to_playlist(self):
        target_time = self.get_selected_datetime()
        if not target_time:
            messagebox.showerror("错误", "请输入有效的日期时间")
            return

        music_path = self.music_path_var.get()
        if not music_path:
            messagebox.showerror("错误", "请选择音乐文件")
            return

        if not os.path.exists(music_path):
            messagebox.showerror("错误", "音乐文件不存在")
            return

        current_time = datetime.datetime.now()
        if target_time <= current_time:
            messagebox.showerror("错误", "指定的时间已经过去")
            return

        playlist_item = {
            "id": self.next_id,
            "datetime": target_time,
            "music_path": music_path
        }
        self.playlist.append(playlist_item)
        self.next_id += 1

        self.update_playlist_display()
        self.update_playlist_info()
        self.save_playlist()

        self.add_log(f"✓ 已添加: {os.path.basename(music_path)} @ {target_time.strftime('%Y-%m-%d %H:%M')}")

    def edit_playlist_item(self):
        selected_items = self.playlist_tree.selection()
        if not selected_items:
            messagebox.showinfo("提示", "请先选择要编辑的播放列表项")
            return

        item_id = int(self.playlist_tree.item(selected_items[0], "values")[0])

        for item in self.playlist:
            if item["id"] == item_id:
                target_time = item["datetime"]
                self.year_combo.set(str(target_time.year))
                self.month_combo.set(str(target_time.month).zfill(2))
                self.day_combo.set(str(target_time.day).zfill(2))
                self.hour_combo.set(str(target_time.hour).zfill(2))
                self.minute_combo.set(str(target_time.minute).zfill(2))
                self.second_combo.set(str(target_time.second).zfill(2))
                self.music_path_var.set(item["music_path"])
                self.music_path = item["music_path"]

                self.playlist.remove(item)
                self.update_playlist_display()
                self.update_playlist_info()
                self.save_playlist()

                self.add_log(f"✏️ 正在编辑: {os.path.basename(item['music_path'])}")
                break

    def delete_playlist_item(self):
        selected_items = self.playlist_tree.selection()
        if not selected_items:
            messagebox.showinfo("提示", "请先选择要删除的播放列表项")
            return

        if messagebox.askyesno("确认", "确定要删除选中的播放列表项吗？"):
            for item in selected_items:
                item_id = int(self.playlist_tree.item(item, "values")[0])

                for playlist_item in self.playlist:
                    if playlist_item["id"] == item_id:
                        self.playlist.remove(playlist_item)
                        self.add_log(f"🗑️ 已删除: {os.path.basename(playlist_item['music_path'])}")
                        break

            self.update_playlist_display()
            self.update_playlist_info()
            self.save_playlist()

    def clear_playlist(self):
        if not self.playlist:
            messagebox.showinfo("提示", "播放列表已经为空")
            return

        if messagebox.askyesnum("确认", "确定要清空整个播放列表吗？"):
            self.playlist.clear()
            self.update_playlist_display()
            self.update_playlist_info()
            self.save_playlist()
            self.add_log("🗑️ 已清空播放列表")

    def update_playlist_display(self):
        for item in self.playlist_tree.get_children():
            self.playlist_tree.delete(item)

        for item in self.playlist:
            self.playlist_tree.insert("", tk.END, values=(
                item["id"],
                item["datetime"].strftime("%Y-%m-%d %H:%M:%S"),
                os.path.basename(item["music_path"])
            ))

    def save_playlist(self):
        try:
            import json
            playlist_data = []
            for item in self.playlist:
                playlist_data.append({
                    "id": item["id"],
                    "datetime": item["datetime"].isoformat(),
                    "music_path": item["music_path"]
                })

            with open("playlist.json", "w", encoding="utf-8") as f:
                json.dump(playlist_data, f, ensure_ascii=False, indent=2)

            if self.playlist:
                self.next_id = max(item["id"] for item in self.playlist) + 1
            else:
                self.next_id = 1
        except Exception as e:
            self.add_log(f"✗ 保存播放列表失败: {str(e)}")

    def load_playlist(self):
        try:
            import json
            if os.path.exists("playlist.json"):
                with open("playlist.json", "r", encoding="utf-8") as f:
                    playlist_data = json.load(f)

                self.playlist = []
                for item_data in playlist_data:
                    item = {
                        "id": item_data["id"],
                        "datetime": datetime.datetime.fromisoformat(item_data["datetime"]),
                        "music_path": item_data["music_path"]
                    }
                    self.playlist.append(item)

                if self.playlist:
                    self.next_id = max(item["id"] for item in self.playlist) + 1
                else:
                    self.next_id = 1

                self.update_playlist_display()
                self.update_playlist_info()
                self.add_log("✓ 已加载播放列表")
        except Exception as e:
            self.add_log(f"✗ 加载播放列表失败: {str(e)}")

    def check_playlist(self):
        current_time = datetime.datetime.now()
        items_to_remove = []

        for item in self.playlist:
            if item["datetime"] <= current_time:
                self.play_music_from_playlist(item)
                items_to_remove.append(item)

        for item in items_to_remove:
            self.playlist.remove(item)

        if items_to_remove:
            self.update_playlist_display()
            self.save_playlist()

    def play_music_from_playlist(self, playlist_item):
        try:
            try:
                pygame.mixer.quit()
            except:
                pass

            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=4096)
            pygame.mixer.music.load(playlist_item["music_path"])
            pygame.mixer.music.play()

            self.status_var.set("🎵 正在播放...")
            self.add_log(f"🎵 从列表播放: {os.path.basename(playlist_item['music_path'])}")

            self.check_music_playing()
        except Exception as e:
            messagebox.showerror("错误", f"播放音乐时出错: {str(e)}")
            self.add_log(f"✗ 播放错误: {str(e)}")
            self.status_var.set("✗ 播放失败")

def main():
    root = tk.Tk()
    app = MusicReminderApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
