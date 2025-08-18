# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import ttk, font, messagebox, filedialog
import os
from PIL import Image, ImageTk
from typing import Dict, List
import pygame

from tkextrafont import Font

from src.models.game_models import GameManager, Quest
from src.ui.widgets import SchoolWidget, QuestTierWidget, PerkWidget, CharacterLevelWidget, StarWidget
from src.config.settings import resource_path


class MainWindow:
    def __init__(self, root: tk.Tk, settings):
        self.root = root
        self.settings = settings
        self.game_manager = GameManager(settings)
        self.game_manager.on_stat_updated = self.on_stat_updated
        self.game_manager.on_quest_updated = self.on_quest_updated
        self.game_manager.on_star_awarded = self.on_star_awarded

        self.school_widgets: Dict[str, SchoolWidget] = {}
        self.quest_tier_widgets: Dict[str, Dict[int, QuestTierWidget]] = {}
        self.perk_widgets: List[PerkWidget] = []
        self.character_level_widget = None
        self.is_music_paused = False

        self.setup_audio()
        self.load_assets()
        self.setup_fonts()
        self.setup_ui()
        self.refresh_full_ui()

        self.root.bind("<Escape>", lambda e: self.quit_app())

    def setup_fonts(self):
        sizes = self.settings.get("ui.font_sizes")
        font_configs = self.settings.get("ui.fonts")

        try:

            # Default font
            default_config = font_configs.get("default")
            if isinstance(default_config, dict):
                default_font_path = resource_path(default_config["path"])
                default_font_name = default_config["name"]
                if os.path.exists(default_font_path):
                    self.default_font = Font(file=default_font_path, family=default_font_name,
                                             size=sizes.get("default"))
                else:
                    print(f"Warning: Default font not found at {default_font_path}")
                    self.default_font = font.Font(family="Arial", size=sizes.get("default"))
            else:
                # Fallback к системному шрифту
                self.default_font = font.Font(family=default_config, size=sizes.get("default"))

            # Bold font
            bold_config = font_configs.get("bold")
            if isinstance(bold_config, dict):
                bold_font_path = resource_path(bold_config["path"])
                bold_font_name = bold_config["name"]
                if os.path.exists(bold_font_path):
                    self.bold_font = Font(file=bold_font_path, family=bold_font_name, size=sizes.get("bold"),
                                          weight="bold")
                else:
                    print(f"Warning: Bold font not found at {bold_font_path}")
                    self.bold_font = font.Font(family="Arial", size=sizes.get("bold"), weight="bold")
            else:
                self.bold_font = font.Font(family=bold_config, size=sizes.get("bold"), weight="bold")

            # Italic font
            italic_config = font_configs.get("italic")
            if isinstance(italic_config, dict):
                italic_font_path = resource_path(italic_config["path"])
                italic_font_name = italic_config["name"]
                if os.path.exists(italic_font_path):
                    self.italic_font = Font(file=italic_font_path, family=italic_font_name, size=sizes.get("italic"),
                                            slant="italic")
                else:
                    print(f"Warning: Italic font not found at {italic_font_path}")
                    self.italic_font = font.Font(family="Arial", size=sizes.get("italic"), slant="italic")
            else:
                self.italic_font = font.Font(family=italic_config, size=sizes.get("italic"), slant="italic")

            # Header font
            header_config = font_configs.get("header")
            if isinstance(header_config, dict):
                header_font_path = resource_path(header_config["path"])
                header_font_name = header_config["name"]
                if os.path.exists(header_font_path):
                    self.header_font = Font(file=header_font_path, family=header_font_name, size=sizes.get("header"),
                                            weight="bold")
                else:
                    print(f"Warning: Header font not found at {header_font_path}")
                    self.header_font = font.Font(family="Arial", size=sizes.get("header"), weight="bold")
            else:
                self.header_font = font.Font(family=header_config, size=sizes.get("header"), weight="bold")

            # Title font
            title_config = font_configs.get("title")
            if isinstance(title_config, dict):
                title_font_path = resource_path(title_config["path"])
                title_font_name = title_config["name"]
                if os.path.exists(title_font_path):
                    self.title_font = Font(file=title_font_path, family=title_font_name, size=sizes.get("title"),
                                           weight="bold")
                else:
                    print(f"Warning: Title font not found at {title_font_path}")
                    self.title_font = font.Font(family="Arial", size=sizes.get("title"), weight="bold")
            else:
                self.title_font = font.Font(family=title_config, size=sizes.get("title"), weight="bold")

        except Exception as e:
            print(f"Ошибка загрузки шрифтов: {e}")
            self.default_font = font.Font(family="Arial", size=sizes.get("default", 10))
            self.bold_font = font.Font(family="Arial", size=sizes.get("bold", 10), weight="bold")
            self.italic_font = font.Font(family="Arial", size=sizes.get("italic", 10), slant="italic")
            self.header_font = font.Font(family="Arial", size=sizes.get("header", 12), weight="bold")
            self.title_font = font.Font(family="Arial", size=sizes.get("title", 16), weight="bold")

    def setup_audio(self):
        if not self.settings.get("audio.enabled"):
            return
        try:
            pygame.mixer.init()
            music_file = self.settings.get("audio.music_file")
            music_path = resource_path(music_file)

            if not os.path.exists(music_path):
                print(f"Warning: Audio file not found at {music_path}")
                return

            pygame.mixer.music.load(music_path)
            pygame.mixer.music.set_volume(self.settings.get("audio.volume", 0.5))
            if self.settings.get("audio.autoplay", True):
                pygame.mixer.music.play(loops=-1)
        except Exception as e:
            messagebox.showerror("Ошибка аудио", f"Не удалось инициализировать звук: {e}")

    def toggle_music(self):
        if not self.settings.get("audio.enabled") or not pygame.mixer.get_init():
            return

        if self.is_music_paused:
            pygame.mixer.music.unpause()
            self.music_toggle_button.config(text="Пауза")
        else:
            pygame.mixer.music.pause()
            self.music_toggle_button.config(text="Продолжить")
        self.is_music_paused = not self.is_music_paused

    def load_assets(self):
        self.assets = {}
        images_to_load = self.settings.get("assets.images", {})

        if self.settings.get("star_feature.enabled"):
            star_configs = self.settings.get("star_feature.stars", {})
            star_size = self.settings.get("star_feature.image_size", [60, 60])
            for star_key, star_data in star_configs.items():
                images_to_load[star_key] = [star_data["image"], star_size]

        for name, (path, size) in images_to_load.items():
            try:
                asset_path = resource_path(path)
                pil_img = Image.open(asset_path).resize(tuple(size), Image.Resampling.LANCZOS)
                self.assets[name] = ImageTk.PhotoImage(pil_img)
            except Exception as e:
                print(f"Не удалось загрузить '{path}': {e}")
                self.assets[name] = ImageTk.PhotoImage(Image.new('RGBA', tuple(size), (0,0,0,0)))

    def setup_ui(self):
        style = ttk.Style()
        bg_color = self.settings.get("ui.main_background_color", "#ffe4e1")
        card_bg_color = self.settings.get("ui.card_background_color", "#fff0f5")

        style.configure('TFrame', background=bg_color)
        style.configure('TLabel', background=bg_color)
        style.configure('Header.TFrame', background='white')
        style.configure('Header.TLabel', background='white', foreground='#5d4a4a')
        style.configure('TButton', background='#ffc0cb', font=self.default_font)
        style.map('TButton', background=[('active', '#ffb6c1')])
        style.configure('Transparent.TFrame', background=bg_color)
        style.configure('Transparent.TLabel', background=bg_color, foreground='#5d4a4a')

        style.configure('Stat.Horizontal.TProgressbar',
                        thickness=self.settings.get('ui.school_progressbar_thickness', 15),
                        background=self.settings.get('ui.progress_bar_color', '#ffc0cb'),
                        troughcolor=card_bg_color)

        style.configure('TLabelframe', background=card_bg_color, bordercolor="#ffb6c1", borderwidth=2)
        style.configure('TLabelframe.Label', background=card_bg_color, foreground='#8b575c', font=self.bold_font)

        style.configure('Stats.TLabelframe', background=bg_color, bordercolor="#ffb6c1", borderwidth=2)
        style.configure('Stats.TLabelframe.Label', background=bg_color, foreground='#8b575c', font=self.header_font)
        style.configure('Stats.TFrame', background=bg_color)

        style.configure('Quest.TLabelframe', background=bg_color, bordercolor="#ffb6c1", borderwidth=2)
        style.configure('Quest.TLabelframe.Label', background=bg_color, foreground='#8b575c', font=self.header_font)
        style.configure('Quest.TFrame', background=bg_color)

        style.configure('QuestSchool.TLabelframe', background=card_bg_color, bordercolor="#ffb6c1", borderwidth=1,
                        relief='solid')
        style.configure('QuestSchool.TLabelframe.Label', background=card_bg_color, font=self.bold_font,
                        foreground='#5d4a4a')

        style.configure('QuestCard.TFrame', background=card_bg_color)
        style.configure('QuestCard.TLabel', background=card_bg_color)

        main_container = ttk.Frame(self.root, style='TFrame')
        main_container.pack(fill='both', expand=True, padx=15, pady=8)

        header_frame = ttk.Frame(main_container, style='Header.TFrame', height=70)
        header_frame.pack(fill='x', pady=(0, 8))
        header_frame.pack_propagate(False)
        header_frame.columnconfigure(1, weight=1)

        menu_panel = ttk.Frame(header_frame, style='Header.TFrame')
        menu_panel.grid(row=0, column=0, sticky='w', padx=10)

        ttk.Button(menu_panel, text="Импорт", command=self.import_save).pack(side='left', padx=5)
        ttk.Button(menu_panel, text="Экспорт", command=self.export_save).pack(side='left', padx=5)

        if self.settings.get("audio.enabled"):
            self.music_toggle_button = ttk.Button(menu_panel, text="Пауза", command=self.toggle_music)
            self.music_toggle_button.pack(side='left', padx=5)

        ttk.Button(menu_panel, text="Выход", command=self.quit_app).pack(side='left', padx=(5, 20))

        if self.settings.get("debug", False):
            ttk.Button(menu_panel, text="Добавить школу", command=self.add_school_dialog).pack(side='left', padx=5)
            ttk.Button(menu_panel, text="Добавить квест", command=self.add_quest_dialog).pack(side='left', padx=5)
            ttk.Button(menu_panel, text="Сброс", command=self.debug_reset).pack(side='left', padx=5)

        title_text = self.settings.get("window.title", "Игра")
        ttk.Label(header_frame, text=title_text, font=self.title_font,
                  style='Header.TLabel').grid(row=0, column=1)
        ttk.Label(header_frame, image=self.assets.get("cat_header"), style='Header.TLabel').grid(row=0, column=2,
                                                                                                 sticky='e', padx=20)

        content_frame = ttk.Frame(main_container, style='TFrame')
        content_frame.pack(fill='both', expand=True)

        content_frame.columnconfigure(0, weight=0)
        content_frame.columnconfigure(1, weight=0)
        content_frame.columnconfigure(2, weight=1)
        content_frame.rowconfigure(0, weight=1)

        left_column = ttk.Frame(content_frame, style='TFrame')
        left_column.grid(row=0, column=0, sticky='ns', padx=8)
        left_column.rowconfigure(0, weight=0)
        left_column.rowconfigure(1, weight=0)
        left_column.columnconfigure(0, weight=0)

        stats_width = self.settings.get("ui.stats_outer_container_width", 300)
        stats_height = self.settings.get("ui.stats_outer_container_height", 400)
        content_frame.columnconfigure(0, minsize=stats_width + 20)

        stats_outer_container = ttk.LabelFrame(left_column, text="📊 СТАТЫ", padding=(10, 5), style='Stats.TLabelframe',
                                               width=stats_width, height=stats_height)
        stats_outer_container.grid(row=0, column=0, sticky='nw')
        stats_outer_container.grid_propagate(False)
        stats_outer_container.rowconfigure(0, weight=1)
        stats_outer_container.columnconfigure(0, weight=1)

        self.stats_canvas = tk.Canvas(stats_outer_container, bg=bg_color, highlightthickness=0)
        self.stats_scrollbar = ttk.Scrollbar(stats_outer_container, orient="vertical", command=self.stats_canvas.yview)
        self.stats_frame = ttk.Frame(self.stats_canvas, style="Stats.TFrame")
        self.stats_frame.bind("<Configure>",
                              lambda e: self.stats_canvas.configure(scrollregion=self.stats_canvas.bbox("all")))
        self.stats_canvas.create_window((0, 0), window=self.stats_frame, anchor="nw")
        self.stats_canvas.configure(yscrollcommand=self.stats_scrollbar.set)
        self.stats_canvas.grid(row=0, column=0, sticky='nsew')

        ttk.Label(left_column, image=self.assets.get("cats_bottom_left"), style='TLabel').grid(row=1, column=0, sticky='sw', pady=(10, 0))

        center_column = ttk.Frame(content_frame, style='TFrame');
        center_column.grid(row=0, column=1, sticky='n', padx=8, pady=(10,0))

        char_name = self.settings.get('game_mechanics.character_name', 'Уровень')
        self.character_level_widget = CharacterLevelWidget(center_column, self.game_manager,
                                                           self.assets.get("cats_top_center"), self.title_font,
                                                           char_name)
        self.character_level_widget.pack(pady=(0, 70))
        ttk.Label(center_column, text="💖 ПЕРКИ", font=self.header_font, anchor='center',
                  style='Transparent.TLabel').pack()
        self.perks_frame = ttk.Frame(center_column, style='Transparent.TFrame')
        self.perks_frame.pack(fill='x', pady=5)

        right_column = ttk.Frame(content_frame, style='TFrame')
        right_column.grid(row=0, column=2, sticky='nsew', padx=8)
        quests_frame = ttk.LabelFrame(right_column, text="📜 КВЕСТЫ", padding=10, style='Quest.TLabelframe')
        quests_frame.pack(fill='both', expand=True)

        self.quests_canvas = tk.Canvas(quests_frame, bg=bg_color, highlightthickness=0)
        self.quests_scrollbar = ttk.Scrollbar(quests_frame, orient="horizontal", command=self.quests_canvas.xview)
        self.quests_container = ttk.Frame(self.quests_canvas, style="Quest.TFrame")
        self.quests_container.bind("<Configure>",
                                   lambda e: self.quests_canvas.configure(scrollregion=self.quests_canvas.bbox("all")))
        self.quests_canvas.create_window((0, 0), window=self.quests_container, anchor="nw")
        self.quests_canvas.configure(xscrollcommand=self.quests_scrollbar.set)
        self.quests_canvas.pack(side='top', fill='both', expand=True)

        bottom_panel = ttk.Frame(main_container, style='TFrame')
        bottom_panel.pack(side='bottom', fill='x', pady=(10, 5), padx=10)

        self.stars_frame = ttk.Frame(main_container, style='Transparent.TFrame')

        self.stars_frame.pack(side='bottom', anchor='w', pady=(15, 0), padx=15)

    def update_scrollbar_visibility(self):
        school_count = len(self.game_manager.schools)
        if school_count < 3:
            self.stats_scrollbar.grid_remove()
            self.quests_scrollbar.pack_forget()
        else:
            self.stats_scrollbar.grid(row=0, column=1, sticky='ns')
            self.quests_scrollbar.pack(side='bottom', fill='x')

    def refresh_full_ui(self):
        for widget in self.stats_frame.winfo_children(): widget.destroy()
        self.school_widgets.clear()
        for widget in self.quests_container.winfo_children(): widget.destroy()
        self.quest_tier_widgets.clear()
        for widget in self.perks_frame.winfo_children(): widget.destroy()
        self.perk_widgets.clear()

        for name, school in self.game_manager.schools.items():
            school_widget = SchoolWidget(self.stats_frame, school, self.settings, self.default_font, self.bold_font,
                                         self.assets["heart_filled"], self.assets["heart_empty"])
            school_widget.pack(fill='x', pady=8, padx=10, anchor='n')
            self.school_widgets[name] = school_widget

        if self.game_manager.schools:
            minsize = self.settings.get("ui.quest_frame_minsize", 250)
            padding = self.settings.get("ui.quest_frame_internal_padding", 8)
            padx = self.settings.get("ui.quest_frame_external_padx", 10)
            pady = self.settings.get("ui.quest_frame_external_pady", 5)

            for i, (name, school) in enumerate(self.game_manager.schools.items()):
                self.quests_container.columnconfigure(i, weight=1, minsize=minsize, uniform="quest_cols")
                school_quests_frame = ttk.LabelFrame(self.quests_container, text=name, padding=padding,
                                                     style='QuestSchool.TLabelframe')
                school_quests_frame.grid(row=0, column=i, sticky='nsew', padx=padx, pady=pady)
                self.quest_tier_widgets[name] = {}
                for tier in sorted(school.quests.keys()):
                    tier_widget = QuestTierWidget(school_quests_frame, tier, school.quests[tier], self.game_manager,
                                                  self.default_font, self.italic_font, name,
                                                  school.tier_names.get(str(tier)))
                    tier_widget.pack(fill='x', pady=(5, 3), padx=5)
                    self.quest_tier_widgets[name][tier] = tier_widget

        if self.assets.get("perk_heart_unlocked") and self.assets.get("perk_heart_locked"):
            for level in range(1, 6):
                perk_text = self.settings.get(f"game_mechanics.perk_descriptions.{level}", f"Уровень {level}: ...")
                perk = PerkWidget(self.perks_frame, level, self.game_manager, self.assets["perk_heart_unlocked"],
                                  self.assets["perk_heart_locked"], self.default_font, text=perk_text)
                perk.pack(fill='x', pady=4)
                self.perk_widgets.append(perk)

        self.update_scrollbar_visibility()
        self.update_all_displays()
        self.refresh_stars_display()

    def refresh_stars_display(self):
        for widget in self.stars_frame.winfo_children():
            widget.destroy()

        if not self.settings.get("star_feature.enabled"): return

        awarded_star_keys = self.game_manager.awarded_stars
        star_configs = self.settings.get("star_feature.stars", {})
        max_stars = self.settings.get("star_feature.max_stars", 5)

        for i in range(max_stars):
            self.stars_frame.columnconfigure(i, weight=1)

        font = self.default_font

        for i, star_key in enumerate(awarded_star_keys):
            if star_key in star_configs:
                config = star_configs[star_key]
                image = self.assets.get(star_key)
                text = config["text"]
                if image:
                    star_widget = StarWidget(self.stars_frame, image, text, font, self.settings)
                    star_widget.grid(row=0, column=i, padx=2, sticky='n')

    def on_star_awarded(self, star_key: str):
        print(f"Получена новая звезда: {star_key}!")
        messagebox.showinfo("Новая звезда!", f"Вы получили звезду '{star_key}'!", parent=self.root)
        self.refresh_stars_display()

    def update_all_displays(self):
        for widget in self.school_widgets.values(): widget.update_display()
        for school_tiers in self.quest_tier_widgets.values():
            for widget in school_tiers.values(): widget.update_display()
        for widget in self.perk_widgets: widget.update_display()
        if self.character_level_widget: self.character_level_widget.update_display()

    def on_stat_updated(self, stat):
        self.game_manager.update_character_level()
        self.update_all_displays()

    def on_quest_updated(self, tier, idx, quest):
        self.update_all_displays()

    def quit_app(self):
        if self.settings.get("audio.enabled") and pygame.mixer.get_init():
            pygame.mixer.music.stop()
        self.root.destroy()

    def export_save(self):
        target_path = filedialog.asksaveasfilename(
            title="Экспортировать сохранение",
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            initialfile="my_game_save.json"
        )
        if not target_path: return

        if self.game_manager.export_game_state(target_path):
            messagebox.showinfo("Экспорт успешен", f"Сохранение успешно экспортировано в:\n{target_path}",
                                parent=self.root)
        else:
            messagebox.showerror("Ошибка", "Не удалось экспортировать файл сохранения.", parent=self.root)

    def import_save(self):
        source_path = filedialog.askopenfilename(
            title="Импортировать сохранение",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if not source_path: return

        if messagebox.askyesno("Подтверждение",
                               "Вы уверены, что хотите импортировать это сохранение?\nТекущий прогресс будет перезаписан.",
                               parent=self.root):
            if self.game_manager.import_game_state(source_path):
                self.game_manager.load_game_state()
                self.refresh_full_ui()
                messagebox.showinfo("Импорт успешен", "Сохранение успешно импортировано и загружено.", parent=self.root)
            else:
                messagebox.showerror("Ошибка", "Не удалось импортировать файл сохранения.", parent=self.root)

    def debug_reset(self):
        if messagebox.askyesno("Подтверждение", "Это действие удалит весь прогресс. Вы уверены?"):
            self.game_manager.reset_all()
            self.refresh_full_ui()

    def add_school_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Добавить школу")
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.geometry("450x650")
        dialog.resizable(False, False)
        frame = ttk.Frame(dialog, padding=15)
        frame.pack(fill="both", expand=True)

        ttk.Label(frame, text="Название школы:", font=self.bold_font).pack(pady=(0, 2), anchor='w')
        name_var = tk.StringVar()
        name_entry = ttk.Entry(frame, textvariable=name_var, font=self.default_font)
        name_entry.pack(pady=(0, 10), fill='x')
        name_entry.focus()

        ttk.Label(frame, text="Название панели уровня (н-р, 'Мастерство'):", font=self.bold_font).pack(pady=(5, 2),
                                                                                                       anchor='w')
        level_panel_name_var = tk.StringVar(value="Уровень")
        ttk.Entry(frame, textvariable=level_panel_name_var, font=self.default_font).pack(pady=(0, 10), fill='x')

        ttk.Label(frame, text="Количество статов (1-5):", font=self.bold_font).pack(pady=(5, 2), anchor='w')
        stat_count_var = tk.IntVar(value=3)
        stat_spinbox = ttk.Spinbox(frame, from_=1, to=5, textvariable=stat_count_var, font=self.default_font,
                                   width=5)
        stat_spinbox.pack(pady=(0, 10), anchor='w')

        ttk.Separator(frame, orient='horizontal').pack(fill='x', pady=10)
        ttk.Label(frame, text="Названия статов:", font=self.bold_font).pack(pady=(0, 5), anchor='w')
        stats_container = ttk.Frame(frame);
        stats_container.pack(fill='both', expand=True, pady=(0, 10))
        canvas = tk.Canvas(stats_container, highlightthickness=0);
        scrollbar = ttk.Scrollbar(stats_container, orient="vertical", command=canvas.yview);
        scrollable_frame = ttk.Frame(canvas)
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")));
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw");
        canvas.configure(yscrollcommand=scrollbar.set)
        canvas.pack(side="left", fill="both", expand=True);
        scrollbar.pack(side="right", fill="y")
        stat_entries = []

        def update_stat_fields(*args):
            for widget in scrollable_frame.winfo_children(): widget.destroy()
            stat_entries.clear()
            for i in range(stat_count_var.get()):
                f = ttk.Frame(scrollable_frame);
                f.pack(fill='x', pady=2);
                ttk.Label(f, text=f"Стат {i + 1}:", width=10, font=self.default_font).pack(side='left')
                var = tk.StringVar();
                entry = ttk.Entry(f, textvariable=var, font=self.default_font);
                entry.pack(side='left', fill='x', expand=True, padx=(5, 0));
                stat_entries.append(var)
                if i == 0: entry.focus()

        stat_count_var.trace('w', update_stat_fields);
        update_stat_fields()

        def add_school():
            school_name = name_var.get().strip();
            level_panel_name = level_panel_name_var.get().strip() or "Уровень"
            if not school_name or not level_panel_name: messagebox.showerror("Ошибка", "Введите название школы!",
                                                                             parent=dialog); return
            if school_name in self.game_manager.schools: messagebox.showerror("Ошибка",
                                                                              f"Школа '{school_name}' уже существует.",
                                                                              parent=dialog); return
            stat_names = [var.get().strip() for var in stat_entries]
            if not all(stat_names): messagebox.showerror("Ошибка", "Все названия статов должны быть заполнены.",
                                                         parent=dialog); return
            if len(set(stat_names)) != len(stat_names): messagebox.showerror("Ошибка",
                                                                             "Названия статов не должны повторяться.",
                                                                             parent=dialog); return
            self.game_manager.add_school(school_name, stat_names, level_panel_name);
            self.refresh_full_ui();
            dialog.destroy()

        button_frame = ttk.Frame(frame, style='TFrame');
        button_frame.pack(side='bottom', fill='x', pady=(10, 0))
        ttk.Button(button_frame, text="Добавить", command=add_school).pack(side='right')
        ttk.Button(button_frame, text="Отмена", command=dialog.destroy).pack(side='right', padx=(0, 10))

    def add_quest_dialog(self):
        if not self.game_manager.schools: messagebox.showinfo("Информация", "Сначала добавьте хотя бы одну школу.",
                                                              parent=self.root); return
        dialog = tk.Toplevel(self.root);
        dialog.title("Добавить квест");
        dialog.transient(self.root);
        dialog.grab_set()
        frame = ttk.Frame(dialog, padding=15);
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Название квеста:").pack(anchor='w');
        quest_name_var = tk.StringVar();
        ttk.Entry(frame, textvariable=quest_name_var).pack(fill='x', pady=5)
        ttk.Label(frame, text="Школа:").pack(anchor='w');
        school_var = tk.StringVar();
        school_combo = ttk.Combobox(frame, textvariable=school_var, values=list(self.game_manager.schools.keys()),
                                    state='readonly');
        school_combo.pack(fill='x', pady=5)
        ttk.Label(frame, text="Привязка к стату:").pack(anchor='w');
        stat_var = tk.StringVar();
        stat_combo = ttk.Combobox(frame, textvariable=stat_var, state='readonly');
        stat_combo.pack(fill='x', pady=5)

        def update_stats_for_school(*args):
            school_name = school_var.get();
            stats = self.game_manager.get_stat_custom_names_for_school(school_name);
            stat_combo['values'] = stats
            if stats: stat_combo.current(0)

        school_combo.bind('<<ComboboxSelected>>', update_stats_for_school)
        if list(self.game_manager.schools.keys()): school_combo.current(0); update_stats_for_school()
        ttk.Label(frame, text="Тир квеста (1-5):").pack(anchor='w');
        tier_var = tk.IntVar(value=1);
        ttk.Combobox(frame, textvariable=tier_var, values=[1, 2, 3, 4, 5], state='readonly').pack(fill='x', pady=5)

        def add_quest():
            name = quest_name_var.get().strip();
            school = school_var.get();
            stat = stat_var.get();
            tier = tier_var.get()
            if not all([name, school, stat]): messagebox.showerror("Ошибка", "Заполните все поля",
                                                                   parent=dialog); return
            self.game_manager.add_quest_to_school(school, tier, Quest(name, stat, tier));
            self.refresh_full_ui();
            dialog.destroy()

        ttk.Button(frame, text="Добавить", command=add_quest).pack(pady=10)