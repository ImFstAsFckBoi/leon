from typing import Literal


def prompt(msg: str, default: Literal["y", "n"] | None = None) -> bool:
    yn = f" [{"Y" if default == "y" else "y"}/{"N" if default == "n" else "n"}] "
    while True:
        p = input(msg + yn)
        if p.lower() in ("y", "yes"):
            return True
        elif p.lower() in ("n", "no"):
            return False
        elif p == "":
            return default == "y"
