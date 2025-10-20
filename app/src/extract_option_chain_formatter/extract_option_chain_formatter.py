'''Builds the request args for the option chain API call from the payload.
'''
from typing import List, Literal

from src.extract_option_expiration import ExtractOptionExpirationsData

from .extract_option_chain_formatter_types import OptionChainFormatterReturnType


def build_option_chain_request_args(
        option_extract_expiration_data: List[ExtractOptionExpirationsData],
        side: Literal['call', 'put']
        ) -> List[OptionChainFormatterReturnType]:
    '''Builds the request args for the option chain API call from the payload.

    Args:
        option_extract_expiration_data (ExtractOptionExpirationsData): Option extract expiration data.
        side (Literal['call', 'put']): The side of the option chain.

    Returns:
        List[OptionChainRequestArgs]: The request args.
    '''
    results = []

    for data in option_extract_expiration_data:
        for expiration in data['expirations']:
            results.append({
                'underlying_symbol': data['underlying_symbol'],
                'rest_args': {
                    'side': side,
                    'expiration': expiration,
                }
            })

    return results
