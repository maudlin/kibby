import json
import sys
from typing import Any, Optional

def echo_json(data: Any, pretty: bool = False) -> None:
    if pretty:
        print(json.dumps(data, indent=2, ensure_ascii=False))
    else:
        print(json.dumps(data, separators=(",", ":"), ensure_ascii=False))

def die(msg: str, code: int = 1) -> None:
    print(msg, file=sys.stderr)
    raise SystemExit(code)

def clamp(val: int, lo: int, hi: int) -> int:
    return max(lo, min(hi, val))