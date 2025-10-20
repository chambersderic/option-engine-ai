'''Set routes for FastApi server.
'''
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException
from fastapi_config.route_models import (RecommendationsPayloadComputeArgs,
                                         RecommendationsPayloadOptionExpiration,
                                         RecommendationsPayloadOptionChain,
                                         RecommendationsPayloadOptionWeights,
                                         RecommendationsReturnType)
from logging_config import app_logger
from redis_config import redis_client
from src.main import option_engine_main


def set_routes(app: FastAPI) -> None:
    '''Set routes for FastApi server.
    '''
    @app.get("/option-engine-recommendations")
    def option_engine_recommendations(
        payloadOptionExpiration: RecommendationsPayloadOptionExpiration,
        payloadOptionChain: RecommendationsPayloadOptionChain,
        payloadOptionCompute: RecommendationsPayloadComputeArgs,
        payloadOptionWeights: Optional[RecommendationsPayloadOptionWeights] = None,
        redis_client: redis_client = Depends(redis_client) # type: ignore
        ) -> RecommendationsReturnType:
        '''Get recommendations from option engine.

        Args:
            payloadOptionChain (RecommendationsPayloadOptionChain): See documentation
            payloadOptionQuotes (RecommendationsPayloadOptionQuotes): See documentation
            payloadOptionWeights (RecommendationsPayloadOptionWeights): See documentation

        Returns:
            RecommendationsReturnType: See documentation
        '''
        try:
            if payloadOptionWeights is None:
                payloadOptionWeights = RecommendationsPayloadOptionWeights()

            return option_engine_main(
                payload_option_expiration=payloadOptionExpiration, # type: ignore
                payload_option_chain=payloadOptionChain, # type: ignore
                payload_option_compute=payloadOptionCompute, # type: ignore
                payload_option_weights=payloadOptionWeights, # type: ignore
                redis_client=redis_client # type: ignore
            )
        except Exception as error:
            app_logger.error(str(error))
            raise HTTPException(status_code=500, detail=str(error)) from error
