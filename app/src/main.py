''' Main function to run the process.
'''
import redis
from fastapi_config.route_models import (
    RecommendationsPayloadComputeArgs, RecommendationsPayloadOptionChain,
    RecommendationsPayloadOptionExpiration,
    RecommendationsPayloadOptionWeights, RecommendationsReturnType)
from redis_config.redis import RedisHelper
from src.compute import Compute
from src.extract_option_chain import (extract_option_chain,
                                      filter_extract_option_chain,
                                      format_extract_option_chain)
from src.extract_option_chain_formatter import build_option_chain_request_args
from src.extract_option_expiration import (extract_option_expirations,
                                           filter_extract_option_expirations)
from src.result_formatter import result_formatter
from src.transform import Transform
from src.utils.api_client import ApiClient


def option_engine_main(
    payload_option_expiration: RecommendationsPayloadOptionExpiration,
    payload_option_chain: RecommendationsPayloadOptionChain,
    payload_option_compute: RecommendationsPayloadComputeArgs,
    payload_option_weights: RecommendationsPayloadOptionWeights,
    redis_client: redis.Redis,
    ) -> RecommendationsReturnType:
    '''Main function to run the process.

    Args:
        payload_option_chain (RecommendationsPayloadOptionChain): Api input.
        payload_option_quotes (RecommendationsPayloadOptionQuotes): Api input.
        payload_option_weights (RecommendationsPayloadOptionWeights): Api input.

    Returns:
        RecommendationsReturnType: The final data.
    '''
    # Initialize the Api client, empty response, and Redis helper.
    empty_response = RecommendationsReturnType(finalData=[])
    api_client = ApiClient()
    cache = RedisHelper(redis_client)

    # Extract Option Expiration.
    option_expiration_data = extract_option_expirations(payload_option_expiration, api_client, cache)

    if not option_expiration_data:
        return empty_response

    # Filter extract option expiration.
    option_expiration_filtered_data = filter_extract_option_expirations(option_expiration_data, payload_option_expiration)
    del option_expiration_data

    if not option_expiration_filtered_data:
        return empty_response

    # Extract Option Chain Formatter.
    option_chain_request_args = build_option_chain_request_args(option_expiration_filtered_data, payload_option_chain.side)

    # Extract Option Chain.
    option_chain_data = extract_option_chain(option_chain_request_args, api_client)
    del option_chain_request_args

    option_chain_formatted_data = format_extract_option_chain(option_chain_data)
    del option_chain_data

    option_chain_filtered_data = filter_extract_option_chain(option_chain_formatted_data, payload_option_chain)
    del option_chain_formatted_data

    # If no data, return.
    if not option_chain_filtered_data:
        return empty_response

    # Transform the data.
    transform = Transform(
        option_chain_filtered_data,
        payload_option_compute,
        payload_option_weights,
    )
    del option_chain_filtered_data

    transformed_data = transform.transform_raw_records()
    transformed_dict = transform.transform_data(transformed_data)

    # Compute.
    ant_colonization_compute = Compute(
        transformed_dict['arguments'],
        transformed_dict['weights'],
        transformed_dict['data'],
    )

    # Initialize the genetics algorithm.
    algo_args = ant_colonization_compute.initialize_ant_colonization_algo_args()

    # Run the genetics algorithm.
    results = ant_colonization_compute.run_ants_colonization_algo(algo_args)

    # Format the results.
    final_data_list = result_formatter(results)

    return RecommendationsReturnType(
        finalData=final_data_list # type: ignore
    )
