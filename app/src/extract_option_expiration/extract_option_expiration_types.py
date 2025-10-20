'''Option expiration types.
'''
from typing import List, TypedDict


class ExtractOptionExpirationsData(TypedDict):
    '''Option expiration return type.
    '''
    expirations: List[int]
    underlying_symbol: str
