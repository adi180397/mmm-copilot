from pathlib import Path
import yaml

ROOT = Path(__file__).resolve().parents[3]   # project root


def load_config(path: Path = ROOT / "configs" / "config.yaml") -> dict:
    with open(path) as f:
        return yaml.safe_load(f)
