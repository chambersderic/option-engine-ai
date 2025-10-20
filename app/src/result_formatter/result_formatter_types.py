'''Type definitions for result formatter.
'''
from typing import Any, Dict, List, TypedDict


class FinalDataDict(TypedDict):
    '''Final data dictionary.
    '''
    resultNumber: int
    rows: List[Any]
    averages: Dict[str, Any]
    totals: Dict[str, Any]
