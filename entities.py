"""Tower, enemy, and wave definitions."""

from dataclasses import dataclass, field
from typing import Dict, List, Tuple

Position = Tuple[int, int]


@dataclass(frozen=True)
class TowerSpec:
    cost: int
    range: int
    damage: int
    cooldown: int
    slow_ticks: int = 0


TOWER_SPECS: Dict[str, TowerSpec] = {
    "C": TowerSpec(cost=45, range=4, damage=12, cooldown=2),
    "N": TowerSpec(cost=70, range=7, damage=30, cooldown=4),
    "F": TowerSpec(cost=55, range=3, damage=6, cooldown=2, slow_ticks=3),
}


@dataclass
class Tower:
    kind: str
    position: Position
    level: int = 1
    target_mode: str = "first"
    cooldown_left: int = 0

    @property
    def range(self) -> int:
        return TOWER_SPECS[self.kind].range + self.level - 1

    @property
    def damage(self) -> int:
        return TOWER_SPECS[self.kind].damage + (self.level - 1) * 5

    @property
    def cooldown(self) -> int:
        return max(1, TOWER_SPECS[self.kind].cooldown - (self.level - 1) // 2)


@dataclass
class Enemy:
    identifier: int
    kind: str
    position: Position
    hp: int
    max_hp: int
    movement_speed: float
    reward: int
    path: List[Position] = field(default_factory=list)
    movement_progress: float = 0.0
    slow_ticks: int = 0

    @property
    def symbol(self) -> str:
        return {"scout": "s", "grunt": "g", "tank": "T"}[self.kind]


ENEMY_TYPES = {
    "scout": {"hp": 24, "speed": 2.0, "reward": 8},
    "grunt": {"hp": 48, "speed": 1.0, "reward": 12},
    "tank": {"hp": 110, "speed": 0.5, "reward": 24},
}


def wave_composition(wave_number: int) -> List[str]:
    scouts = 3 + wave_number
    grunts = 2 + wave_number // 2
    tanks = 1 + max(0, (wave_number - 2) // 2)
    return ["scout"] * scouts + ["grunt"] * grunts + ["tank"] * tanks
