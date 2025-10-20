'''Option chain formatter types.
'''
from typing import TypedDict

from src.utils.api_client import OptionChainRequestArgs


class OptionChainFormatterReturnType(TypedDict):
    '''Option chain formatter return type.
    '''
    rest_args: OptionChainRequestArgs
    underlying_symbol: str
