from __future__ import annotations

import re
import sys


def version_increased(previous: str, current: str) -> bool:
    def parse(value: str) -> tuple[int, int, int] | None:
        if not re.fullmatch(r'(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)', value.strip()):
            return None
        return tuple(map(int, value.strip().split('.')))  # type: ignore[return-value]

    old, new = parse(previous), parse(current)
    return old is not None and new is not None and new > old


if __name__ == '__main__':
    if len(sys.argv) != 3 or not version_increased(sys.argv[1], sys.argv[2]):
        print('Si cambian las dependencias, VERSION debe aumentar para publicar la imagen.', file=sys.stderr)
        raise SystemExit(1)
