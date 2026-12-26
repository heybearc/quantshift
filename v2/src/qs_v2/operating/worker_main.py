from __future__ import annotations

import json
import time

from .worker import tick


def main() -> None:
    while True:
        print(json.dumps(tick(), default=str), flush=True)
        time.sleep(10)


if __name__ == "__main__":
    main()
