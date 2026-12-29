import csv
from math import isfinite


def _parse_row(line, line_no):
    if "," in line or ";" in line:
        delimiter = "," if "," in line else ";"
        try:
            values = next(csv.reader([line], delimiter=delimiter, strict=True))
        except csv.Error:
            raise ValueError(f"Line {line_no}: malformed CSV row.") from None
        row = [value.strip() for value in values]
    else:
        row = line.split()
    if len(row) not in (2, 3):
        raise ValueError(f"Line {line_no}: expected x,y or city,x,y.")
    return row


def _coordinates(row, line_no):
    try:
        x, y = map(float, row[-2:])
    except ValueError:
        raise ValueError(f"Line {line_no}: both coordinates must be numbers.") from None
    if not isfinite(x) or not isfinite(y):
        raise ValueError(f"Line {line_no}: coordinates must be finite.")
    return x, y


def _rows(data):
    first = True
    for line_no, line in enumerate(data.decode("utf-8-sig").splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        row = _parse_row(line, line_no)
        if first:
            first = False
            if tuple(map(str.lower, row[-2:])) in (("x", "y"), ("lat", "lon")):
                continue
        yield line_no, row


def read_cities(data: bytes) -> dict[str, tuple[float, float]]:
    """Keep the input order because the genetic decoder uses city indices."""
    cities = {}
    for line_no, row in _rows(data):
        name = row[0] if len(row) == 3 else str(len(cities) + 1)
        if not name or name in cities:
            raise ValueError(f"Line {line_no}: city names must be nonempty and unique.")
        cities[name] = _coordinates(row, line_no)

    if len(cities) < 3:
        raise ValueError("Provide at least three cities.")
    if len(set(cities.values())) != len(cities):
        raise ValueError("Each city must have distinct coordinates.")
    return cities
