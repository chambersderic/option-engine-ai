'''Compute class.
'''
import os
from typing import Any, Callable, List, Tuple, cast

import numpy
from logging_config import app_logger
from numpy.typing import NDArray
from src.transform import (ComputeArgumentsType, ComputeWeightsType,
                           TransformedData)

from .compute_types import ComputeAntColonizationArgs


class Compute():
    '''Compute class.
    '''
    data: NDArray[Any]

    _arguments: ComputeArgumentsType
    _weights: ComputeWeightsType
    _algo_args: ComputeAntColonizationArgs

    def __init__(self, arguments: ComputeArgumentsType, weights: ComputeWeightsType, data: NDArray[Any]) -> None:
        self.weights = weights
        self.data = data
        self.arguments = arguments

    def initialize_ant_colonization_algo_args(self) -> ComputeAntColonizationArgs:
        '''Initialize ant colonization algorithm arguments.

        Returns:
            ComputeAntColonizationArgs: Ant colonization algorithm arguments.
        '''
        # Read environment variables.
        num_ants_slope = float(os.environ.get('ANT_COLONIZATION_NUM_ANTS_SLOPE')) # type: ignore
        num_iterations_slope = float(os.environ.get('ANT_COLONIZATION_NUM_ITERATIONS_SLOPE')) # type: ignore
        early_stopping_threshold_slope = float(os.environ.get('ANT_COLONIZATION_EARLY_STOPPING_THRESHOLD_SLOPE')) # type: ignore

        evaporation_rate = float(os.environ.get('ANT_COLONIZATION_EVAPORATION_RATE')) # type: ignore
        contracts_multiplier = float(os.environ.get('ANT_COLONIZATION_CONTRACTS_MULTIPLIER')) # type: ignore

        # Calculate needed args.
        num_ants = int(num_ants_slope * (self.data.size - 1) + 5)
        num_iterations = int(num_iterations_slope * (self.data.size - 7) + 40)
        early_stopping_threshold = int(early_stopping_threshold_slope * (self.data.size - 200) + 2)

        return ComputeAntColonizationArgs(
            num_ants=num_ants if num_ants > 40 else 40,
            num_iterations=num_iterations if num_iterations > 35 else 35,
            evaporation_rate=evaporation_rate,
            contracts_multiplier=contracts_multiplier,
            early_stopping_threshold=early_stopping_threshold if early_stopping_threshold > 2 else 2,
        )

    def run_ants_colonization_algo(self, algo_args: ComputeAntColonizationArgs) -> List[NDArray[Any]]:
        '''Run ant colonization algorithm.

        Args:
            algo_args (ComputeGeneticsAlgoReturnType): Genetics algorithm arguments.
            algo_toolbox (ComputeAlgoToolBoxReturnType): Algorithm toolbox.
        '''
        # Save args to class.
        self._algo_args = algo_args

        # Initialize results.
        results = []

        # Calculate subset range.
        subset_range_start, subset_range_end = self._find_subset_range(algo_args['contracts_multiplier'])

        for _ in range(self.arguments['results_count']):
            # Run ant colonization algorithm and keep track of the best.
            best_final_subset = None
            best_final_score = float('-inf')
            no_improvement_count = 0

            for subset_size in range(subset_range_start, subset_range_end):
                # Run ant colony optimization.
                final_subset, final_score = self._ant_colony_optimization(self.data, subset_size)

                # Update best variables.
                if final_score >= best_final_score:
                    best_final_subset = final_subset
                    best_final_score = final_score
                    no_improvement_count = 0
                else:
                    no_improvement_count += 1

                # Check if the early stopping criteria are met
                if no_improvement_count >= self._algo_args['early_stopping_threshold']:
                    break

            # Add best subset to results.
            app_logger.debug("Best score: %s", best_final_score)
            results.append((best_final_score, best_final_subset))

        # Sort results.
        sorting_func: Callable[[Tuple[float, NDArray[Any]]], float] = lambda x: x[0]
        ranked_results = [x[1] for x in sorted(results, key=sorting_func, reverse=True)]

        return ranked_results

    def _ant_colony_optimization(self, contracts: NDArray[Any], subset_size: int ) -> Tuple[NDArray[Any], float]:
        # Create pheromone matrix.
        num_contracts = contracts.size
        pheromone_matrix = numpy.ones((num_contracts, num_contracts), dtype=numpy.float64)

        # Initialize best variables.
        best_subset = numpy.empty((subset_size,), dtype=object)
        best_score = float('-inf')

        # Initialize improvement count.
        no_improvement_count = 0

        for _ in range(self._algo_args['num_iterations']):
            ant_solutions = numpy.empty((self._algo_args['num_ants'],), dtype=object)

            # Generate ant solutions.
            for i in range(self._algo_args['num_ants']):
                ant_solution = numpy.array(self._generate_subset(contracts, subset_size))
                ant_solutions[i] = ant_solution

            # Evaluate ant solutions.
            for i in range(self._algo_args['num_ants']):
                ant_solution = ant_solutions[i]
                score = self._evaluate(ant_solution)

                # Update best variables.
                if score >= best_score:
                    best_subset = ant_solution
                    best_score = score
                    no_improvement_count = 0
                else:
                    no_improvement_count += 1

                # Update pheromone matrix.
                for j in range(subset_size):
                    contract_i = numpy.where(contracts == ant_solution[j])[0][0]
                    contract_j = numpy.where(contracts == ant_solution[(j + 1) % subset_size])[0][0]

                    # Avoid ZeroDivisionError when score is 0
                    if score == 0:
                        pheromone_matrix[contract_i][contract_j] += 1
                    else:
                        pheromone_matrix[contract_i][contract_j] += 1 / score

            pheromone_matrix *= self._algo_args['evaporation_rate']

            # Check if the early stopping criteria are met
            if no_improvement_count >= self._algo_args['early_stopping_threshold']:
                break

        return best_subset, best_score

    def _evaluate(self, subset: NDArray[Any]) -> float:
        '''Evaluate individual.

        Args:
            individual (List[int]): Individual.

        Returns:
            float: Score.
        '''
        # Score and collateral total.
        totals = {
            'collateral': 0.0,
            'delta': 0.0,
            'gamma': 0.0,
            'premium_per_day': 0.0,
            'rho': 0.0,
            'theta': 0.0,
            'vega': 0.0,
        }

        # Sum totals.
        for contract in subset:
            data_quote: TransformedData = contract
            for key in totals:
                totals[key] += cast(float, data_quote[f'computed_{key}' if key != 'collateral' else key])

        # Evaluate collateral.
        if self._evaluate_collateral(totals['collateral']):
            return 0.0
        del totals['collateral']

        # Calculate total score using weights.
        total_score = 0.0
        for key, value in totals.items():
            total_score += value * self.weights[f'weight_{key}']

        return total_score

    def _find_subset_range(self, contracts_multiplier: float) -> Tuple[int, int]:
        '''Evaluate contract limits.

        Args:
            total_contracts (int): Sum of individuals.

        Returns:
            bool: True if contract limits are met, False otherwise.
        '''
        # Confirm contract limits.
        if self.arguments['min_contracts'] and self.arguments['max_contracts']:
            return self.arguments['min_contracts'], self.arguments['max_contracts']

        if self.arguments['min_contracts']:
            return self.arguments['min_contracts'], int(self.data.size * contracts_multiplier)

        if self.arguments['max_contracts']:
            return int(self.data.size * contracts_multiplier), self.arguments['max_contracts']

        return 1, int(self.data.size * contracts_multiplier)

    def _evaluate_collateral(self, collateral: float) -> bool:
        '''Evaluate collateral.

        Args:
            collateral (float): Collateral.

        Returns:
            float: Score.
        '''
        # Confirm collateral limits.
        if self.arguments['capital']:
            return bool(collateral > self.arguments['capital'])

        return False

    @staticmethod
    def _generate_subset(subset: NDArray[Any], size: int) -> NDArray[Any]:
        '''Generate a subset.

        Args:
            subset (NDArray[Any]): Subset.
            size (int): Size.

        Returns:
            NDArray[Any]: Subset.
        '''
        return numpy.random.choice(subset, size, replace=False)
