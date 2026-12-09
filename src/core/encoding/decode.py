from ..ga_structure import GAIndividual, BinaryIndividual
from .binary import decode_individual


def decode_gen(individual: GAIndividual,scope: tuple[float,float])->list[float]:
    if isinstance(individual,BinaryIndividual):
        return decode_individual(individual, *scope)

    return individual.chromosomes.copy()