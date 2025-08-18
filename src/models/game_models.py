# -*- coding: utf-8 -*-
import os
import json
import shutil
import random
from typing import List, Dict, Optional, Callable

class Stat:
    def __init__(self, name: str, school_name: str = "", custom_name: str = ""):
        self.name = name
        self.school_name = school_name
        self.custom_name = custom_name or name
        self.level = 0
        self.xp = 0
        self.max_xp = 50

    def add_xp(self, amount: int, settings):
        self.xp += amount
        max_level = settings.get("game_mechanics.max_level", 5)
        while self.xp >= self.max_xp and self.level < max_level:
            self.xp -= self.max_xp
            self.level += 1
            level_requirements = settings.get("game_mechanics.level_xp_requirements", {})
            next_level_key = str(self.level + 1)
            if next_level_key in level_requirements:
                self.max_xp = level_requirements[next_level_key]

    def get_display_name(self) -> str:
        return self.custom_name

    def to_dict(self) -> dict:
        return {
            "name": self.name, "school_name": self.school_name, "custom_name": self.custom_name,
            "level": self.level, "xp": self.xp, "max_xp": self.max_xp
        }

    @classmethod
    def from_dict(cls, data: dict):
        stat = cls(data["name"], data.get("school_name", ""), data.get("custom_name", ""))
        stat.level = data["level"]
        stat.xp = data["xp"]
        stat.max_xp = data["max_xp"]
        return stat


class Quest:
    def __init__(self, name: str, stat_binding: Optional[str] = None, tier: int = 1):
        self.name = name
        self.stat_binding = stat_binding
        self.tier = tier

    def get_display_text(self, settings) -> str:
        xp_value = settings.get(f"game_mechanics.tier_xp.{self.tier}", 10)
        if self.stat_binding:
            return f"{self.name} ({self.stat_binding} +{xp_value} xp)"
        return f"{self.name} (+{xp_value} xp)"

    def to_dict(self) -> dict:
        return {"name": self.name, "stat_binding": self.stat_binding, "tier": self.tier}

    @classmethod
    def from_dict(cls, data: dict):
        return cls(data["name"], data.get("stat_binding"), data.get("tier", 1))


class School:
    def __init__(self, name: str, stat_names: List[str] = None, level_panel_name: str = "Уровень"):
        self.name = name
        self.stats: List[Stat] = []
        self.quests: Dict[int, List[Quest]] = {i: [] for i in range(1, 6)}
        self.tier_names: Dict[int, str] = {}
        self.mastery_level = 0
        self.level_panel_name = level_panel_name
        if stat_names:
            for stat_name in stat_names:
                self.stats.append(Stat(f"{name} - {stat_name}", name, stat_name))

    def update_mastery_level(self):
        if not self.stats:
            self.mastery_level = 0
            return
        self.mastery_level = min(stat.level for stat in self.stats)

    def get_stat_by_name(self, stat_name: str) -> Optional[Stat]:
        for stat in self.stats:
            if stat.name == stat_name or stat.custom_name == stat_name:
                return stat
        return None

    def to_dict(self) -> dict:
        return {
            "name": self.name, "level_panel_name": self.level_panel_name,
            "stats": [s.to_dict() for s in self.stats],
            "quests": {str(t): [q.to_dict() for q in qs] for t, qs in self.quests.items()},
            "tier_names": self.tier_names, "mastery_level": self.mastery_level
        }

    @classmethod
    def from_dict(cls, data: dict):
        school = cls(data["name"], level_panel_name=data.get("level_panel_name", "Уровень"))
        school.stats = [Stat.from_dict(s) for s in data.get("stats", [])]
        school.quests = {int(t): [Quest.from_dict(q) for q in qs] for t, qs in data.get("quests", {}).items()}
        school.tier_names = data.get("tier_names", {})
        school.mastery_level = data.get("mastery_level", 0)
        return school


