from .config import GAConfig
from .gi_engine import GISimulation
from .pygad_engine import PyGADSimulation


Simulation= GISimulation | PyGADSimulation

def create_simulation(conf: GAConfig)-> Simulation:
    if conf.engine=="classic": return GISimulation(conf)
    if conf.engine=="pygad": return PyGADSimulation(conf)

    raise ValueError(f"Unknown: {conf.engine}")