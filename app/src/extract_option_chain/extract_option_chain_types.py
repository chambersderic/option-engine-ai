'''Option chain data types.
'''
from typing import Literal, Optional, TypedDict


class OptionChainData(TypedDict):
    '''Option chain data.'''
    ask_size: Optional[int]
    ask: Optional[float]
    bid_size: Optional[int]
    bid: Optional[float]
    delta: float
    expiration: int
    extrinsic_value: Optional[float]
    gamma: float
    intrinsic_value: Optional[float]
    iv: Optional[float]
    last: Optional[float]
    mid: float
    option_symbol: str
    open_interest: Optional[int]
    rho: float
    side: Literal['call', 'put']
    strike: float
    symbol: str
    theta: float
    underlying_price: Optional[float]
    vega: float
    volume: Optional[int]
