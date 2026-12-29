"""Euclidean and TSPLIB geographic distances."""

import math


EUCLIDEAN = "Euclidean"
GEO = "TSPLIB GEO"
UNROUNDED = "GEO without rounding"


def tour_length(distances, route):
    """Sum the edges of an already closed tour."""
    return math.fsum(distances[i][j] for i, j in zip(route, route[1:]))


def radians(value, limit):
    """Convert signed TSPLIB degrees and minutes (DDD.MM) to radians."""
    degrees = int(value)
    minutes = (value - degrees) * 100
    if abs(value) > limit or abs(minutes) >= 60 - 1e-9:
        raise ValueError("GEO expects latitude and longitude in TSPLIB DDD.MM format.")
    return 3.141592 * (degrees + minutes / 60) / 180


def geo_distance(first, second):
    """Great-circle distance in kilometers using the TSPLIB Earth radius."""
    lat_a, lon_a = first
    lat_b, lon_b = second
    q = math.cos(lon_a - lon_b)
    cosine = ((1 + q) * math.cos(lat_a - lat_b) - (1 - q) * math.cos(lat_a + lat_b)) / 2
    return 6378.388 * math.acos(max(-1, min(1, cosine)))


def distance_matrix(cities, metric=EUCLIDEAN):
    points = list(cities.values())
    if metric in (GEO, UNROUNDED):
        points = [(radians(lat, 90), radians(lon, 180)) for lat, lon in points]
    elif metric != EUCLIDEAN:
        raise ValueError("Unknown distance metric.")

    measure = math.dist if metric == EUCLIDEAN else geo_distance
    matrix = [[0.0] * len(points) for _ in points]
    for i, point in enumerate(points):
        for j in range(i):
            distance = measure(point, points[j])
            if metric == GEO:
                distance = int(distance + 1)
            if not math.isfinite(distance) or distance <= 0:
                raise ValueError("Coordinates must yield finite, positive distances.")
            matrix[i][j] = matrix[j][i] = distance
    return matrix
