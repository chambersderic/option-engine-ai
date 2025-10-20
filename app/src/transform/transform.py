'''Transforms the data.
'''
import time
from typing import List, Literal

import numpy as np
from fastapi_config.route_models import (RecommendationsPayloadComputeArgs,
                                         RecommendationsPayloadOptionWeights)
from src.extract_option_chain import OptionChainData

from .transform_types import (ComputeArgumentsType, ComputeWeightsType,
                              TransformReturnType, TransformedData)


class Transform:
    '''Transform class.
    '''
    _data: List[OptionChainData]
    _payload_option_compute: RecommendationsPayloadComputeArgs
    _payload_option_weights: RecommendationsPayloadOptionWeights

    def __init__(
        self,
        data: List[OptionChainData],
        payload_option_compute: RecommendationsPayloadComputeArgs,
        payload_option_weights: RecommendationsPayloadOptionWeights,
    ) -> None:
        self.data = data
        self.payload_option_compute = payload_option_compute
        self.payload_option_weights = payload_option_weights

    def transform_raw_records(self) -> List[TransformedData]:
        '''Transforms the raw records.

        Returns:
            List[TransformedData]: The transformed records.
        '''
        # Totals for each metric.
        total_delta = 1.0
        total_gamma = 0.0
        total_theta = 0.0
        total_vega = 0.0
        total_rho = 0.0
        total_premium_per_day = 0.0

        # Premium per day must be calculated before summed.
        current_time = int(time.time())

        transformed_data: List[TransformedData] = []

        for record in self.data:
            # Create transformed record piece.
            transformed_record = {
                'premium_per_day': self._calculate_premium_per_day(record['mid'], current_time, record['expiration']),
                'collateral': record['strike'] * 100,
                'computed_premium_per_day': 0.0,
                'computed_delta': 0.0,
                'computed_gamma': 0.0,
                'computed_theta': 0.0,
                'computed_vega': 0.0,
                'computed_rho': 0.0,
                }

            # Update totals.
            total_gamma += abs(record['gamma'])
            total_theta += abs(record['theta'])
            total_vega += abs(record['vega'])
            total_rho += abs(record['rho'])
            total_premium_per_day += transformed_record['premium_per_day']

            # Append transformed record.
            transformed_data.append({**record, **transformed_record}) # type: ignore

        # Update each record with computed values.
        for record in transformed_data:
            record['computed_premium_per_day'] = self._calculate_metrics('premium_per_day', record['premium_per_day'], total_premium_per_day)
            record['computed_delta'] = self._calculate_metrics('delta', record['delta'], total_delta)
            record['computed_gamma'] = self._calculate_metrics('gamma', record['gamma'], total_gamma)
            record['computed_theta'] = self._calculate_metrics('theta', record['theta'], total_theta)
            record['computed_vega'] = self._calculate_metrics('vega', record['vega'], total_vega)
            record['computed_rho'] = self._calculate_metrics('rho', record['rho'], total_rho)

        return transformed_data

    def transform_data(self, transformed_data: List[TransformedData]) -> TransformReturnType:
        '''Transforms the data.

        Returns:
            TransformReturnType: The transformed data.
        '''
        arguments = ComputeArgumentsType(
            results_count=self.payload_option_compute.resultsCount,
            capital=self.payload_option_compute.capital,
            min_contracts=self.payload_option_compute.minContracts,
            max_contracts=self.payload_option_compute.maxContracts,
            premium_choice=self.payload_option_compute.premiumChoice,
            risk_choice=self.payload_option_compute.riskChoice,
        )

        weights = ComputeWeightsType(
            weight_premium_per_day=self.payload_option_weights.weightPremiumPerDay,
            weight_delta=self.payload_option_weights.weightDelta,
            weight_gamma=self.payload_option_weights.weightGamma,
            weight_theta=self.payload_option_weights.weightTheta,
            weight_vega=self.payload_option_weights.weightVega,
            weight_rho=self.payload_option_weights.weightRho,
        )

        np_array_data = np.array(transformed_data)

        return TransformReturnType(
            arguments=arguments,
            weights=weights,
            data=np_array_data,
        )

    @staticmethod
    def _calculate_premium_per_day(mid_price: float, current_time: int, expiration: int) -> float:
        '''Calculate premium per day.

        Args:
            mid_price (float): Mid price.
            current_time (int): Current time.
            expiration (int): Expiration.

        Returns:
            float: Premium per day.
        '''
        total_day_difference = float(((expiration - current_time) / 86400) + 1)

        return mid_price / total_day_difference

    def _calculate_metrics(
            self,
            metric: Literal['premium_per_day', 'delta', 'gamma', 'theta', 'vega', 'rho'],
            value: float,
            total_for_value: float
        ) -> float:
        # Confirm metrics are not 0.
        if total_for_value == 0.0 or value == 0.0:
            return 0.0

        calculated_score = abs(value) / total_for_value

        if metric in ('delta', 'gamma'):
            # Lower = Less risk
            # Higher = More risk
            if self.payload_option_compute.riskChoice == 'min':
                calculated_score = 1.0 - calculated_score

            return calculated_score

        if metric in ('theta', 'vega', 'rho'):
            # Lower = More risk
            # Higher = Less risk
            if self.payload_option_compute.riskChoice == 'max':
                calculated_score = 1.0 - calculated_score

            return calculated_score

        if metric == 'premium_per_day':
            # Lower = Less premium
            # Higher = More premium
            if self.payload_option_compute.premiumChoice == 'min':
                calculated_score = 1.0 - calculated_score

            return calculated_score

        return 0.0
