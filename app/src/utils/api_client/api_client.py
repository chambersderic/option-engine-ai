'''Module for interacting with the market data api.
'''
import json
import os
from typing import Any, Dict, Literal, Optional, cast

import requests
from logging_config import app_logger

from .api_client_types import (GetOptionChainResponse,
                               GetOptionExpirationsResponse,
                               OptionChainRequestArgs)


class ApiClient:
    '''Client for interacting with the market data api.
    '''
    _access_token_header: Dict[Literal['Authorization'], str]
    _method: str
    _timeout: float

    _api_url: str

    _option_chain_endpoint: str
    _option_expiration_endpoint: str

    def __init__(self) -> None:
        # Build access token header.
        self.access_token_header = {
            'Authorization': f'Token {os.environ.get("MARKET_DATA_ACCESS_TOKEN", "")}'
        }

        # Build api url.
        scheme = os.environ.get('MARKET_DATA_SCHEME', 'https://')
        netloc = os.environ.get('MARKET_DATA_NETLOC', '')
        self.api_url = f'{scheme}://{netloc}'

        # Initialize api request parameters.
        self.method = os.environ.get('MARKET_DATA_METHOD', 'GET')
        self.timeout = float(os.environ.get('MARKET_DATA_TIMEOUT', 30))

        # Save endpoints.
        self.option_expiration_endpoint = os.environ.get('MARKET_DATA_OPTION_EXPIRATION_ENDPOINT', '')
        self.option_chain_endpoint = os.environ.get('MARKET_DATA_OPTION_CHAIN_ENDPOINT', '')

    def get_option_expirations(self, option_symbol: str) -> GetOptionExpirationsResponse | None:
        '''Get option expirations for a given option symbol.

        Args:
            option_symbol (str): Option symbol.

        Returns:
            GetOptionExpirationsResponse: Api response.
        '''
        # Build request url.
        request_url = f'{self.api_url}/{self.option_expiration_endpoint}/{option_symbol}/'

        # Send request.
        return self._send_request(request_url)

    def get_option_chain(self, underlying_symbol: str, rest_args: OptionChainRequestArgs) -> GetOptionChainResponse | None:
        '''Get option chain for a given underlying symbol.

        Args:
            underlying_symbol (str): Underlying symbol.
            rest_args (OptionChainRequestArgs): Request args.

        Returns:
            GetOptionChainResponse: Api response.
        '''
        # Build request url.
        request_url = f'{self.api_url}/{self.option_chain_endpoint}/{underlying_symbol}/'

        # Send request.
        return self._send_request(request_url, cast(Dict[str, Any], rest_args))

    def _send_request(
            self,
            request_url: str,
            rest_args: Optional[Dict[str, Any]] = None
        ) -> Any:
        try:
            # Send request.
            response = requests.request(
                method=self.method,
                url=request_url,
                params=rest_args,
                headers=self.access_token_header,
                timeout=self.timeout
            )

            # Parse response.
            response_obj = json.loads(response.text)

            # Check for errors.
            if response_obj['s'] == 'no_data':
                return None
            if response_obj['s'] == 'error':
                app_logger.error(response_obj['errmsg'])
                return None

            return response_obj
        except requests.exceptions.Timeout as error:
            app_logger.error(error)
            return None
        except requests.exceptions.RequestException as error:
            app_logger.error(error)
            return None
        except json.JSONDecodeError as error:
            app_logger.error(error)
            return None
        except KeyError as error:
            app_logger.error(error)
            return None
        except Exception as error:
            app_logger.error(error)
            return None

    @staticmethod
    def _filter_none_values(request_dictionary: OptionChainRequestArgs) -> Dict[str, Any]:
        return {key: value for key, value in request_dictionary.items() if value is not None}
