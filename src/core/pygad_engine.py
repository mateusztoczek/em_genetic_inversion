import pygad
import random
import numpy as np
from collections.abc import Callable
from .config import GAConfig
from .encoding.decode import decode_gen
from .epochstats import EpochStats, calculate_stats
from .functions import get_function
from .encoding.binary import calc_bit_len, decode_individual
from .ga_structure import GAIndividual,GAPopulation,BinaryIndividual,RealIndividual
from .selection import selection_select_ordered

GA_TO_GAD_SELECTION = {
    "natural":"random",
    "tournament":"tournament",
    "roulette":"rws"
}

GA_TO_GAD_CROSSOVER= {
    "uniform":"uniform",
    "one_point":"single_point",
    "two_point":"two_points"
}

GA_TO_GAD_MUTATION= {
    "random":"random",
    "swap":"swap"
}


class PyGADSimulation:
    def __init__(self,conf: GAConfig):
        self.config= conf
        self.rng=random.Random(conf.seed)

        self.function=get_function(conf.function,conf.dimensions)
        self.bit_len = calc_bit_len(*conf.scope,conf.precision)

        elite=round((conf.elitism_rate or 0)* conf.population)
        self.elite_count=min(elite, conf.population- 1)
        self.history: list[EpochStats] = []

        self.ga= self._create_ga()


    def _create_ga(self)-> pygad.GA:
        cfg = self.config

        return pygad.GA(
            num_generations=cfg.epochs,
            sol_per_pop=cfg.population,
            num_parents_mating=(cfg.selection_count or cfg.population-self.elite_count),
            num_genes=self.bit_len * cfg.dimensions,
            fitness_func=self._fit,
            gene_type=int,gene_space=[0, 1],init_range_low=0,init_range_high=2,
            parent_selection_type=GA_TO_GAD_SELECTION[cfg.selection_method],
            crossover_type=GA_TO_GAD_CROSSOVER[cfg.crossover_method],
            mutation_type=GA_TO_GAD_MUTATION[cfg.mutation_method],
            crossover_probability=cfg.crossover_rate,
            mutation_probability=cfg.mutation_rate,
            keep_elitism=self.elite_count,
            keep_parents=0,
            K_tournament=cfg.tournament_size,
            random_seed=cfg.seed
        )


    def _fit(self, ga_inst, cond, cond_idx)->float:
        ind= self._to_individual(cond)
        x=self.decode(ind)
        x_val= float(self.function(x))

        return -x_val if self.config.goal== "min" else x_val


    def _to_individual(self,cond: np.ndarray)-> GAIndividual:
        if self.config.representation== "binary":
            return BinaryIndividual(cond.reshape(self.config.dimensions,self.bit_len).tolist(),None)

        return RealIndividual(cond.tolist(),None)


    def decode(self, ind: GAIndividual)->list[float]:
        return decode_gen(ind,self.config.scope)

