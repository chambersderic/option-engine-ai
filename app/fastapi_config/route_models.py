'''Route models for the FastAPI app.
'''
from typing import List, Literal, Optional

from pydantic import BaseModel


class RecommendationsPayloadOptionExpiration(BaseModel):
    '''Payload for option expirations.

    Allowed timing filters:
        - 'expiration'
        - 'fromDate' + 'toDate'
        - 'fromDate'
        - 'toDate'
    '''
    underlyingSymbols: List[str]                # Required: List of Symbols
    expiration: Optional[int] = None            # Timing: Limits the option chain to a specific expiration date
    fromDate: Optional[int] = None              # Timing: Limit the option chain to expiration dates after from (inclusive)
    toDate: Optional[int] = None                # Timing: Limit the option chain to expiration dates before to (not inclusive)


class RecommendationsPayloadOptionChain(BaseModel):
    '''Payload for option chain.

    Allowed filter groups:
        - 'specificStrike'
        - 'maxStrike' + 'minStrike'
        - 'maxStrike'
        - 'minStrike'
    '''
    maxStrike: Optional[float] = None           # Filter: Limit the option chain to strikes less than or equal to maxStrike
    minStrike: Optional[float] = None           # Filter: Limit the option chain to strikes greater than or equal to minStrike
    side: Literal['call', 'put']                # Required: Side of the option
    specificStrike: Optional[float] = None      # Filter: Limit the option chain to a specific strike price
    maxAsk: Optional[float] = None
    maxAskSize: Optional[int] = None
    maxBid: Optional[float] = None
    maxBidSize: Optional[int] = None
    maxDelta: Optional[float] = None
    maxExtrinsicValue: Optional[float] = None
    maxGamma: Optional[float] = None
    maxIntrinsicValue: Optional[float] = None
    maxIv: Optional[float] = None
    maxLast: Optional[float] = None
    maxMid: Optional[float] = None
    maxOpenInterest: Optional[int] = None
    maxRho: Optional[float] = None
    maxTheta: Optional[float] = None
    maxUnderlyingPrice: Optional[float] = None
    maxVega: Optional[float] = None
    maxVolume: Optional[int] = None
    minAsk: Optional[float] = None
    minAskSize: Optional[int] = None
    minBid: Optional[float] = None
    minBidSize: Optional[int] = None
    minDelta: Optional[float] = None
    minExtrinsicValue: Optional[float] = None
    minGamma: Optional[float] = None
    minIntrinsicValue: Optional[float] = None
    minIv: Optional[float] = None
    minLast: Optional[float] = None
    minMid: Optional[float] = None
    minOpenInterest: Optional[int] = None
    minRho: Optional[float] = None
    minTheta: Optional[float] = None
    minUnderlyingPrice: Optional[float] = None
    minVega: Optional[float] = None
    minVolume: Optional[int] = None


class RecommendationsPayloadComputeArgs(BaseModel):
    '''Payload for compute arguments.
    '''
    capital: Optional[float] = None
    maxContracts: Optional[int] = None
    minContracts: Optional[int] = None
    premiumChoice: Literal['max', 'min']
    resultsCount: int = 1
    riskChoice: Literal['max', 'min']


class RecommendationsPayloadOptionWeights(BaseModel):
    '''Payload for option weights.

    0 means the weight is not used.
    1 means the weight is used as is.
    1+ means the weight is used as a multiplier.
    '''
    weightDelta: float = 1
    weightGamma: float = 1
    weightPremiumPerDay: float = 1
    weightRho: float = 1
    weightTheta: float = 1
    weightVega: float = 1


class RowDataStructure(BaseModel):
    '''Data structure.
    '''
    askSize: int
    ask: float
    bidSize: int
    bid: float
    delta: float
    expiration: int
    extrinsicValue: float
    gamma: float
    intrinsicValue: float
    iv: float
    last: Optional[float]
    mid: float
    openInterest: int
    premiumPerDay: float
    rho: float
    side: Literal['call', 'put']
    strike: float
    symbol: str
    theta: float
    underlyingPrice: float
    vega: float
    volume: int


class TotalsStructure(BaseModel):
    '''Totals sum.
    '''
    totalAsk: float
    totalBid: float
    totalCollateral: float
    totalDelta: float
    totalExtrinsicValue: float
    totalGamma: float
    totalIntrinsicValue: float
    totalIv: float
    totalMid: float
    totalOpenInterest: float
    totalPremiumPerDay: float
    totalRho: float
    totalStrike: float
    totalTheta: float
    totalUnderlyingPrice: float
    totalVega: float
    totalVolume: float


class AveragesStructure(BaseModel):
    '''Average sum.
    '''
    averageAsk: float
    averageBid: float
    averageDelta: float
    averageExtrinsicValue: float
    averageGamma: float
    averageIntrinsicValue: float
    averageIv: float
    averageMid: float
    averageOpenInterest: float
    averagePremiumPerDay: float
    averageRho: float
    averageStrike: float
    averageTheta: float
    averageUnderlyingPrice: float
    averageVega: float
    averageVolume: float


class FinalDataStructure(BaseModel):
    '''Final data.
    '''
    averages: AveragesStructure
    resultNumber: int
    rows: List[RowDataStructure]
    totals: TotalsStructure


class RecommendationsReturnType(BaseModel):
    '''Return type for the recommendations route.
    '''
    finalData: List[FinalDataStructure]    # Final data
