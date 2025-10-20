# Option Engine AI

A sophisticated FastAPI-based service that provides intelligent option trading recommendations using advanced algorithms including Ant Colony Optimization (ACO) for portfolio optimization.

## Overview

The Option Engine AI is a serverless application that analyzes option chains and provides optimized trading recommendations based on various financial metrics including Greeks (Delta, Gamma, Theta, Vega, Rho), premium calculations, and risk management parameters.

## Key Features

-   **Advanced Algorithm**: Uses Ant Colony Optimization (ACO) for portfolio optimization
-   **Comprehensive Filtering**: Extensive option chain filtering based on strikes, Greeks, volume, and other metrics
-   **Risk Management**: Configurable risk and premium preferences
-   **Caching**: Redis-based caching for improved performance
-   **Scalable Architecture**: FastAPI with Docker containerization
-   **Cloud Integration**: AWS CloudWatch logging support
-   **Multi-threading**: Concurrent API calls for improved performance

## Architecture

### Core Components

1. **FastAPI Server** (`app/run_server.py`)

    - RESTful API endpoint for option recommendations
    - Request validation using Pydantic models
    - Error handling and logging

2. **Option Chain Processing** (`app/src/extract_option_chain/`)

    - Fetches option chain data from external APIs
    - Multi-threaded data extraction
    - Comprehensive filtering based on user criteria

3. **Data Transformation** (`app/src/transform/`)

    - Calculates premium per day metrics
    - Normalizes financial data
    - Applies risk and premium preferences

4. **Ant Colony Optimization** (`app/src/compute/`)

    - Implements ACO algorithm for portfolio optimization
    - Configurable algorithm parameters
    - Early stopping mechanisms for performance

5. **Result Formatting** (`app/src/result_formatter/`)

    - Formats optimization results
    - Calculates totals and averages
    - Returns structured JSON responses

6. **Caching Layer** (`app/redis_config/`)
    - Redis-based caching for API responses
    - Configurable expiration times
    - Performance optimization

## API Endpoints

### GET `/option-engine-recommendations`

Returns optimized option trading recommendations based on provided criteria.

#### Query Parameters

**Option Expiration (`payloadOptionExpiration`)**

-   `underlyingSymbols` (required): List of underlying symbols
-   `expiration`: Specific expiration date (Unix timestamp)
-   `fromDate`: Start date filter (Unix timestamp)
-   `toDate`: End date filter (Unix timestamp)

**Option Chain (`payloadOptionChain`)**

-   `side` (required): 'call' or 'put'
-   `maxStrike`/`minStrike`: Strike price range
-   `specificStrike`: Specific strike price
-   Various Greeks filters (Delta, Gamma, Theta, Vega, Rho)
-   Volume and open interest filters
-   Price filters (ask, bid, mid, last)

**Compute Arguments (`payloadOptionCompute`)**

-   `capital`: Available capital for trading
-   `maxContracts`/`minContracts`: Contract limits
-   `premiumChoice`: 'max' or 'min' premium preference
-   `riskChoice`: 'max' or 'min' risk preference
-   `resultsCount`: Number of recommendations to return

**Option Weights (`payloadOptionWeights`)** - Optional

-   `weightDelta`: Delta weight multiplier
-   `weightGamma`: Gamma weight multiplier
-   `weightTheta`: Theta weight multiplier
-   `weightVega`: Vega weight multiplier
-   `weightRho`: Rho weight multiplier
-   `weightPremiumPerDay`: Premium per day weight multiplier

#### Response Format

```json
{
    "finalData": [
        {
            "resultNumber": 1,
            "rows": [
                {
                    "symbol": "AAPL240315C00150000",
                    "side": "call",
                    "strike": 150.0,
                    "expiration": 1710460800,
                    "ask": 2.5,
                    "bid": 2.45,
                    "mid": 2.475,
                    "delta": 0.45,
                    "gamma": 0.02,
                    "theta": -0.15,
                    "vega": 0.3,
                    "rho": 0.05,
                    "premiumPerDay": 0.25,
                    "underlyingPrice": 148.5,
                    "volume": 1500,
                    "openInterest": 2500
                }
            ],
            "totals": {
                "totalDelta": 0.45,
                "totalGamma": 0.02,
                "totalTheta": -0.15,
                "totalVega": 0.3,
                "totalRho": 0.05,
                "totalPremiumPerDay": 0.25,
                "totalCollateral": 15000.0
            },
            "averages": {
                "averageDelta": 0.45,
                "averageGamma": 0.02,
                "averageTheta": -0.15,
                "averageVega": 0.3,
                "averageRho": 0.05,
                "averagePremiumPerDay": 0.25
            }
        }
    ]
}
```

## Technology Stack

-   **Python 3.11+**
-   **FastAPI**: Web framework
-   **Pydantic**: Data validation
-   **NumPy**: Numerical computations
-   **Redis**: Caching layer
-   **Docker**: Containerization
-   **Poetry**: Dependency management
-   **AWS CloudWatch**: Logging (production)

## Quick Start

### Prerequisites

-   Python 3.11+
-   Docker and Docker Compose
-   Redis server
-   Market data API access

### Installation

1. **Clone the repository**

    ```bash
    git clone <repository-url>
    cd option-engine-ai
    ```

