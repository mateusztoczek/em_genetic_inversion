import random

import numpy as np

from .config import GAConfig
from .crossover import real_crossover_apply
from .functions import GAFunction
from .mutation import mutation_gauss, mutation_swap


def make_real_crossover_func(
    cfg: GAConfig,
    ga_func: GAFunction,
    goal: str,
    rng: random.Random,
):
    def crossover_func(parents: np.ndarray, offspring_size: tuple[int, int], ga_instance):
        offspring = np.empty(offspring_size, dtype=float)
        cp = ga_instance.crossover_probability
        n_parents = parents.shape[0]
        n_genes = offspring_size[1]

        for k in range(offspring_size[0]):
            if cp is not None and rng.random() > cp:
                offspring[k, :] = parents[k % n_parents, :].copy()
                continue

            parent1_idx = k % n_parents
            parent2_idx = (k + 1) % n_parents
            p1 = parents[parent1_idx, :].tolist()
            p2 = parents[parent2_idx, :].tolist()
            ch1, ch2 = real_crossover_apply(
                p1,
                p2,
                cfg.crossover_method,
                cfg.scope,
                rng,
                cfg.crossover_alpha,
                cfg.crossover_beta,
                ga_func,
                goal,
            )
            offspring[k, :] = ch1 if k % 2 == 0 else ch2

        return offspring

    return crossover_func


def make_real_mutation_func(cfg: GAConfig, rng: random.Random):
    scope = cfg.scope
    sigma = cfg.mutation_sigma
    method = cfg.mutation_method
    rate = cfg.mutation_rate

    def mutation_func(offspring: np.ndarray, ga_instance):
        for row in range(offspring.shape[0]):
            if method == "swap":
                if offspring.shape[1] >= 2 and rng.random() < rate:
                    swapped = mutation_swap(offspring[row, :].tolist(), rng)
                    offspring[row, :] = swapped
                continue
            for gene_idx in range(offspring.shape[1]):
                if rng.random() >= rate:
                    continue
                if method == "gaussian":
                    offspring[row, gene_idx] = mutation_gauss(
                        float(offspring[row, gene_idx]), scope, rng, sigma
                    )
                elif method == "uniform":
                    s_min, s_max = scope
                    offspring[row, gene_idx] = rng.uniform(s_min, s_max)
                else:
                    raise ValueError(f"Unknown real mutation for PyGAD: {method}")
        return offspring

    return mutation_func