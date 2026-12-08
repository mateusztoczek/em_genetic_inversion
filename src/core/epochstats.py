from collections.abc import Callable
from dataclasses import dataclass
from statistics import pstdev
from .ga_structure import GAIndividual, GAPopulation, BinaryIndividual, RealIndividual
from .selection import selection_select_parents, selection_select_ordered


@dataclass
class EpochStats:
    epoch: int
    best_fitness: float
    mean_fitness: float
    worst_fitness: float
    std_fitness: float
    best_x: list[float]
    u_genotype: int


def genotype_key(i: GAIndividual)->tuple:
    if isinstance(i, BinaryIndividual): return tuple(tuple(ch) for ch in i.chromosomes)

    return tuple(i.chromosomes)


def calculate_stats(population: GAPopulation,goal: str,decode: Callable[[GAIndividual], list[float]])-> EpochStats:
    best_p=selection_select_ordered(population, "best", goal, 1)[0]
    assert best_p.fitness_score is not None
    scores= [ind.fitness_score for ind in population if ind.fitness_score is not None]

    return EpochStats(
        epoch=population.generation,
        best_fitness=best_p.fitness_score,
        mean_fitness=sum(scores) / len(scores),
        worst_fitness=max(scores) if goal == "min" else min(scores),
        std_fitness=pstdev(scores),
        best_x=decode(best_p),
        u_genotype=len({genotype_key(i) for i in population})
    )