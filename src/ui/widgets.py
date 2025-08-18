# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import ttk
from typing import List

from src.models.game_models import School, Quest, GameManager

class SchoolWidget(ttk.LabelFrame):
    def __init__(self, master, school: School, settings, default_font, bold_font, heart_filled_img, heart_empty_img):
        super().__init__(master, text=school.name, style='TLabelframe')
        self.school, self.settings, self.default_font, self.bold_font, self.heart_filled, self.heart_empty = school, settings, default_font, bold_font, heart_filled_img, heart_empty_img
        self.stat_widgets = []
        self.columnconfigure(1, weight=1)
        for i, stat in enumerate(self.school.stats):
            ttk.Label(self, text=stat.get_display_name(), font=self.default_font, style='QuestCard.TLabel').grid(row=i, column=0, sticky='w', padx=5, pady=2)
            progress_frame = ttk.Frame(self, style='QuestCard.TFrame'); progress_frame.grid(row=i, column=1, sticky='ew', padx=5); progress_frame.columnconfigure(0, weight=1)
            progress_bar = ttk.Progressbar(progress_frame, orient='horizontal', mode='determinate', style='Stat.Horizontal.TProgressbar'); progress_bar.grid(row=0, column=0, sticky='ew')
            xp_label = tk.Label(progress_frame, text="", font=self.default_font, bg=self.settings.get("ui.card_background_color"), fg="#5d4a4a"); xp_label.grid(row=0, column=0, sticky='e', padx=5)
            level_frame = ttk.Frame(self, style='QuestCard.TFrame'); level_frame.grid(row=i, column=2, sticky='e', padx=(5, 10))
            level_label = ttk.Label(level_frame, text=f"Lvl: {stat.level}", font=self.default_font, style='QuestCard.TLabel'); level_label.pack()
            self.stat_widgets.append({'progress': progress_bar, 'xp_label': xp_label, 'level_label': level_label})
        mastery_frame = ttk.Frame(self, style='QuestCard.TFrame', padding=(5, 3)); mastery_frame.grid(row=len(self.school.stats), column=0, columnspan=3, sticky='ew', pady=(10, 2), padx=5); mastery_frame.columnconfigure(1, weight=1)
        ttk.Label(mastery_frame, text=f"{self.school.level_panel_name}:", font=self.bold_font, style='QuestCard.TLabel').grid(row=0, column=0, sticky='w')
        self.mastery_level_label = ttk.Label(mastery_frame, text="", font=self.bold_font, style='QuestCard.TLabel'); self.mastery_level_label.grid(row=0, column=1, sticky='e', padx=5)
        self.mastery_hearts_label = ttk.Label(mastery_frame, style='QuestCard.TLabel'); self.mastery_hearts_label.grid(row=0, column=2, sticky='e')
        self.update_display()
    def update_display(self):
        for i, stat in enumerate(self.school.stats):
            widgets = self.stat_widgets[i]
            widgets['progress']['maximum'], widgets['progress']['value'] = stat.max_xp, stat.xp
            widgets['xp_label']['text'], widgets['level_label']['text'] = f"{stat.xp}/{stat.max_xp}", f"Lvl: {stat.level}"
        self.school.update_mastery_level(); self.mastery_level_label.configure(text=str(self.school.mastery_level))
        for widget in self.mastery_hearts_label.winfo_children(): widget.destroy()
        for i in range(self.settings.get("game_mechanics.max_level", 5)):
            img = self.heart_filled if i < self.school.mastery_level else self.heart_empty
            tk.Label(self.mastery_hearts_label, image=img, bg=self.settings.get("ui.card_background_color")).pack(side='left')

