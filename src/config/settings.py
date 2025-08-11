# -*- coding: utf-8 -*-
import json
import os
import sys
from typing import Dict, Any

def resource_path(relative_path: str) -> str:
    """
    Возвращает абсолютный путь к ресурсу. Работает как для режима разработки,
    так и для собранного в один файл приложения (PyInstaller).
    """
    try:
        # PyInstaller создает временную папку _MEIPASS и помещает туда ресурсы
        base_path = sys._MEIPASS
    except Exception:
        # В обычном режиме используем путь к основному файлу проекта
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)


class Settings:
    """Класс для управления настройками приложения."""

    def __init__(self):
        self.config_file = "config.json"
        self.load_default_settings()
        self.load_from_file()

    def load_default_settings(self):
        """Загружает настройки по умолчанию."""
        self.settings = {
            # ==================================================================
            # ОСНОВНЫЕ НАСТРОЙКИ
            # ==================================================================
            "debug": True,                      # Включает/выключает режим отладки (показывает доп. кнопки)
            "save_file": "game_state.json",     # Имя файла для сохранения прогресса игры

            # ======tttttttttttttttttttttttttttttttttttt============================================================
            # НАСТРОЙКИ ОКНА
            # ==================================================================
            "window": {
                "title": "Невероятные приключения Бибы и Бобы",
                "geometry": "1920x1080",
                "fullscreen": True,
                "resizable_w": True,
                "resizable_h": True
            },

            # ==================================================================
            # НАСТРОЙКИ АУДИО
            # ==================================================================
            "audio": {
                "enabled": True,                # Включить или выключить фоновую музыку
                "music_file": "assets/audio/background_music.mp3", # Путь к MP3 файлу в папке assets
                "volume": 0.05,                  # Громкость музыки (от 0.0 до 1.0)
                "autoplay": True                # Начинать воспроизведение при запуске игры
            },

            # ==================================================================
            # НАСТРОЙКИ ИНТЕРФЕЙСА (UI)
            # ==================================================================
            "ui": {
                # --- Шрифты ---
                # Теперь все шрифты загружаются из папки assets/fonts/
                "fonts": {
                    "default": {
                        "path": "assets/fonts/segoeui.ttf",
                        "name": "Segoe UI"
                    },
                    "bold": {
                        "path": "assets/fonts/segoeuib.ttf",
                        "name": "Segoe UI Bold"
                    },
                    "italic": {
                        "path": "assets/fonts/segoeuii.ttf",
                        "name": "Segoe UI Italic"
                    },
                    "header": {
                        "path": "assets/fonts/seguisb.ttf",
                        "name": "Segoe UI Semibold"
                    },
                    "title": {
                        "path": "assets/fonts/Lady Marmalade.otf",
                        "name": "Lady Marmalade"
                    }
                },
                "font_sizes": {
                    "default": 7,
                    "bold": 8,
                    "italic": 7,
                    "title": 20,
                    "header": 11
                },

                # --- Цвета ---
                "main_background_color": "#ffe4e1",
                "card_background_color": "#fff0f5",
                "progress_bar_color": "#ffc0cb",

                # --- Размеры и отступы ---
                "school_progressbar_thickness": 4,
                "quest_frame_minsize": 250,
                "quest_frame_internal_padding": 8,
                "quest_frame_external_padx": 10,
                "quest_frame_external_pady": 5,
                "stats_outer_container_width": 285,
                "stats_outer_container_height": 400
            },

            # ==================================================================
            # АССЕТЫ (ИЗОБРАЖЕНИЯ)
            # ==================================================================
            "assets": {
                # Формат: "имя_ассета": ["путь/к/файлу.png", (ширина, высота)]
                "images": {
                    "heart_filled": ["assets/images/heart2_unlocked.png", [22, 22]],
                    "heart_empty": ["assets/images/heart2_locked.png", [22, 22]],
                    "perk_heart_unlocked": ["assets/images/heart_unlocked.png", [45, 45]],
                    "perk_heart_locked": ["assets/images/heart_locked.png", [45, 45]],
                    "cat_header": ["assets/images/cat_header.png", [120, 80]],
                    "cats_top_center": ["assets/images/cats_top_center.png", [270, 270]],
                    "cats_bottom_left": ["assets/images/cats_bottom_left.png", [280, 368]]
                }
            },


            # ==================================================================
            # ИГРОВЫЕ МЕХАНИКИ
            # ==================================================================
            "game_mechanics": {
                "max_level": 5,
                "character_name": "Уровень",
                "tier_xp": {
                    "1": 5, "2": 10, "3": 15, "4": 20, "5": 25
                },
                "level_xp_requirements": {
                    "1": 50, "2": 75, "3": 100, "4": 125, "5": 150
                },
                "perk_descriptions": {
                    "1": "-Начало пути\n+10 к выносливости\n+5% к восстановлению здоровья.",
                    "2": "-Уверенность в себе\n+20 к уверенности\n+5% к скорости передвижения.",
                    "3": "-Раскрытие потенциала\n+15% к силе атаки\n+10 к максимальной энергии.",
                    "4": "-Сияние мастерства\n+25% к критическому урону\n+10% к скорости перезарядки навыков.",
                    "5": "-Легендарный герой\n+50 к всем основным характеристикам\n+20% к урону против боссов."
                }
            }
        }

    def load_from_file(self):
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded_settings = json.load(f)
                    self.merge_settings(loaded_settings)
            except Exception as e:
                print(f"Ошибка загрузки настроек: {e}")

    def save_to_file(self):
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"Ошибка сохранения настроек: {e}")

    def merge_settings(self, loaded_settings: Dict[str, Any]):
        def merge_dict(target: Dict, source: Dict):
            for key, value in source.items():
                if key in target and isinstance(value, dict) and isinstance(target[key], dict):
                    merge_dict(target[key], value)
                else:
                    target[key] = value

        merge_dict(self.settings, loaded_settings)

    def get(self, key_path: str, default=None):
        keys = key_path.split('.')
        value = self.settings
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                # Специальная обработка для ключей tier_xp и level_xp_requirements
                if keys[0] == 'game_mechanics' and len(keys) > 1:
                     value = self.settings.get("game_mechanics", {})
                     sub_value = value.get(keys[1], {})
                     if isinstance(sub_value, dict):
                         return sub_value.get(keys[2], default)
                return default
        return value


    def set(self, key_path: str, value: Any):
        keys = key_path.split('.')
        target = self.settings
        for key in keys[:-1]:
            target = target.setdefault(key, {})
        target[keys[-1]] = value
        self.save_to_file()