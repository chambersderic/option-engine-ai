'''Extract option expirations.
'''
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from typing import List, cast

from redis_config.redis import RedisHelper
from fastapi_config.route_models import RecommendationsPayloadOptionExpiration
from logging_config import app_logger
from src.utils.api_client import ApiClient

from .extract_option_expiration_types import ExtractOptionExpirationsData


def extract_option_expirations(
    payload_option_expiration: RecommendationsPayloadOptionExpiration,
    api_client: ApiClient,
    cache: RedisHelper
) -> List[ExtractOptionExpirationsData]:
    '''Extract option expirations.

    Args:
        payload_option_expiration (RecommendationsPayloadOptionExpiration): Payload option expiration.
        api_client (ApiClient): The API client.

    Returns:
        List[GetOptionExpirationsResponse]: The response data.
    '''
    def get_option_expirations(underlying_symbol: str) -> ExtractOptionExpirationsData | None:
        # If it exists within the cache, return the cache.
        if cache.exists(f'expiration_{underlying_symbol}') and datetime.now().weekday() != 4:
            return_dict = {
                'expirations': cache.get(f'expiration_{underlying_symbol}'),
                'underlying_symbol': underlying_symbol,
            }

            return cast(ExtractOptionExpirationsData, return_dict)

        # Call API.
        response = api_client.get_option_expirations(underlying_symbol)

        if response is not None and len(response['expirations']) > 0:
            return_dict = {
                'expirations': _convert_dates_to_unix(response['expirations']),
                'underlying_symbol': underlying_symbol,
            }

            # Save the data to the cache.
            cache.set(f'expiration_{underlying_symbol}', return_dict['expirations'], '6 days')

            return cast(ExtractOptionExpirationsData, return_dict)

        return None

    # Grab the list of symbols.
    underlying_symbols = payload_option_expiration.underlyingSymbols

    # Multithread our loop.
    executor = ThreadPoolExecutor(max_workers=100)
    results = []

    for result in executor.map(get_option_expirations, underlying_symbols):
        if result is not None:
            results.append(result)

    if len(results) == 0:
        app_logger.error('No option expirations request data.')

    return results


def filter_extract_option_expirations(
        request_data: List[ExtractOptionExpirationsData],
        payload_option_expiration: RecommendationsPayloadOptionExpiration
    ) -> List[ExtractOptionExpirationsData]:
    '''Filter extract option expirations.

    Args:
        request_data (List[ExtractOptionExpirationsData]): Request data.
        payload_option_expiration (RecommendationsPayloadOptionExpiration): Payload option expiration.

    Returns:
        List[ExtractOptionExpirationsData]: The filtered request data.
    '''
    def filter_expiration(expiration: int, current_time: int) -> bool:
        if current_time > expiration:
            return False

        if payload_option_expiration.expiration:
            if (expiration == payload_option_expiration.expiration) is False:
                return False

        elif payload_option_expiration.fromDate and payload_option_expiration.toDate:
            if (payload_option_expiration.fromDate <= expiration <= payload_option_expiration.toDate) is False:
                return False

        elif payload_option_expiration.fromDate:
            if (expiration > payload_option_expiration.fromDate) is False:
                return False

        elif payload_option_expiration.toDate:
            if (expiration < payload_option_expiration.toDate) is False:
                return False

        return True

    # Grab the current time.
    current_time = int(time.time())

    # For each symbol, filter the expirations.
    for data in request_data:
        data['expirations'] = [
            expiration for expiration in data['expirations']
            if filter_expiration(expiration, current_time)
        ]

        # If all the expirations were filtered out, remove the symbol.
        if len(data['expirations']) == 0:
            request_data.remove(data)

    return request_data


def _convert_dates_to_unix(date_strings: List[str]) -> List[int]:
    '''Convert dates to unix.

    Args:
        date_strings (List[str]): The date strings.

    Returns:
        List[int]: The unix dates.
    '''
    def convert_date_to_unix(date_string: str) -> int:
        return int(time.mktime(datetime.strptime(date_string, '%Y-%m-%d').timetuple()))

    return [convert_date_to_unix(date_string) for date_string in date_strings]
