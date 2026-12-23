from __future__ import annotations

import json
from pathlib import Path

from .demo import demo_bundle


def main() -> None:
    root = Path(__file__).resolve().parents[2]
    target = root / "apps" / "web" / "public" / "demo" / "bundle.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(demo_bundle(), indent=2), encoding="utf-8")
    print(target)


if __name__ == "__main__":
    main()
