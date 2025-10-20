'''Extract option chain.
'''
from concurrent.futures import ThreadPoolExecutor
from typing import List

from fastapi_config.route_models import RecommendationsPayloadOptionChain
from logging_config import app_logger
from src.extract_option_chain_formatter import OptionChainFormatterReturnType
from src.utils.api_client import ApiClient, GetOptionChainResponse

from .extract_option_chain_types import OptionChainData


def extract_option_chain(
        request_args: List[OptionChainFormatterReturnType],
        api_client: ApiClient
    ) -> List[GetOptionChainResponse]:
    '''Get request data.

    Args:
        request_args (List[OptionChainFormatterReturnType]): The request arguments.
        api_client (ApiClient): The API client.

    Returns:
        List[GetOptionChainResponse]: The response data.
    '''
    def get_option_chain(request_arg: OptionChainFormatterReturnType) -> GetOptionChainResponse | None:
        response = api_client.get_option_chain(
            underlying_symbol=request_arg['underlying_symbol'],
            rest_args=request_arg['rest_args'],
        )

        if response is not None:
            return response

        return None

    # Multithread our loop.
    executor = ThreadPoolExecutor(max_workers=100)
    results = []

    for result in executor.map(get_option_chain, request_args):
        if result is not None:
            results.append(result)

    if len(results) == 0:
        app_logger.error('No option chain request data.')

    return results


def format_extract_option_chain(
        request_data: List[GetOptionChainResponse]
    ) -> List[OptionChainData]:
    '''Format request data.

    Args:
        request_data (List[GetOptionChainResponse]): The request data.

    Returns:
        List[OptionChainData]: The formatted request data.
    '''
    results = []

    for data in request_data:
        for a, b, c, d, e, f, g, h, i, j, k, l, m, n, o, p, q, r, s, t, u, v in zip(
            data['askSize'],
            data['ask'],
            data['bidSize'],
            data['bid'],
            data['delta'],
            data['expiration'],
            data['extrinsicValue'],
            data['gamma'],
            data['intrinsicValue'],
            data['iv'],
            data['last'],
            data['mid'],
            data['optionSymbol'],
            data['openInterest'],
            data['rho'],
            data['side'],
            data['strike'],
            data['underlying'],
            data['theta'],
            data['underlyingPrice'],
            data['vega'],
            data['volume'],
            ):
            result_data = {
                'ask_size': a,
                'ask': b,
                'bid_size': c,
                'bid': d,
                'delta': e,
                'expiration': f,
                'extrinsic_value': g,
                'gamma': h,
                'intrinsic_value': i,
                'iv': j,
                'last': k,
                'mid': l,
                'option_symbol': m,
                'open_interest': n,
                'rho': o,
                'side': p,
                'strike': q,
                'symbol': r,
                'theta': s,
                'underlying_price': t,
                'vega': u,
                'volume': v,
            }

            if (result_data['delta'] is not None and
                result_data['gamma'] is not None and
                result_data['rho'] is not None and
                result_data['theta'] is not None and
                result_data['vega'] is not None and
                result_data['expiration'] is not None and
                result_data['mid'] is not None and
                result_data['side'] is not None and
                result_data['strike'] is not None and
                result_data['symbol'] is not None):
                results.append(result_data)

    return results


