'''Types for compute function.
'''
from typing import TypedDict


class ComputeAntColonizationArgs(TypedDict):
    '''Genetics algorithm for compute function.
    '''
    num_ants: int
    num_iterations: int
    evaporation_rate: float
    contracts_multiplier: float
    early_stopping_threshold: int