class QuestTierWidget(ttk.Frame):
    def __init__(self, master, tier: int, quests: List[Quest], game_manager: GameManager, default_font, italic_font, school_name: str, tier_name: str):
        super().__init__(master, style='QuestCard.TFrame')
        self.tier, self.quests, self.game_manager, self.school_name, self.settings = tier, quests, game_manager, school_name, game_manager.settings
        ttk.Label(self, text=tier_name or f"Тир {tier}", font=italic_font, style='QuestCard.TLabel').pack(anchor='w', padx=5, pady=(0, 3))
        for idx, quest in enumerate(quests):
            quest_frame = ttk.Frame(self, style='QuestCard.TFrame'); quest_frame.pack(fill='x', expand=True, pady=1, padx=2)
            quest_button = ttk.Button(quest_frame, text=quest.get_display_text(self.settings), command=lambda t=tier, i=idx: self.game_manager.click_quest(t, i, self.school_name))
            quest_button.pack(fill='both', expand=True, ipady=self.settings.get("ui.quest_button_ipady"), ipadx=self.settings.get("ui.quest_button_ipadx"))
        self.update_display()
    def update_display(self):
        # Получаем значение настройки. Если его нет, по умолчанию считаем, что блокировка включена (True).
        locking_enabled = self.settings.get("game_mechanics.enable_tier_locking", True)

        is_unlocked = True
        if locking_enabled:
            # Если блокировка включена в настройках, применяем старую логику
            is_unlocked = self.tier <= self.game_manager.schools[self.school_name].mastery_level + 1

        for child in self.winfo_children():
            if isinstance(child, ttk.Frame):
                for button in child.winfo_children():
                    if isinstance(button, ttk.Button):
                        button.config(state=tk.NORMAL if is_unlocked else tk.DISABLED)

class PerkWidget(ttk.Frame):
    def __init__(self, master, level, game_manager, unlocked_img, locked_img, font, **kwargs):
        super().__init__(master, style='Transparent.TFrame')
        self.level, self.game_manager, self.unlocked_img, self.locked_img, self.font, self.text = level, game_manager, unlocked_img, locked_img, font, kwargs.get("text", "")
        self.columnconfigure(1, weight=1)
        self.icon_label = ttk.Label(self, style='Transparent.TLabel'); self.icon_label.grid(row=0, column=0, padx=(0, 10))
        wraplength = self.game_manager.settings.get("ui.perk_text_wraplength", 220)
        self.text_label = ttk.Label(self, text=self.text, font=self.font, style='Transparent.TLabel', wraplength=wraplength); self.text_label.grid(row=0, column=1, sticky='w')
        self.update_display()
    def update_display(self):
        is_unlocked = self.game_manager.character_level >= self.level
        self.icon_label.config(image=self.unlocked_img if is_unlocked else self.locked_img)
        self.text_label.config(foreground="#4b3a3a" if is_unlocked else "#9a8a8a")

class CharacterLevelWidget(ttk.Frame):
    def __init__(self, parent, game_manager, image, title_font, text):
        super().__init__(parent, style='Transparent.TFrame')
        self.game_manager = game_manager
        self.image_label = ttk.Label(self, image=image, style='Transparent.TLabel'); self.image_label.pack(pady=5)
        level_container = ttk.Frame(self, style='Transparent.TFrame'); level_container.pack(pady=5)
        self.level_var = tk.StringVar(value=str(self.game_manager.character_level))
        ttk.Label(level_container, text=f"{text}: ", font=title_font, style='Transparent.TLabel').pack(side='left')
        ttk.Label(level_container, textvariable=self.level_var, font=title_font, style='Transparent.TLabel').pack(side='left')
    def update_display(self): self.level_var.set(str(self.game_manager.character_level))

class StarWidget(ttk.Frame):
    def __init__(self, master, star_image, star_text, font, settings):
        super().__init__(master, style='Transparent.TFrame')

        image_padx = settings.get("star_feature.paddings.image_padx", 0)
        image_pady = settings.get("star_feature.paddings.image_pady", 0)
        text_padx = settings.get("star_feature.paddings.text_padx", 0)
        text_pady = settings.get("star_feature.paddings.text_pady", (2, 0))

        star_text_font_size = settings.get("star_feature.text_font_size", font.actual("size"))

        star_text_font = font.copy()
        star_text_font.config(size=star_text_font_size)

        ttk.Label(self, image=star_image, style='Transparent.TLabel').pack(padx=image_padx, pady=image_pady)
        ttk.Label(self, text=star_text, font=star_text_font, style='Transparent.TLabel').pack(padx=text_padx,
                                                                                              pady=text_pady)