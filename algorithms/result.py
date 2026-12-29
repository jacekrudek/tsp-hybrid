from dataclasses import dataclass

from .iteration import Iteration


@dataclass
class Result:
    route: list[int]
    history: list[Iteration]
    seed: int
    seconds: float

    @property
    def length(self):
        return self.history[-1].best_so_far

    @property
    def best_iteration(self):
        """First iteration that found the run's best tour."""
        return next(i for i, step in enumerate(self.history, 1) if step.best_so_far == self.length)
