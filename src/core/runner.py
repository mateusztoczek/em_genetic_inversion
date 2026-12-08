from .config import GAConfig
from .engine import GASimulation
from .pygad_engine import PyGADSimulation

Simulation= GASimulation | PyGADSimulation

def create_simulation(conf: GAConfig)-> Simulation:
    if conf.engine=="classic": return GASimulation(conf)
    if conf.engine=="pygad": return PyGADSimulation(conf)

    raise ValueError(f"Unknown: {conf.engine}")