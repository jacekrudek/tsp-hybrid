"""Genetic operators for breeding the next generation."""


def select_parent(population, lengths, rng):
    """Two-way tournament, with the shorter tour winning."""
    a, b = rng.sample(range(len(population)), 2)
    return population[a if lengths[a] <= lengths[b] else b]


def uniform_crossover(first, second, rng):
    """Each bit has an equal chance to come from either parent."""
    return [b if rng.getrandbits(1) else a for a, b in zip(first, second)]


def mutate(child, probability, rng):
    """Flip each bit independently in the new chromosome."""
    for i in range(len(child)):
        if rng.random() < probability:
            child[i] ^= 1


def evolve(population, lengths, params, rng):
    """Keep the fittest chromosome intact and breed the remaining individuals."""
    elite = population[lengths.index(min(lengths))]
    children = [elite]
    while len(children) < len(population):
        parent = select_parent(population, lengths, rng)
        if rng.random() < params.crossover:
            other = select_parent(population, lengths, rng)
            child = uniform_crossover(parent, other, rng)
        else:
            child = parent.copy()
        mutate(child, params.mutation, rng)
        children.append(child)
    return children
