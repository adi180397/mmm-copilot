
import logging
import sys

from mmm_copilot.data.config import ROOT


def get_logger(name: str) -> logging.Logger:
    base = logging.getLogger("mmm_copilot")        # one parent logger shared by the whole project

    if not base.handlers:                          # set up only once
        base.setLevel(logging.INFO)
        formatter = logging.Formatter("%(asctime)s | %(levelname)s | %(name)s | %(message)s")

        screen = logging.StreamHandler(sys.stdout)             # 1) print on screen
        screen.setFormatter(formatter)
        base.addHandler(screen)

        try:
            (ROOT / "logs").mkdir(exist_ok=True)
            file = logging.FileHandler(ROOT / "logs" / "app.log", encoding="utf-8")   # 2) save in a file
            file.setFormatter(formatter)
            base.addHandler(file)
        except OSError:
            base.warning("Could not create logs/app.log - logging to screen only")

    return logging.getLogger(name)