def filter_extract_option_chain(
        request_data: List[OptionChainData],
        payload_option_chain: RecommendationsPayloadOptionChain
    ) -> List[OptionChainData]:
    '''Filter request data.

    Args:
        request_data (List[GetOptionChainResponse]): The request data.

    Returns:
        List[GetOptionChainResponse]: The filtered request data.
    '''
    def filter_data(data: OptionChainData) -> bool:
        '''Filter data.

        Args:
            data (OptionChainData): The data.

        Returns:
            bool: The result.
        '''
        # Filter by strike.
        if payload_option_chain.specificStrike:
            if (data['strike'] == payload_option_chain.specificStrike) is False:
                return False

        elif payload_option_chain.maxStrike and payload_option_chain.minStrike:
            if (data['strike'] >= payload_option_chain.minStrike and data['strike'] <= payload_option_chain.maxStrike) is False:
                return False

        elif payload_option_chain.maxStrike:
            if (data['strike'] >= payload_option_chain.maxStrike) is False:
                return False

        elif payload_option_chain.minStrike:
            if (data['strike'] <= payload_option_chain.minStrike) is False:
                return False

        # Min ask and max ask.
        if payload_option_chain.minAsk or payload_option_chain.maxAsk:
            if data['ask'] is None:
                return False

            if payload_option_chain.minAsk and payload_option_chain.maxAsk:
                if (data['ask'] >= payload_option_chain.minAsk and data['ask'] <= payload_option_chain.maxAsk) is False:
                    return False

            elif payload_option_chain.minAsk:
                if (data['ask'] >= payload_option_chain.minAsk) is False:
                    return False

            elif payload_option_chain.maxAsk:
                if (data['ask'] <= payload_option_chain.maxAsk) is False:
                    return False

        # Min ask size and mask ask size.
        if payload_option_chain.minAskSize or payload_option_chain.maxAskSize:
            if data['ask_size'] is None:
                return False

            if payload_option_chain.minAskSize and payload_option_chain.maxAskSize:
                if (data['ask_size'] >= payload_option_chain.minAskSize and data['ask_size'] <= payload_option_chain.maxAskSize) is False:
                    return False

            elif payload_option_chain.minAskSize:
                if (data['ask_size'] >= payload_option_chain.minAskSize) is False:
                    return False

            elif payload_option_chain.maxAskSize:
                if (data['ask_size'] <= payload_option_chain.maxAskSize) is False:
                    return False

        # Min bid and max bid.
        if payload_option_chain.minBid or payload_option_chain.maxBid:
            if data['bid'] is None:
                return False

            if payload_option_chain.minBid and payload_option_chain.maxBid:
                if (data['bid'] >= payload_option_chain.minBid and data['bid'] <= payload_option_chain.maxBid) is False:
                    return False

            elif payload_option_chain.minBid:
                if (data['bid'] >= payload_option_chain.minBid) is False:
                    return False

            elif payload_option_chain.maxBid:
                if (data['bid'] <= payload_option_chain.maxBid) is False:
                    return False

        # Min bid size and max bid size.
        if payload_option_chain.minBidSize or payload_option_chain.maxBidSize:
            if data['bid_size'] is None:
                return False

            if payload_option_chain.minBidSize and payload_option_chain.maxBidSize:
                if (data['bid_size'] >= payload_option_chain.minBidSize and data['bid_size'] <= payload_option_chain.maxBidSize) is False:
                    return False

            elif payload_option_chain.minBidSize:
                if (data['bid_size'] >= payload_option_chain.minBidSize) is False:
                    return False

            elif payload_option_chain.maxBidSize:
                if (data['bid_size'] <= payload_option_chain.maxBidSize) is False:
                    return False

        # Min mid and max mid.
        if payload_option_chain.minMid and payload_option_chain.maxMid:
            if (data['mid'] >= payload_option_chain.minMid and data['mid'] <= payload_option_chain.maxMid) is False:
                return False

        elif payload_option_chain.minMid:
            if (data['mid'] >= payload_option_chain.minMid) is False:
                return False

        elif payload_option_chain.maxMid:
            if (data['mid'] <= payload_option_chain.maxMid) is False:
                return False

        # Min last and max last.
        if payload_option_chain.minLast or payload_option_chain.maxLast:
            if data['last'] is None:
                return False

            if payload_option_chain.minLast and payload_option_chain.maxLast:
                if (data['last'] >= payload_option_chain.minLast and data['last'] <= payload_option_chain.maxLast) is False:
                    return False

            elif payload_option_chain.minLast:
                if (data['last'] >= payload_option_chain.minLast) is False:
                    return False

            elif payload_option_chain.maxLast:
                if (data['last'] <= payload_option_chain.maxLast) is False:
                    return False

        # Min volume and max volume.
        if payload_option_chain.minVolume or payload_option_chain.maxVolume:
            if data['volume'] is None:
                return False

            if payload_option_chain.minVolume and payload_option_chain.maxVolume:
                if (data['volume'] >= payload_option_chain.minVolume and data['volume'] <= payload_option_chain.maxVolume) is False:
                    return False

            elif payload_option_chain.minVolume:
                if (data['volume'] >= payload_option_chain.minVolume) is False:
                    return False

            elif payload_option_chain.maxVolume:
                if (data['volume'] <= payload_option_chain.maxVolume) is False:
                    return False

        # Min open interest and max open interest.
        if payload_option_chain.minOpenInterest or payload_option_chain.maxOpenInterest:
            if data['open_interest'] is None:
                return False

            if payload_option_chain.minOpenInterest and payload_option_chain.maxOpenInterest:
                if (data['open_interest'] >= payload_option_chain.minOpenInterest and data['open_interest'] <= payload_option_chain.maxOpenInterest) is False:
                    return False

            elif payload_option_chain.minOpenInterest:
                if (data['open_interest'] >= payload_option_chain.minOpenInterest) is False:
                    return False

            elif payload_option_chain.maxOpenInterest:
                if (data['open_interest'] <= payload_option_chain.maxOpenInterest) is False:
                    return False

        # Min underlying price and max underlying price.
        if payload_option_chain.minUnderlyingPrice or payload_option_chain.maxUnderlyingPrice:
            if data['underlying_price'] is None:
                return False

            if payload_option_chain.minUnderlyingPrice and payload_option_chain.maxUnderlyingPrice:
                if (data['underlying_price'] >= payload_option_chain.minUnderlyingPrice and data['underlying_price'] <= payload_option_chain.maxUnderlyingPrice) is False:
                    return False

            elif payload_option_chain.minUnderlyingPrice:
                if (data['underlying_price'] >= payload_option_chain.minUnderlyingPrice) is False:
                    return False

            elif payload_option_chain.maxUnderlyingPrice:
                if (data['underlying_price'] <= payload_option_chain.maxUnderlyingPrice) is False:
                    return False

        # Min delta and max delta.
        if payload_option_chain.minDelta and payload_option_chain.maxDelta:
            if (data['delta'] >= payload_option_chain.minDelta and data['delta'] <= payload_option_chain.maxDelta) is False:
                return False

        elif payload_option_chain.minDelta:
            if (data['delta'] >= payload_option_chain.minDelta) is False:
                return False

        elif payload_option_chain.maxDelta:
            if (data['delta'] <= payload_option_chain.maxDelta) is False:
                return False

        # Min gamma and max gamma.
        if payload_option_chain.minGamma and payload_option_chain.maxGamma:
            if (data['gamma'] >= payload_option_chain.minGamma and data['gamma'] <= payload_option_chain.maxGamma) is False:
                return False

        elif payload_option_chain.minGamma:
            if (data['gamma'] >= payload_option_chain.minGamma) is False:
                return False

        elif payload_option_chain.maxGamma:
            if (data['gamma'] <= payload_option_chain.maxGamma) is False:
                return False

        # Min theta and max theta.
        if payload_option_chain.minTheta and payload_option_chain.maxTheta:
            if (data['theta'] >= payload_option_chain.minTheta and data['theta'] <= payload_option_chain.maxTheta) is False:
                return False

        elif payload_option_chain.minTheta:
            if (data['theta'] >= payload_option_chain.minTheta) is False:
                return False

        elif payload_option_chain.maxTheta:
            if (data['theta'] <= payload_option_chain.maxTheta) is False:
                return False

        # Min vega and max vega.
        if payload_option_chain.minVega and payload_option_chain.maxVega:
            if (data['vega'] >= payload_option_chain.minVega and data['vega'] <= payload_option_chain.maxVega) is False:
                return False

        elif payload_option_chain.minVega:
            if (data['vega'] >= payload_option_chain.minVega) is False:
                return False

        elif payload_option_chain.maxVega:
            if (data['vega'] <= payload_option_chain.maxVega) is False:
                return False

        # Min rho and max rho.
        if payload_option_chain.minRho and payload_option_chain.maxRho:
            if (data['rho'] >= payload_option_chain.minRho and data['rho'] <= payload_option_chain.maxRho) is False:
                return False

        elif payload_option_chain.minRho:
            if (data['rho'] >= payload_option_chain.minRho) is False:
                return False

        elif payload_option_chain.maxRho:
            if (data['rho'] <= payload_option_chain.maxRho) is False:
                return False

        # Min Intrinsic Value and max Intrinsic Value.
        if payload_option_chain.minIntrinsicValue or payload_option_chain.maxIntrinsicValue:
            if data['intrinsic_value'] is None:
                return False

            if payload_option_chain.minIntrinsicValue and payload_option_chain.maxIntrinsicValue:
                if (data['intrinsic_value'] >= payload_option_chain.minIntrinsicValue and data['intrinsic_value'] <= payload_option_chain.maxIntrinsicValue) is False:
                    return False

            elif payload_option_chain.minIntrinsicValue:
                if (data['intrinsic_value'] >= payload_option_chain.minIntrinsicValue) is False:
                    return False

            elif payload_option_chain.maxIntrinsicValue:
                if (data['intrinsic_value'] <= payload_option_chain.maxIntrinsicValue) is False:
                    return False

        # Min Implied Volatility and max Intrinsic Value.
        if payload_option_chain.minIv or payload_option_chain.maxIv:
            if data['iv'] is None:
                return False

            if payload_option_chain.minIv and payload_option_chain.maxIv:
                if (data['iv'] >= payload_option_chain.minIv and data['iv'] <= payload_option_chain.maxIv) is False:
                    return False

            elif payload_option_chain.minIv:
                if (data['iv'] >= payload_option_chain.minIv) is False:
                    return False

            elif payload_option_chain.maxIv:
                if (data['iv'] <= payload_option_chain.maxIv) is False:
                    return False

        # Min extrinsic value and max extrinsic value.
        if payload_option_chain.minExtrinsicValue or payload_option_chain.maxExtrinsicValue:
            if data['extrinsic_value'] is None:
                return False

            if payload_option_chain.minExtrinsicValue and payload_option_chain.maxExtrinsicValue:
                if (data['extrinsic_value'] >= payload_option_chain.minExtrinsicValue and data['extrinsic_value'] <= payload_option_chain.maxExtrinsicValue) is False:
                    return False

            elif payload_option_chain.minExtrinsicValue:
                if (data['extrinsic_value'] >= payload_option_chain.minExtrinsicValue) is False:
                    return False

            elif payload_option_chain.maxExtrinsicValue:
                if (data['extrinsic_value'] <= payload_option_chain.maxExtrinsicValue) is False:
                    return False

        return True

    return list(filter(filter_data, request_data))
