'''The result formatter module.
'''
import re
from typing import Any, List, cast, Callable

from numpy.typing import NDArray
from src.result_formatter.result_formatter_types import FinalDataDict
from src.transform import TransformedData


def result_formatter(results_data: List[NDArray[Any]]) -> List[FinalDataDict]:
    '''Result formatter.

    Args:
        results_data (NDArray[Any]): Results from ant colonization algo.

    Returns:
        ApiReturnDict: Final data structure.
    '''
    # Final data structure.
    final_data_list: List[FinalDataDict] = []

    # Keep track of result number.
    result_number = 1

    # Pascal to snake case.
    pattern = re.compile(r'(?<!^)(?=[A-Z])')
    pascal_to_snake_case: Callable[[str], str] = lambda string: pattern.sub('_', string).lower()

    # Format results.
    for result in results_data:
        # Create empty data structures.
        final_data_dict: FinalDataDict = {
            'resultNumber': result_number,
            'rows': [],
            'averages': {},
            'totals': {},
        }

        rows = []

        average_data_dict = {
            'averageAsk': 0.0,
            'averageBid': 0.0,
            'averageDelta': 0.0,
            'averageExtrinsicValue': 0.0,
            'averageGamma': 0.0,
            'averageIntrinsicValue': 0.0,
            'averageIv': 0.0,
            'averageMid': 0.0,
            'averageOpenInterest': 0.0,
            'averagePremiumPerDay': 0.0,
            'averageRho': 0.0,
            'averageStrike': 0.0,
            'averageTheta': 0.0,
            'averageUnderlyingPrice': 0.0,
            'averageVega': 0.0,
            'averageVolume': 0.0,
        }

        total_data_dict = {
            'totalAsk': 0.0,
            'totalBid': 0.0,
            'totalCollateral': 0.0,
            'totalDelta': 0.0,
            'totalExtrinsicValue': 0.0,
            'totalGamma': 0.0,
            'totalIntrinsicValue': 0.0,
            'totalIv': 0.0,
            'totalMid': 0.0,
            'totalOpenInterest': 0.0,
            'totalPremiumPerDay': 0.0,
            'totalRho': 0.0,
            'totalStrike': 0.0,
            'totalTheta': 0.0,
            'totalUnderlyingPrice': 0.0,
            'totalVega': 0.0,
            'totalVolume': 0.0,
        }

        # Find the data that matches the result.
        for data in result:
            data_quote: TransformedData = cast(TransformedData, data)

            # Create final data structure for each row.
            row_data_dict = {
                'ask': data_quote['ask'],
                'askSize': data_quote['ask_size'],
                'bid': data_quote['bid'],
                'bidSize': data_quote['bid_size'],
                'delta': data_quote['delta'],
                'expiration': data_quote['expiration'],
                'extrinsicValue': data_quote['extrinsic_value'],
                'gamma': data_quote['gamma'],
                'intrinsicValue': data_quote['intrinsic_value'],
                'iv': data_quote['iv'],
                'last': data_quote['last'],
                'mid': data_quote['mid'],
                'openInterest': data_quote['open_interest'],
                'premiumPerDay': data_quote['premium_per_day'],
                'rho': data_quote['rho'],
                'side': data_quote['side'],
                'strike': data_quote['strike'],
                'symbol': data_quote['symbol'],
                'theta': data_quote['theta'],
                'underlyingPrice': data_quote['underlying_price'],
                'vega': data_quote['vega'],
                'volume': data_quote['volume'],
            }

            rows.append(row_data_dict)

            # Update totals.
            for key in total_data_dict:
                data_quote_key = pascal_to_snake_case(key.replace('total', ''))
                total_data_dict[key] += cast(float, data_quote[data_quote_key])

        # Update averages.
        total_rows = float(result.size)

        for key in average_data_dict:
            total_data_key = key.replace('average', 'total')
            average_data_dict[key] = total_data_dict[total_data_key] / total_rows

        # Update final data structure.
        final_data_dict['averages'] = average_data_dict
        final_data_dict['totals'] = total_data_dict
        final_data_dict['rows'] = rows

        # Append final data structure to api return dictionary.
        final_data_list.append(final_data_dict)

        result_number += 1

    return final_data_list