class GameManager:
    def __init__(self, settings):
        self.settings = settings
        self.schools: Dict[str, School] = {}
        self.character_level = 0
        self.awarded_stars: List[str] = []
        self.last_awarded_star: Optional[str] = None
        self.on_stat_updated: Optional[Callable] = None
        self.on_quest_updated: Optional[Callable] = None
        self.on_star_awarded: Optional[Callable] = None
        self.load_game_state()

    def click_quest(self, tier: int, quest_idx: int, school_name: str):
        school = self.schools.get(school_name)
        if not school or tier not in school.quests or quest_idx >= len(school.quests[tier]):
            return

        quest = school.quests[tier][quest_idx]
        xp_value = self.settings.get(f"game_mechanics.tier_xp.{tier}", 10)

        if quest.stat_binding and (stat := school.get_stat_by_name(quest.stat_binding)):
            stat.add_xp(xp_value, self.settings)
            school.update_mastery_level()
            if self.on_stat_updated: self.on_stat_updated(stat)

        self.update_character_level()
        self.try_award_star(tier)

        if self.on_quest_updated: self.on_quest_updated(tier, quest_idx, quest)
        self.save_game_state()

    def try_award_star(self, tier: int):
        if not self.settings.get("star_feature.enabled", False): return
        max_stars = self.settings.get("star_feature.max_stars", 5)
        if len(self.awarded_stars) >= max_stars: return

        chance = self.settings.get(f"star_feature.chance_per_tier.{tier}", 0.0)
        if random.random() < chance:
            all_star_keys = list(self.settings.get("star_feature.stars", {}).keys())
            available_stars = [s for s in all_star_keys if s not in self.awarded_stars]

            if self.last_awarded_star in available_stars and len(available_stars) > 1:
                available_stars.remove(self.last_awarded_star)

            if available_stars:
                new_star = random.choice(available_stars)
                self.awarded_stars.append(new_star)
                self.last_awarded_star = new_star
                if self.on_star_awarded:
                    self.on_star_awarded(new_star)

    def update_character_level(self):
        self.character_level = min(s.mastery_level for s in self.schools.values()) if self.schools else 0

    def save_game_state(self):
        state = {
            "schools": {n: s.to_dict() for n, s in self.schools.items()},
            "character_level": self.character_level,
            "awarded_stars": self.awarded_stars,
            "last_awarded_star": self.last_awarded_star,
        }
        with open(self.settings.get("save_file"), "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)

    def load_game_state(self):
        save_file = self.settings.get("save_file")
        if not os.path.exists(save_file): return
        try:
            with open(save_file, "r", encoding="utf-8") as f:
                state = json.load(f)
            self.schools = {n: School.from_dict(d) for n, d in state.get("schools", {}).items()}
            self.character_level = state.get("character_level", 0)
            self.awarded_stars = state.get("awarded_stars", [])
            self.last_awarded_star = state.get("last_awarded_star", None)
        except Exception as e:
            print(f"Ошибка загрузки игры: {e}")

    def add_school(self, name: str, stat_names: List[str], level_panel_name: str):
        if name not in self.schools:
            self.schools[name] = School(name, stat_names, level_panel_name)
            self.save_game_state()

    def add_quest_to_school(self, school_name: str, tier: int, quest: Quest):
        if school_name in self.schools and tier in self.schools[school_name].quests:
            self.schools[school_name].quests[tier].append(quest)
            self.save_game_state()

    def export_game_state(self, target_path: str) -> bool:
        try:
            shutil.copy(self.settings.get("save_file"), target_path);
            return True
        except Exception as e:
            print(f"Ошибка экспорта: {e}");
            return False

    def import_game_state(self, source_path: str) -> bool:
        try:
            shutil.copy(source_path, self.settings.get("save_file"));
            return True
        except Exception as e:
            print(f"Ошибка импорта: {e}");
            return False

    def get_stat_custom_names_for_school(self, school_name: str) -> List[str]:
        return [stat.custom_name for stat in self.schools.get(school_name, School("")).stats]

    def reset_all(self):
        self.schools, self.character_level, self.awarded_stars, self.last_awarded_star = {}, 0, [], None
        self.save_game_state()