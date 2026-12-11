import pytest

from src.core.config import GAConfig
from src.core.runner import create_simulation


def _binary_config(**kwargs) -> GAConfig:
    base = dict(
        function="mccormick",
        goal="min",
        dimensions=2,
        scope=(-3.0, 4.0),
        precision=1e-4,
        population=30,
        epochs=15,
        selection_method="tournament",
        tournament_size=3,
        engine="pygad",
        representation="binary",
        chromosome_mode="separate",
        elitism_rate=0.1,
        crossover_method="one_point",
        crossover_rate=0.8,
        mutation_method="random",
        mutation_rate=0.1,
        seed=42,
    )
    base.update(kwargs)
    return GAConfig(**base)


def _real_config(**kwargs) -> GAConfig:
    base = dict(
        function="mccormick",
        goal="min",
        dimensions=2,
        scope=(-3.0, 4.0),
        precision=1e-4,
        population=30,
        epochs=15,
        selection_method="roulette",
        tournament_size=3,
        engine="pygad",
        representation="real",
        chromosome_mode="separate",
        elitism_rate=0.1,
        crossover_method="arithmetic",
        crossover_rate=0.9,
        mutation_method="gaussian",
        mutation_rate=0.2,
        mutation_sigma=0.5,
        seed=7,
    )
    base.update(kwargs)
    return GAConfig(**base)


@pytest.mark.parametrize(
    "selection_method",
    ["tournament", "roulette", "natural"],
)
@pytest.mark.parametrize(
    "crossover_method",
    ["one_point", "two_point", "uniform"],
)
@pytest.mark.parametrize(
    "mutation_method",
    ["random", "swap"],
)
def test_pygad_binary_operators(selection_method, crossover_method, mutation_method):
    cfg = _binary_config(
        selection_method=selection_method,
        crossover_method=crossover_method,
        mutation_method=mutation_method,
    )
    sim = create_simulation(cfg)
    history = sim.run()
    assert len(history) >= 2
    assert sim.best.fitness_score is not None
    assert len(sim.decode(sim.best)) == 2


@pytest.mark.parametrize(
    "crossover_method",
    ["arithmetic", "linear", "average", "flat", "blend_alpha", "blend_alpha_beta"],
)
@pytest.mark.parametrize("mutation_method", ["gaussian", "swap", "uniform"])
def test_pygad_real_custom_operators(crossover_method, mutation_method):
    cfg = _real_config(
        crossover_method=crossover_method,
        mutation_method=mutation_method,
    )
    sim = create_simulation(cfg)
    history = sim.run()
    assert len(history) >= 2
    best_fit = sim.best.fitness_score
    assert best_fit is not None
    assert best_fit < 1.0