import random

import numpy as np

from .config import GAConfig
from .functions import GAFunction
from .ga_structure import RealIndividual
from .operations import real_mutation_ind, real_crossover_ind


def make_real_crossover_func(cfg: GAConfig,ga_func: GAFunction,goal: str,rng: random.Random,):
    def crossover_func(parents: np.ndarray, offspring_size: tuple[int, int], ga_instance):
        offspring = np.empty(offspring_size, dtype=float)
        cp = ga_instance.crossover_probability
        n_parents = parents.shape[0]

        for k in range(0,offspring_size[0],2):
            p1=RealIndividual(parents[k % n_parents].tolist())
            p2=RealIndividual(parents[(k+1) % n_parents].tolist())
            ch1,ch2=real_crossover_ind(p1,p2,cfg.crossover_method,cfg.crossover_rate,cfg.scope, rng, alpha=cfg.crossover_alpha, beta=cfg.crossover_beta, ga_func= ga_func, goal=cfg.goal)
             
            offspring[k]=ch1.chromosomes
            if (k+1)<offspring_size[0]: offspring[k+1]=ch2.chromosomes
        return offspring

    return crossover_func


def make_real_mutation_func(cfg: GAConfig, rng: random.Random):
    def mutation_func(offspring: np.ndarray, ga_instance):
        for row in range(offspring.shape[0]):
            ind=RealIndividual(offspring[row].tolist())
            resp=real_mutation_ind(ind,cfg.mutation_method,cfg.mutation_rate,cfg.scope,cfg.mutation_sigma,rng)

            offspring[row]=resp.chromosomes
        return offspring

    return mutation_func