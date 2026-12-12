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
from .pygad_operations_callback import make_real_crossover_func, make_real_mutation_func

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
        if conf.representation == "binary":
            self.bit_len = calc_bit_len(*conf.scope, conf.precision)
        else:
            self.bit_len = None

        elite=round((conf.elitism_rate or 0)* conf.population)
        self.elite_count=min(elite, conf.population- 1)
        self.history: list[EpochStats] = []
        self.on_epoch: Callable[[EpochStats], None] |None=None
        self.ga= self._create_ga()
        init_fit=self.ga.cal_pop_fitness()
        self._sync_population(self.ga.population,init_fit,epoch=0)
        self.history: list[EpochStats]=[self._stats()]


    @property
    def epoch(self) -> int:
        return self.population.generation

    @property
    def finished(self) -> bool:
        return self.epoch>= self.config.epochs

    @property
    def best(self) -> GAIndividual:
        return selection_select_ordered(self.population, "best", self.config.goal, 1)[0]


    def _sync_population(self,solutions:np.ndarray,score_list:np.ndarray,epoch: int):
        ind_list: list[GAIndividual]=[] 
        for solution,fit in zip(solutions, score_list):
            ind=self._to_individual(solution)
            ind.fitness_score=(-float(fit)if self.config.goal=="min" else float(fit))
            ind_list.append(ind)

        self.population=GAPopulation(population=ind_list,generation=epoch)


    def _create_ga(self)-> pygad.GA:
        cfg = self.config

        if cfg.representation=="binary":
            assert self.bit_len is not None
            n_genes=self.bit_len*cfg.dimensions
            g_type=int
            g_space=[0,1]
            l=0
            h=2
        else:
            n_genes=cfg.dimensions
            g_type=float
            g_space={"low":cfg.scope[0],"high":cfg.scope[1]}
            l,h=cfg.scope

        ga_kwargs: dict = {
            "num_generations": cfg.epochs,
            "sol_per_pop": cfg.population,
            "num_parents_mating": (
                cfg.selection_count or cfg.population - self.elite_count
            ),
            "num_genes": n_genes,
            "fitness_func": self._fit,
            "gene_type": g_type,
            "gene_space": g_space,
            "init_range_low": l,
            "init_range_high": h,
            "crossover_probability": cfg.crossover_rate,
            "mutation_probability": cfg.mutation_rate,
            "keep_elitism": self.elite_count,
            "keep_parents": 0,
            "K_tournament": cfg.tournament_size,
            "random_seed": cfg.seed,
            "on_generation": self._on_generation,
        }

        if cfg.representation == "binary":
            if cfg.selection_method not in GA_TO_GAD_SELECTION:
                raise ValueError(
                    f"PyGAD supports selection: {', '.join(GA_TO_GAD_SELECTION)}"
                )
            if cfg.crossover_method not in GA_TO_GAD_CROSSOVER:
                raise ValueError(
                    f"PyGAD binary crossover: {', '.join(GA_TO_GAD_CROSSOVER)}"
                )
            if cfg.mutation_method not in GA_TO_GAD_MUTATION:
                raise ValueError(
                    f"PyGAD binary mutation: {', '.join(GA_TO_GAD_MUTATION)}"
                )
            ga_kwargs["parent_selection_type"] = GA_TO_GAD_SELECTION[
                cfg.selection_method
            ]
            ga_kwargs["crossover_type"] = GA_TO_GAD_CROSSOVER[cfg.crossover_method]
            ga_kwargs["mutation_type"] = GA_TO_GAD_MUTATION[cfg.mutation_method]
        else:
            if cfg.selection_method not in GA_TO_GAD_SELECTION:
                raise ValueError(
                    f"PyGAD supports selection: {', '.join(GA_TO_GAD_SELECTION)}"
                )
            ga_kwargs["parent_selection_type"] = GA_TO_GAD_SELECTION[
                cfg.selection_method
            ]
            ga_kwargs["crossover_type"] = make_real_crossover_func(
                cfg, self.function, cfg.goal, self.rng
            )
            ga_kwargs["mutation_type"] = make_real_mutation_func(cfg, self.rng)

        return pygad.GA(**ga_kwargs)  # pyright: ignore[reportArgumentType]


    def _fit(self, ga_inst, cond, cond_idx)->float:
        ind= self._to_individual(cond)
        x=self.decode(ind)
        x_val= float(self.function(x))

        return -x_val if self.config.goal== "min" else x_val


    def _to_individual(self,cond: np.ndarray)-> GAIndividual:
        if self.config.representation== "binary":
            if self.bit_len is None: raise RuntimeError("No binary chromosome lenght set")
            return BinaryIndividual(cond.reshape(self.config.dimensions,self.bit_len).tolist(),None)

        return RealIndividual(cond.tolist(),None)


    def decode(self, ind: GAIndividual)->list[float]:
        return decode_gen(ind,self.config.scope)


    def _stats(self)-> EpochStats:
        return calculate_stats(self.population, self.config.goal,self.decode)


    def _on_generation(self,ga_instance: pygad.GA)->None:
        score_list=ga_instance.last_generation_fitness
        if score_list is None: raise RuntimeError("Population not scored yet")
        self._sync_population(ga_instance.population,score_list,ga_instance.generations_completed)
        epoch_stats=self._stats()
        self.history.append(epoch_stats)
        if self.on_epoch is not None: self.on_epoch(epoch_stats)


    def run(self, on_epoch: Callable[[EpochStats],None] | None=None)->list[EpochStats]:
        if self.finished: return self.history

        self.on_epoch=on_epoch
        try: self.ga.run()
        finally: self.on_epoch=None
        # self.ga.run()

        return self.history