from dataclasses import dataclass
from .functions import get_function, validate_function


@dataclass
class GAConfig:
    function: str
    goal: str
    dimensions: int
    scope: tuple[float, float]
    precision: float
    population: int
    epochs: int
    selection_method: str
    selection_count: int | None= None
    tournament_size: int= 3
    elitism_rate: float | None= None
    engine: str="classic"
    representation: str="binary"
    chromosome_mode: str= "separate"
    crossover_method: str= "one_point"
    crossover_alpha: float= 0.3
    crossover_beta: float=0.3
    crossover_rate: float= 0.8
    mutation_method: str= 'one_point'
    mutation_rate: float= 0.2
    mutation_sigma: float=1.0
    inversion_rate: float | None= None
    seed: int | None= None

    def __post_init__(self):
        validate_function(self.function, self.dimensions)
        a, b= self.scope
        if a>= b: raise ValueError("Scope start must be lower than scope end.")
        if self.goal not in ("min", "max"): raise ValueError(f"Unknown goal: {self.goal}")
        if self.precision<= 0: raise ValueError("Precision must be positive.")
        if self.population< 3: raise ValueError("Population must contain at least 3 individuals.")
        if self.epochs< 1: raise ValueError("At least 1 epoch is required.")
        if self.selection_count is not None and not 1<= self.selection_count<= self.population:
            raise ValueError("Selection count must be between 1 and population size.")
        if self.selection_method=="tournament" and not 3<= self.tournament_size<= self.population:
            raise ValueError("Tournament size must be between 3 and population size.")
        if self.elitism_rate is not None and not 0<= self.elitism_rate< 1:
            raise ValueError("Elitism rate must be in [0, 1).")
        if self.engine not in ("classic", "pygad"):
            raise ValueError(f"Unknown engine: {self.engine}")
        if self.representation not in ("binary", "real"): raise ValueError("Unknown representation")                
        if self.chromosome_mode not in ("separate", "combined"): raise ValueError("Unknown operation mode")
        if self.crossover_alpha<0 or self.crossover_beta<0: raise ValueError("Alpha and beta cant be negative")
        if self.mutation_sigma <=0: raise ValueError("Mutation sigma must be a positive value")
        for name in ("crossover_rate", "mutation_rate", "inversion_rate"):
            rate= getattr(self, name)
            if rate is not None and not 0<= rate<= 1: raise ValueError(f"{name} must be in [0, 1].")
