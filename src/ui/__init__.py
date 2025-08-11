# src/ui/__init__.py
"""
Модуль пользовательского интерфейса
"""

from .main_window import MainWindow
from .widgets import SchoolWidget, QuestTierWidget

__all__ = [
    'MainWindow',
    'SchoolWidget',
    'QuestTierWidget',
]