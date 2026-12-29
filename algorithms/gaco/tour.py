"""Chromosome-guided ant choices and tour construction."""

from ..aco.tour import sample_city
from ..ga.algorithm import group_counts


def choose_next(allowed, weights, count, rng):
    """Zero allows all cities, one forces the best, c allows the top c."""
    if count == 1:
        return max(allowed, key=weights.__getitem__)
    if count > 1:
        allowed = sorted(allowed, key=weights.__getitem__, reverse=True)[:count]
    return sample_city(allowed, weights, rng)


def build_tour(chromosome, weights, rng):
    """The first group picks a start. Later groups restrict each ant's choices."""
    remaining = list(range(len(weights)))
    counts = group_counts(chromosome, len(remaining))
    route = [remaining.pop(next(counts) - 1)]
    for count in counts:
        city = choose_next(remaining, weights[route[-1]], count, rng)
        remaining.remove(city)
        route.append(city)
    return route + [remaining[0], route[0]]