2. **Install dependencies**

    ```bash
    poetry install
    ```

3. **Environment setup**

    ```bash
    cp .env.example ./app/.env
    # Edit .env with your configuration
    ```

4. **Docker setup**

    ```bash
    # Build and start services
    make up-build

    # Or start existing containers
    make up
    ```

### Environment Variables

Create a `.env` file in the `app/` directory with the following variables:

```env
# Market Data API Configuration
MARKET_DATA_ACCESS_TOKEN=your_api_token
MARKET_DATA_SCHEME=https
MARKET_DATA_NETLOC=api.example.com
MARKET_DATA_OPTION_EXPIRATION_ENDPOINT=option-expirations
MARKET_DATA_OPTION_CHAIN_ENDPOINT=option-chains
MARKET_DATA_METHOD=GET
MARKET_DATA_TIMEOUT=30

# Redis Configuration
REDIS_HOST=localhost
REDIS_PORT=6379

# Algorithm Configuration
ANT_COLONIZATION_NUM_ANTS_SLOPE=0.1
ANT_COLONIZATION_NUM_ITERATIONS_SLOPE=0.5
ANT_COLONIZATION_EARLY_STOPPING_THRESHOLD_SLOPE=0.1
ANT_COLONIZATION_EVAPORATION_RATE=0.9
ANT_COLONIZATION_CONTRACTS_MULTIPLIER=0.5

# Logging Configuration
LOGGING_LEVEL=local
AWS_ACCESS_KEY_ID=your_aws_key
AWS_SECRET_ACCESS_KEY=your_aws_secret
AWS_CLOUDWATCH_LOG_GROUP=option-engine-logs
AWS_CLOUDWATCH_LOG_STREAM=option-engine-stream
AWS_REGION=us-east-1
```

## Docker Deployment

### Local Development

```bash
# Build and start with hot reload
make up-build

# Start existing containers
make up

# Stop services
make stop

# Clean up
make down-remove-state
```

### Production

```bash
# Build production image
docker build -f Dockerfile.python.prod -t option-engine-ai:prod .

# Run production container
docker run -p 80:80 option-engine-ai:prod
```

## Algorithm Details

### Ant Colony Optimization (ACO)

The system uses ACO to find optimal option combinations by:

1. **Pheromone Matrix**: Tracks successful option combinations
2. **Ant Solutions**: Generates multiple portfolio candidates
3. **Evaluation**: Scores solutions based on weighted metrics
4. **Pheromone Update**: Reinforces successful patterns
5. **Evaporation**: Reduces pheromone over time to explore new solutions

### Scoring Metrics

The algorithm evaluates portfolios based on:

-   **Delta**: Price sensitivity (lower = less risk)
-   **Gamma**: Delta sensitivity (lower = less risk)
-   **Theta**: Time decay (higher = more premium)
-   **Vega**: Volatility sensitivity (lower = less risk)
-   **Rho**: Interest rate sensitivity (lower = less risk)
-   **Premium Per Day**: Daily premium collection (higher = more premium)

### Risk Management

-   **Collateral Limits**: Ensures total collateral doesn't exceed available capital
-   **Contract Limits**: Enforces minimum/maximum contract counts
-   **Early Stopping**: Prevents over-optimization with configurable thresholds

## Development

### Project Structure

```
option-engine-ai/
├── app/
│   ├── fastapi_config/          # API routes and models
│   ├── logging_config/          # Logging setup
│   ├── redis_config/            # Redis client configuration
│   ├── src/
│   │   ├── compute/             # ACO algorithm implementation
│   │   ├── extract_option_chain/ # Option data extraction
│   │   ├── extract_option_expiration/ # Expiration data
│   │   ├── result_formatter/    # Response formatting
│   │   ├── transform/           # Data transformation
│   │   └── utils/api_client/    # External API client
│   └── run_server.py           # FastAPI application entry point
├── docker-compose.yml          # Docker services configuration
├── Dockerfile.python.local     # Local development container
├── Dockerfile.python.prod      # Production container
├── Makefile                    # Development commands
├── pyproject.toml             # Python dependencies
└── README.md                  # This file
```

### Available Commands

```bash
# Development
make up                    # Start services
make up-build             # Build and start
make stop                 # Stop services
make down-remove-state    # Clean up

# Testing
make test                 # Run tests
make test-coverage        # Run tests with coverage

# Setup
make setup-local          # First-time local setup
```

### Code Quality

-   **Type Hints**: Full type annotation support
-   **Linting**: Pylint integration
-   **Error Handling**: Comprehensive exception handling
-   **Logging**: Structured logging with CloudWatch integration

## Performance

-   **Multi-threading**: Concurrent API calls for data fetching
-   **Caching**: Redis-based response caching
-   **Early Stopping**: Configurable algorithm termination
-   **Memory Management**: Efficient data structure usage

## Security

-   **Input Validation**: Pydantic model validation
-   **Error Handling**: Secure error responses
-   **Environment Variables**: Sensitive data protection
-   **API Authentication**: Token-based API access

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions, please contact [chambersderic@gmail.com](mailto:chambersderic@gmail.com).

## Version History

-   **v0.1.0**: Initial release with ACO algorithm implementation
