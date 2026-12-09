import copy
import random
from collections.abc import Callable
from dataclasses import dataclass
from statistics import pstdev
from .encoding.binary import decode_individual, calc_bit_len, generate_binary_population
from .encoding.real import generate_real_population
from .ga_structure import GAIndividual, GAPopulation, BinaryIndividual, RealIndividual
from .functions import get_function, validate_function
from .selection import selection_select_parents, selection_select_ordered
from .operations import binary_crossover_ind,real_crossover_ind, binary_mutation_ind,real_mutation_ind, inversion_ind
from .config import GAConfig
from .epochstats import EpochStats, calculate_stats


class GISimulation:
    def __init__(self, config: GAConfig):
        self.config= config
        self.rng= random.Random(config.seed)
        self.function= get_function(config.function, config.dimensions)

        if config.representation=='binary':
            self.bit_len= calc_bit_len(*config.scope, config.precision)
            self.population= generate_binary_population(config.population, self.bit_len, config.dimensions, self.rng)
        else:        
            self.bit_len= None
            self.population= generate_real_population(config.population, config.dimensions,config.scope, self.rng)        

        elite= round((config.elitism_rate or 0)*config.population)
        self.elite_count= min(elite, config.population-1)
        self._evaluate()
        self.history: list[EpochStats]= [self._stats()]

    @property
    def epoch(self) -> int:
        return self.population.generation

    @property
    def finished(self) -> bool:
        return self.epoch>= self.config.epochs

    @property
    def best(self) -> GAIndividual:
        return selection_select_ordered(self.population, "best", self.config.goal, 1)[0]

    def decode(self, individual: GAIndividual) -> list[float]:
        if isinstance(individual, BinaryIndividual):
            return decode_individual(individual,*self.config.scope)
    
        return individual.chromosomes.copy() 
    

    def step(self) -> EpochStats:
        if self.finished: raise RuntimeError("Simulation already finished.")
        cfg= self.config

        elite= [copy.deepcopy(ind) for ind in selection_select_ordered(self.population, "best", cfg.goal, self.elite_count)] if self.elite_count else []
        children_count= cfg.population-len(elite)

        pool= selection_select_parents(self.population, cfg.selection_method, cfg.selection_count or children_count,
                                       cfg.goal, self.rng, cfg.tournament_size)
        children= self._reproduce(pool, children_count)

        self.population= GAPopulation(population=elite+children, generation=self.epoch+1)
        self._evaluate()
        stats= self._stats()
        self.history.append(stats)
        return stats

    def run(self, on_epoch: Callable[[EpochStats], None] | None= None) -> list[EpochStats]:
        while not self.finished:
            stats= self.step()
            if on_epoch: on_epoch(stats)
        return self.history

    def _reproduce(self, pool: list[GAIndividual],count: int)->list[GAIndividual]:
        cfg= self.config
        childs=[]
        while len(childs)<count:
            p1,p2 =self.rng.choices(pool, k=2)
            if isinstance(p1,BinaryIndividual) and isinstance(p2, BinaryIndividual):

                ch1,ch2 = binary_crossover_ind(p1,p2,cfg.crossover_method,cfg.chromosome_mode,cfg.crossover_rate,self.rng)
                for ch in (ch1,ch2):
                    ch=binary_mutation_ind(ch,cfg.mutation_method,cfg.chromosome_mode,cfg.mutation_rate,self.rng)

                    if cfg.inversion_rate is not None:
                        ch =inversion_ind(ch,cfg.chromosome_mode,cfg.inversion_rate,self.rng)
                    childs.append(ch)
                    if len(childs)==count:break
            elif isinstance(p1, RealIndividual) and isinstance(p2, RealIndividual):
                
                ch1,ch2 = real_crossover_ind(p1,p2,cfg.crossover_method,cfg.crossover_rate,cfg.scope, self.rng, alpha=cfg.crossover_alpha, beta=cfg.crossover_beta, ga_func= self.function, goal=cfg.goal)
                for ch in (ch1,ch2):
                    ch=real_mutation_ind(ch,cfg.mutation_method,cfg.mutation_rate,cfg.scope,cfg.mutation_sigma,self.rng)

                    childs.append(ch)
                    if len(childs)==count:break
        return childs


    def _evaluate(self):
        for i in self.population:
            dec=self.decode(i)
            i.fitness_score=self.function(dec)


    def _stats(self)-> EpochStats:
        return calculate_stats(self.population, self.config.goal,self.decode)
