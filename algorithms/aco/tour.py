"""Weighted city selection and construction of an ant's closed tour."""


def sample_city(candidates, weights, rng):
    scores = [weights[city] for city in candidates]
    if not any(scores):  # Trails can decay to zero on long runs.
        return rng.choice(candidates)
    return rng.choices(candidates, weights=scores, k=1)[0]


def build_tour(weights, rng):
    remaining = list(range(len(weights)))
    route = [remaining.pop(rng.randrange(len(remaining)))]
    while len(remaining) > 1:
        city = sample_city(remaining, weights[route[-1]], rng)
        remaining.remove(city)
        route.append(city)
    return route + [remaining[0], route[0]]
