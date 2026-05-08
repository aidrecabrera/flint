import json
import sys
from pathlib import Path

from app.main import app


def main() -> int:
    output = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("openapi.json")
    output.write_text(json.dumps(app.openapi(), indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
