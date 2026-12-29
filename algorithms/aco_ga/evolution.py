"""Permutation operators for the ACO-GA route population."""


def order_crossover(first, second, rng):
    """Keep a segment of the first parent and fill cyclically from the second."""
    size = len(first)
    start, stop = sorted(rng.sample(range(size + 1), 2))
    child = [None] * size
    child[start:stop] = first[start:stop]
    copied = set(first[start:stop])
    position = stop % size
    for city in second[stop:] + second[:stop]:
        if city not in copied:
            child[position] = city
            position = (position + 1) % size
    return child


def invert_segment(route, rng):
    """Reverse a randomly selected segment of the child's permutation."""
    start, end = sorted(rng.sample(range(len(route)), 2))
    route[start:end + 1] = reversed(route[start:end + 1])


def breed(routes, params, rng):
    """Remove the repeated start before breeding and close the child afterwards."""
    first, second = rng.sample(routes, 2)
    child = first[:-1]
    if rng.random() < params.crossover:
        child = order_crossover(child, second[:-1], rng)
    if rng.random() < params.mutation:
        invert_segment(child, rng)
    return child + [child[0]]
