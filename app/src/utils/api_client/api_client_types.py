'''TypedDicts for API client.
'''
from typing import List, Literal, TypedDict


class OptionChainRequestArgs(TypedDict):
    '''Request args for option chain.
    '''
    side: Literal['call', 'put']
    expiration: int


class GetOptionExpirationsResponse(TypedDict):
    '''Response for get option expirations.
    '''
    s: Literal['ok', 'no_data', 'error']
    expirations: List[str]
    updated: List[int]


class GetOptionChainResponse(TypedDict):
    '''Response for get option chain.
    '''
    s: Literal['ok', 'no_data', 'error']
    optionSymbol: List[str]
    underlying: List[str]
    expiration: List[int]
    side: List[Literal['call', 'put']]
    strike: List[float]
    firstTraded: List[int]
    ask: List[float]
    askSize: List[int]
    bid: List[float]
    bidSize: List[int]
    mid: List[float]
    last: List[float]
    volume: List[int]
    openInterest: List[int]
    underlyingPrice: List[float]
    inTheMoney: List[bool]
    updated: List[int]
    iv: List[float]
    delta: List[float]
    gamma: List[float]
    theta: List[float]
    vega: List[float]
    rho: List[float]
    intrinsicValue: List[float]
    extrinsicValue: List[float]
