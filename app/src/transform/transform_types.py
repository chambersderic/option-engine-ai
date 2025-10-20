'''Types for transform function.
'''
from typing import Literal, Optional, TypedDict, Any
from numpy.typing import NDArray


class ComputeArgumentsType(TypedDict):
    '''Arguments for compute function.
    '''
    results_count: int
    capital: Optional[float]
    min_contracts: Optional[int]
    max_contracts: Optional[int]
    premium_choice: Literal['max', 'min']
    risk_choice: Literal['max', 'min']


class ComputeWeightsType(TypedDict):
    '''Weights for compute function.
    '''
    weight_premium_per_day: float
    weight_delta: float
    weight_gamma: float
    weight_theta: float
    weight_vega: float
    weight_rho: float


class TransformReturnType(TypedDict):
    '''Return type for transform function.
    '''
    arguments: ComputeArgumentsType
    weights: ComputeWeightsType
    data: NDArray[Any]


class TransformedData(TypedDict):
    '''Transformed data.
    '''
    symbol: str
    side: Literal['call', 'put']
    expiration: int
    strike: float
    ask: float
    ask_size: int
    bid: float
    bid_size: int
    mid: float
    last: Optional[float]
    volume: int
    open_interest: int
    underlying_price: float
    iv: float
    delta: float
    gamma: float
    theta: float
    vega: float
    rho: float
    intrinsic_value: float
    extrinsic_value: float
    premium_per_day: float
    collateral: float
    computed_premium_per_day: float
    computed_delta: float
    computed_gamma: float
    computed_theta: float
    computed_vega: float
    computed_rho: float
