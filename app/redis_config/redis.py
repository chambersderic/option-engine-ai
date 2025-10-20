'''Redis configuration file
'''
import json
import os
from typing import Any, Dict, Literal, Optional, cast

import redis


def redis_client() -> redis.Redis:
    '''Get redis client.

    Returns:
        Redis: Redis client
    '''
    return redis.Redis(
        host=os.environ.get('REDIS_HOST', 'localhost'),
        port=int(os.environ.get('REDIS_PORT', '6379')),
        db=0
        )


class RedisHelper():
    '''Redis helper class.
    '''
    client: redis.Redis
    _expirations = {
        '1 day': 86400,
        '6 days': 518400,
        '1 week': 604800,
        '1 month': 2592000
    }

    def __init__(self, client: redis.Redis) -> None:
        self.client = client

    def get(self, key: str) -> Dict[Any, Any]:
        '''Get value from redis

        Args:
            key (str): Key to get

        Returns:
            Dict[Any, Any]: Value
        '''
        cached_value = cast(Any, self.client.get(key))
        return json.loads(cached_value)

    def set(self,
            key: str,
            value: Any,
            time: Optional[Literal['1 day', '6 days', '1 week', '1 month']]
        ) -> None:
        '''Set value to redis

        Args:
            key (str): Key to set
            value (Any): Value to set
            time (Optional[Literal['1 day', '1 week', '1 month']]): Expiration time
        '''
        if time is not None:
            self.client.setex(key, self._expirations[time], json.dumps(value))
        else:
            self.client.set(key, json.dumps(value))

    def exists(self, key: str) -> bool:
        '''Check if key exists in redis

        Args:
            key (str): Key to check

        Returns:
            bool: Whether key exists
        '''
        return bool(self.client.exists(key))
