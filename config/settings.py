import json
from pathlib import Path
from dataclasses import dataclass

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
SETTINGS_FILE = DATA_DIR / "default_settings.json"


@dataclass
class Settings:
    master_volume: float = 0.8
    music_volume: float = 0.6
    sfx_volume: float = 1.0
    difficulty: str = "normal"
    show_fps: bool = False
    particle_effects: bool = True


def load_settings() -> Settings:
    if SETTINGS_FILE.exists():
        try:
            with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
            return Settings(**{k: v for k, v in data.items() if k in Settings.__dataclass_fields__})
        except (json.JSONDecodeError, TypeError):
            pass
    return Settings()


def save_settings(settings: Settings):
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings.__dict__, f, indent=2, ensure_ascii=False)
