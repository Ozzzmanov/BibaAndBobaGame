# -*- coding: utf-8 -*-
import json
import os
import sys
from typing import Dict, Any


def resource_path(relative_path: str) -> str:

    try:
        # Для PyInstaller bundle используется временная папка _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        # Для обычного запуска используется текущая директория
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class Settings:

    def __init__(self):
        self.config_file = "config.json"
        self.load_default_settings()
        self.load_from_file()

    def scale_ui_for_resolution(self, current_screen_height: int):

        # Проверяем, включено ли масштабирование
        if not self.settings.get("ui", {}).get("scaling_enabled", True):
            return

        # Рассчитываем коэффициент масштабирования относительно 1080p
        base_height = 1080.0
        scale_factor = current_screen_height / base_height

        # Если разница минимальная, не масштабируем
        if abs(scale_factor - 1.0) < 0.05:
            return

        print(f"Масштабирование UI с коэффициентом: {scale_factor:.2f}")

        # Масштабируем размеры шрифтов
        font_sizes = self.settings.get("ui", {}).get("font_sizes", {})
        for key, size in font_sizes.items():
            font_sizes[key] = max(1, int(round(size * scale_factor)))

        # Масштабируем UI метрики
        ui_metrics = self.settings.get("ui", {})
        ui_keys_to_scale = [
            "school_progressbar_thickness",  # Толщина прогресс-барров школ
            "quest_frame_minsize",  # Минимальный размер фрейма квестов
            "quest_frame_internal_padding",  # Внутренние отступы фрейма квестов
            "quest_frame_external_padx",  # Внешние горизонтальные отступы фрейма квестов
            "quest_frame_external_pady",  # Внешние вертикальные отступы фрейма квестов
            "stats_outer_container_width",  # Ширина контейнера статистики
            "stats_outer_container_height",  # Высота контейнера статистики
            "perk_text_wraplength",  # Длина переноса текста перков
            "quest_button_ipady",  # Внутренние вертикальные отступы кнопок квестов
            "quest_button_ipadx"  # Внутренние горизонтальные отступы кнопок квестов
        ]
        for key in ui_keys_to_scale:
            if key in ui_metrics:
                ui_metrics[key] = max(1, int(round(ui_metrics[key] * scale_factor)))

        # Масштабируем размеры изображений
        images = self.settings.get("assets", {}).get("images", {})
        for asset_name, asset_data in images.items():
            if isinstance(asset_data, list) and len(asset_data) == 2 and isinstance(asset_data[1], list):
                size = asset_data[1]
                asset_data[1] = [max(1, int(round(s * scale_factor))) for s in size]

        # Масштабируем размер изображений звезд
        star_feature = self.settings.get("star_feature", {})
        if "image_size" in star_feature:
            size = star_feature["image_size"]
            star_feature["image_size"] = [max(1, int(round(s * scale_factor))) for s in size]

        # Масштабируем отступы звезд
        star_paddings = self.settings.get("star_feature", {}).get("paddings", {})
        for key in star_paddings.keys():
            pad_value = star_paddings[key]
            if isinstance(pad_value, (list, tuple)):
                star_paddings[key] = tuple(max(0, int(round(p * scale_factor))) for p in pad_value)
            else:
                star_paddings[key] = max(0, int(round(pad_value * scale_factor)))

        # Масштабируем размер шрифта текста звезд
        if "text_font_size" in star_feature:
            star_feature["text_font_size"] = max(1, int(round(star_feature["text_font_size"] * scale_factor)))

    def load_default_settings(self):
        """Загружает настройки по умолчанию."""
        self.settings = {
            # Режим отладки - включает дополнительные кнопки в интерфейсе
            "debug": True,

            # Файл для сохранения прогресса игры
            "save_file": "game_state.json",

            # Настройки главного окна приложения
            "window": {
                "title": "Невероятные приключения Бибы и Бобы",  # Заголовок окна
                "geometry": "1920x1080",  # Размер окна по умолчанию
                "fullscreen": True,  # Запуск в полноэкранном режиме
                "resizable_w": True,  # Возможность изменения ширины окна
                "resizable_h": True  # Возможность изменения высоты окна
            },

            # Настройки аудио
            "audio": {
                "enabled": True,  # Включение звука
                "music_file": "assets/audio/background_music.mp3",  # Путь к фоновой музыке
                "volume": 0.05,  # Громкость (0.0-1.0)
                "autoplay": True  # Автоматическое воспроизведение при запуске
            },

            # Настройки пользовательского интерфейса
            "ui": {
                "scaling_enabled": False,  # Включение автоматического масштабирования UI !!  DEBUG !!

                # Конфигурация шрифтов
                "fonts": {
                    "default": {"path": "assets/fonts/segoeui.ttf", "name": "Segoe UI"},  # Основной шрифт
                    "bold": {"path": "assets/fonts/segoeuib.ttf", "name": "Segoe UI Bold"},  # Жирный шрифт
                    "italic": {"path": "assets/fonts/segoeuii.ttf", "name": "Segoe UI Italic"},  # Курсивный шрифт
                    "header": {"path": "assets/fonts/seguisb.ttf", "name": "Segoe UI Semibold"},  # Шрифт заголовков
                    "title": {"path": "assets/fonts/Lady Marmalade.otf", "name": "Lady Marmalade"}
                    # Шрифт главного заголовка
                },

                # Размеры шрифтов в пикселях
                "font_sizes": {
                    "default": 8,  # Основной текст
                    "bold": 9,  # Жирный текст
                    "italic": 8,  # Курсивный текст
                    "title": 22,  # Главный заголовок
                    "header": 12  # Заголовки разделов
                },

                # Цветовая схема
                "main_background_color": "#ffe4e1",  # Основной цвет фона (светло-розовый)
                "card_background_color": "#fff0f5",  # Цвет фона карточек (бледно-розовый)
                "progress_bar_color": "#ffc0cb",  # Цвет прогресс-баров (розовый)

                # Размеры UI элементов
                "school_progressbar_thickness": 5,  # Толщина прогресс-баров школ
                "quest_frame_minsize": 250,  # Минимальная ширина колонки квестов
                "quest_frame_internal_padding": 8,  # Внутренние отступы в рамках квестов
                "quest_frame_external_padx": 10,  # Внешние горизонтальные отступы рамок квестов
                "quest_frame_external_pady": 5,  # Внешние вертикальные отступы рамок квестов
                "stats_outer_container_width": 285,  # Ширина панели статистики
                "stats_outer_container_height": 400,  # Высота панели статистики
                "perk_text_wraplength": 220,  # Максимальная ширина текста перков до переноса
                "quest_button_ipady": 2,  # Внутренние вертикальные отступы кнопок квестов
                "quest_button_ipadx": 5,  # Внутренние горизонтальные отступы кнопок квестов
            },

            # Настройки ресурсов (изображения, звуки и т.д.)
            "assets": {
                "images": {
                    # Формат: "название": ["путь_к_файлу", [ширина, высота]]
                    "heart_filled": ["assets/images/heart2_unlocked.png", [22, 22]],
                    "heart_empty": ["assets/images/heart2_locked.png", [22, 22]],  # Пустое сердечко (закрытый уровень)
                    "perk_heart_unlocked": ["assets/images/heart_unlocked.png", [45, 45]],  # Сердечко открытого перка
                    "perk_heart_locked": ["assets/images/heart_locked.png", [45, 45]],  # Сердечко закрытого перка
                    "cat_header": ["assets/images/cat_header.png", [120, 80]],  # Котик в заголовке
                    "cats_top_center": ["assets/images/cats_top_center.png", [270, 270]],  # Котики в центре сверху
                    "cats_bottom_left": ["assets/images/cats_bottom_left.png", [280, 368]]  # Котики внизу слева
                }
            },

            # Настройки системы звезд (достижений)
            "star_feature": {
                "enabled": True,  # Включение системы звезд
                "max_stars": 5,  # Максимальное количество различных звезд

                # Шансы получения звезды за завершение квеста по тирам (0.0-1.0)
                "chance_per_tier": {
                    "1": 0.10,  # 10% для тира 1
                    "2": 0.15,  # 15% для тира 2
                    "3": 0.20,  # 20% для тира 3
                    "4": 0.25,  # 25% для тира 4
                    "5": 0.50  # 50% для тира 5
                },

                # Конфигурация различных типов звезд
                "stars": {
                    "star_1": {"image": "assets/images/star_1.png", "text": "Желание!"},
                    "star_2": {"image": "assets/images/star_2.png", "text": "Удача!"},
                    "star_3": {"image": "assets/images/star_3.png", "text": "Мечта!"},
                    "star_4": {"image": "assets/images/star_4.png", "text": "Воля!"},
                    "star_5": {"image": "assets/images/star_5.png", "text": "Победа!"}
                },

                # Размер изображений звезд [ширина, высота]
                "image_size": [60, 60],

                # Размер шрифта для текста звезд
                "text_font_size": 10,

                # Настройки отступов для элементов звезд
                "paddings": {
                    "image_padx": 20,  # Горизонтальные отступы для изображения звезды
                    "image_pady": (0, 0),  # Вертикальные отступы для изображения звезды (верх, низ)
                    "text_padx": 0,  # Горизонтальные отступы для текста звезды
                    "text_pady": (2, 0)  # Вертикальные отступы для текста звезды (2 пикселя сверху, 0 снизу)
                }
            },

            # Игровые механики
            "game_mechanics": {
                "enable_tier_locking": True,  # Включить(True)/выключить(False) блокировку тиров по уровню мастерства
                "max_level": 5,  # Максимальный уровень персонажа
                "character_name": "Уровень",  # Название для отображения уровня персонажа

                # Количество опыта, получаемого за завершение квеста каждого тира
                "tier_xp": {
                    "1": 5,  # За квест 1 тира
                    "2": 10,  # За квест 2 тира
                    "3": 15,  # За квест 3 тира
                    "4": 20,  # За квест 4 тира
                    "5": 25  # За квест 5 тира
                },

                # Требования опыта для достижения каждого уровня
                "level_xp_requirements": {
                    "1": 50,  # Для достижения 1 уровня
                    "2": 75,  # Для достижения 2 уровня
                    "3": 100,  # Для достижения 3 уровня
                    "4": 125,  # Для достижения 4 уровня
                    "5": 150  # Для достижения 5 уровня (максимальный)
                },

                # Описания перков для каждого уровня
                "perk_descriptions": {
                    "1": "-Начало пути\n+10 к выносливости",
                    "2": "-Уверенность в себе\n+20 к уверенности",
                    "3": "-Раскрытие потенциала\n+15% к силе атаки",
                    "4": "-Сияние мастерства\n+25% к критическому урону",
                    "5": "-Легендарный герой\n+50 к всем характеристикам"
                }
            }
        }

    def load_from_file(self):
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    self.merge_settings(json.load(f))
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
                return default
        return value

    def set(self, key_path: str, value: Any):
        keys = key_path.split('.')
        target = self.settings
        for key in keys[:-1]:
            target = target.setdefault(key, {})
        target[keys[-1]] = value
        self.save_to_file()