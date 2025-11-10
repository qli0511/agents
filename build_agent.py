import json
import os
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any, Callable, Dict, List, Optional

import requests
import torch


@dataclass
class ToolResult:
    """Result from a tool execution"""

    success: bool
    data: Any
    error: Optional[str] = None
    metadata: Optional[Dict] = None


class FinancialTool(ABC):
    """Base class for financial tools"""

    @abstractmethod
    def execute(self, **kwargs) -> ToolResult:
        """Execute the tool with given parameters"""
        pass

    @abstractmethod
    def get_schema(self) -> Dict:
        """Return the tool's schema for LLM function calling"""
        pass


class StockDataTool(FinancialTool):
    """Tool to fetch historical stock data and current prices"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("ALPHA_VANTAGE_API_KEY")
        self.base_url = "https://www.alphavantage.co/query"

    def execute(self, symbol: str, period: str = "1y") -> ToolResult:
        """
        Fetch stock data for a given symbol

        Args:
            symbol: Stock ticker symbol (e.g., 'AAPL', 'GOOGL')
            period: Time period ('1y', '3y', '5y')
        """
        try:
            # Fetch daily time series data
            params = {
                "function": "TIME_SERIES_DAILY",
                "symbol": symbol,
                "apikey": self.api_key,
                "outputsize": "full",
            }

            response = requests.get(self.base_url, params=params)
            data = response.json()

            if "Error Message" in data:
                return ToolResult(
                    success=False, data=None, error=f"Invalid symbol: {symbol}"
                )

            if "Time Series (Daily)" not in data:
                return ToolResult(
                    success=False,
                    data=None,
                    error="API limit reached or invalid response",
                )

            time_series = data["Time Series (Daily)"]

            # Calculate key metrics
            prices = [
                float(v["4. close"]) for v in list(time_series.values())[:252]
            ]  # ~1 year
            current_price = prices[0]
            year_ago_price = prices[-1] if len(prices) > 0 else current_price

            return_1y = ((current_price - year_ago_price) / year_ago_price) * 100

            return ToolResult(
                success=True,
                data={
                    "symbol": symbol,
                    "current_price": current_price,
                    "return_1y": return_1y,
                    "price_history": prices[:30],  # Last 30 days
                    "volatility": self._calculate_volatility(prices),
                },
                metadata={"fetched_at": datetime.now().isoformat()},
            )

        except Exception as e:
            return ToolResult(success=False, data=None, error=str(e))

    def _calculate_volatility(self, prices: List[float]) -> float:
        """Calculate price volatility (standard deviation)"""
        if len(prices) < 2:
            return 0.0
        mean = sum(prices) / len(prices)
        variance = sum((p - mean) ** 2 for p in prices) / len(prices)
        return variance**0.5

    def get_schema(self) -> Dict:
        return {
            "name": "get_stock_data",
            "description": "Fetch historical stock price data, current price, returns, and volatility",
            "parameters": {
                "type": "object",
                "properties": {
                    "symbol": {
                        "type": "string",
                        "description": "Stock ticker symbol (e.g., AAPL, MSFT, GOOGL)",
                    },
                    "period": {
                        "type": "string",
                        "description": "Time period to analyze",
                        "enum": ["1y", "3y", "5y"],
                    },
                },
                "required": ["symbol"],
            },
        }


class FinancialStatementsTool(FinancialTool):
    """Tool to fetch company financial statements (Income, Balance Sheet, Cash Flow)"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("ALPHA_VANTAGE_API_KEY")
        self.base_url = "https://www.alphavantage.co/query"

    def execute(self, symbol: str, statement_type: str = "income") -> ToolResult:
        """
        Fetch financial statements

        Args:
            symbol: Stock ticker symbol
            statement_type: Type of statement ('income', 'balance', 'cashflow')
        """
        try:
            function_map = {
                "income": "INCOME_STATEMENT",
                "balance": "BALANCE_SHEET",
                "cashflow": "CASH_FLOW",
            }

            params = {
                "function": function_map.get(statement_type, "INCOME_STATEMENT"),
                "symbol": symbol,
                "apikey": self.api_key,
            }

            response = requests.get(self.base_url, params=params)
            data = response.json()

            if "Error Message" in data:
                return ToolResult(
                    success=False, data=None, error=f"Invalid symbol: {symbol}"
                )

            # Extract annual reports
            key_map = {
                "income": "annualReports",
                "balance": "annualReports",
                "cashflow": "annualReports",
            }

            reports_key = key_map.get(statement_type, "annualReports")

            if reports_key not in data:
                return ToolResult(
                    success=False, data=None, error="No financial data available"
                )

            reports = data[reports_key][:5]  # Last 5 years

            # Calculate key metrics
            metrics = self._calculate_financial_metrics(reports, statement_type)

            return ToolResult(
                success=True,
                data={
                    "symbol": symbol,
                    "statement_type": statement_type,
                    "reports": reports,
                    "metrics": metrics,
                },
            )

        except Exception as e:
            return ToolResult(success=False, data=None, error=str(e))

    def _calculate_financial_metrics(
        self, reports: List[Dict], statement_type: str
    ) -> Dict:
        """Calculate growth rates and trends"""
        if len(reports) < 2:
            return {}

        metrics = {}

        if statement_type == "income":
            revenues = []
            earnings = []

            for report in reports:
                revenues.append(float(report.get("totalRevenue", 0)))
                earnings.append(float(report.get("netIncome", 0)))

            # Calculate growth rates
            if len(revenues) >= 2 and revenues[-1] != 0:
                revenue_growth = (
                    ((revenues[0] - revenues[-1]) / revenues[-1]) * 100 / len(revenues)
                )
                metrics["avg_revenue_growth_rate"] = revenue_growth

            if len(earnings) >= 2 and earnings[-1] != 0:
                earnings_growth = (
                    ((earnings[0] - earnings[-1]) / earnings[-1]) * 100 / len(earnings)
                )
                metrics["avg_earnings_growth_rate"] = earnings_growth

            # Profit margins
            if revenues and revenues[0] != 0:
                metrics["profit_margin"] = (earnings[0] / revenues[0]) * 100

        return metrics

    def get_schema(self) -> Dict:
        return {
            "name": "get_financial_statements",
            "description": "Fetch company financial statements including income statement, balance sheet, and cash flow",
            "parameters": {
                "type": "object",
                "properties": {
                    "symbol": {"type": "string", "description": "Stock ticker symbol"},
                    "statement_type": {
                        "type": "string",
                        "description": "Type of financial statement",
                        "enum": ["income", "balance", "cashflow"],
                    },
                },
                "required": ["symbol"],
            },
        }


class MarketNewsTool(FinancialTool):
    """Tool to fetch market news and sentiment"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("NEWS_API_KEY")
        self.alpha_vantage_key = os.getenv("ALPHA_VANTAGE_API_KEY")

    def execute(self, symbol: str, limit: int = 10) -> ToolResult:
        """
        Fetch recent news for a stock

        Args:
            symbol: Stock ticker symbol
            limit: Number of news articles to fetch
        """
        try:
            # Using Alpha Vantage News & Sentiment API
            url = "https://www.alphavantage.co/query"
            params = {
                "function": "NEWS_SENTIMENT",
                "tickers": symbol,
                "apikey": self.alpha_vantage_key,
                "limit": limit,
            }

            response = requests.get(url, params=params)
            data = response.json()

            if "feed" not in data:
                return ToolResult(
                    success=False, data=None, error="No news data available"
                )

            news_items = []
            overall_sentiment = 0

            for item in data["feed"][:limit]:
                news_items.append(
                    {
                        "title": item.get("title"),
                        "summary": item.get("summary"),
                        "source": item.get("source"),
                        "published_at": item.get("time_published"),
                        "sentiment_score": float(
                            item.get("overall_sentiment_score", 0)
                        ),
                    }
                )
                overall_sentiment += float(item.get("overall_sentiment_score", 0))

            avg_sentiment = overall_sentiment / len(news_items) if news_items else 0

            return ToolResult(
                success=True,
                data={
                    "symbol": symbol,
                    "news": news_items,
                    "average_sentiment": avg_sentiment,
                    "sentiment_label": self._get_sentiment_label(avg_sentiment),
                },
            )

        except Exception as e:
            return ToolResult(success=False, data=None, error=str(e))

    def _get_sentiment_label(self, score: float) -> str:
        """Convert sentiment score to label"""
        if score > 0.25:
            return "Very Positive"
        elif score > 0.05:
            return "Positive"
        elif score > -0.05:
            return "Neutral"
        elif score > -0.25:
            return "Negative"
        else:
            return "Very Negative"

    def get_schema(self) -> Dict:
        return {
            "name": "get_market_news",
            "description": "Fetch recent market news and sentiment analysis for a stock",
            "parameters": {
                "type": "object",
                "properties": {
                    "symbol": {"type": "string", "description": "Stock ticker symbol"},
                    "limit": {
                        "type": "integer",
                        "description": "Number of news articles to fetch",
                        "default": 10,
                    },
                },
                "required": ["symbol"],
            },
        }


class CompanyOverviewTool(FinancialTool):
    """Tool to get company overview and key metrics"""

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("ALPHA_VANTAGE_API_KEY")
        self.base_url = "https://www.alphavantage.co/query"

    def execute(self, symbol: str) -> ToolResult:
        """
        Fetch company overview

        Args:
            symbol: Stock ticker symbol
        """
        try:
            params = {"function": "OVERVIEW", "symbol": symbol, "apikey": self.api_key}

            response = requests.get(self.base_url, params=params)
            data = response.json()

            if "Symbol" not in data:
                return ToolResult(success=False, data=None, error="Company not found")

            overview = {
                "symbol": data.get("Symbol"),
                "name": data.get("Name"),
                "sector": data.get("Sector"),
                "industry": data.get("Industry"),
                "market_cap": data.get("MarketCapitalization"),
                "pe_ratio": data.get("PERatio"),
                "peg_ratio": data.get("PEGRatio"),
                "dividend_yield": data.get("DividendYield"),
                "eps": data.get("EPS"),
                "beta": data.get("Beta"),
                "52week_high": data.get("52WeekHigh"),
                "52week_low": data.get("52WeekLow"),
                "description": data.get("Description"),
            }

            return ToolResult(success=True, data=overview)

        except Exception as e:
            return ToolResult(success=False, data=None, error=str(e))

    def get_schema(self) -> Dict:
        return {
            "name": "get_company_overview",
            "description": "Get comprehensive company overview including sector, industry, valuation metrics, and description",
            "parameters": {
                "type": "object",
                "properties": {
                    "symbol": {"type": "string", "description": "Stock ticker symbol"}
                },
                "required": ["symbol"],
            },
        }


class FinanceAgent:
    """
    Finance Agent for long-term stock investment recommendations
    Uses LLM with tool calling to analyze stocks comprehensively
    """

    def __init__(self, llm_provider: str = "openai", api_key: Optional[str] = None):
        """
        Initialize the Finance Agent

        Args:
            llm_provider: 'openai' or 'anthropic'
            api_key: API key for the LLM provider
        """
        self.llm_provider = llm_provider
        self.api_key = api_key or os.getenv(
            "OPENAI_API_KEY" if llm_provider == "openai" else "ANTHROPIC_API_KEY"
        )

        # Initialize tools
        self.tools = {
            "get_stock_data": StockDataTool(),
            "get_financial_statements": FinancialStatementsTool(),
            "get_market_news": MarketNewsTool(),
            "get_company_overview": CompanyOverviewTool(),
        }

        # Memory for storing analysis
        self.memory = []
        self.max_iterations = 10

    def _call_llm(
        self, messages: List[Dict], tools: Optional[List[Dict]] = None
    ) -> Dict:
        """Call the LLM with tool calling support"""

        if self.llm_provider == "openai":
            import openai

            client = openai.OpenAI(api_key=self.api_key)

            kwargs = {
                "model": "gpt-4-turbo-preview",
                "messages": messages,
                "temperature": 0.1,
            }

            if tools:
                kwargs["tools"] = [
                    {"type": "function", "function": tool} for tool in tools
                ]
                kwargs["tool_choice"] = "auto"

            response = client.chat.completions.create(**kwargs)

            return {
                "content": response.choices[0].message.content,
                "tool_calls": response.choices[0].message.tool_calls,
                "finish_reason": response.choices[0].finish_reason,
            }

        elif self.llm_provider == "anthropic":
            import anthropic

            client = anthropic.Anthropic(api_key=self.api_key)

            kwargs = {
                "model": "claude-3-5-sonnet-20241022",
                "messages": messages,
                "max_tokens": 4096,
                "temperature": 0.1,
            }

            if tools:
                kwargs["tools"] = tools

            response = client.messages.create(**kwargs)

            # Parse response
            tool_calls = []
            content = ""

            for block in response.content:
                if block.type == "text":
                    content = block.text
                elif block.type == "tool_use":
                    tool_calls.append(
                        {
                            "id": block.id,
                            "function": {
                                "name": block.name,
                                "arguments": json.dumps(block.input),
                            },
                        }
                    )

            return {
                "content": content,
                "tool_calls": tool_calls if tool_calls else None,
                "finish_reason": response.stop_reason,
            }

        else:
            raise ValueError(f"Unsupported LLM provider: {self.llm_provider}")

    def _execute_tool(self, tool_name: str, arguments: Dict) -> ToolResult:
        """Execute a tool by name"""
        if tool_name not in self.tools:
            return ToolResult(
                success=False, data=None, error=f"Unknown tool: {tool_name}"
            )

        return self.tools[tool_name].execute(**arguments)

    def analyze_stock(self, symbol: str, investment_horizon: str = "5y") -> Dict:
        """
        Analyze a stock for long-term investment

        Args:
            symbol: Stock ticker symbol
            investment_horizon: Investment time horizon ('2y', '3y', '5y')

        Returns:
            Comprehensive analysis and recommendation
        """

        # Build the system prompt
        system_prompt = f"""You are an expert financial analyst specializing in long-term stock investments.

Your task is to analyze the stock {symbol} for a {investment_horizon} investment horizon and provide a comprehensive recommendation.

You have access to the following tools:
1. get_company_overview - Get company overview, sector, valuation metrics
2. get_stock_data - Get historical price data, returns, volatility
3. get_financial_statements - Get income statement, balance sheet, cash flow
4. get_market_news - Get recent news and sentiment analysis

Analysis Framework:
1. Company Overview: Understand the business, sector, competitive position
2. Financial Health: Analyze revenue growth, profitability, cash flow trends
3. Valuation: Assess if the stock is fairly valued (P/E, PEG ratios)
4. Market Sentiment: Review recent news and market sentiment
5. Future Outlook: Predict potential growth based on trends and market position
6. Risk Assessment: Identify key risks (competition, regulation, market conditions)

After gathering all data, provide:
- Investment Rating: Strong Buy / Buy / Hold / Sell / Strong Sell
- Target Price Range (2-5 years)
- Expected Annual Return
- Risk Level: Low / Medium / High
- Key Reasons for recommendation
- Major Risks to consider

Be thorough and use all available tools to gather comprehensive data."""

        messages = [
            {"role": "system", "content": system_prompt},
            {
                "role": "user",
                "content": f"Analyze {symbol} for long-term investment ({investment_horizon} horizon). Provide a detailed recommendation with supporting data.",
            },
        ]

        # Get tool schemas
        tool_schemas = [tool.get_schema() for tool in self.tools.values()]

        iteration = 0

        while iteration < self.max_iterations:
            iteration += 1

            # Call LLM
            response = self._call_llm(messages, tools=tool_schemas)

            # Check if we need to call tools
            if response["tool_calls"]:
                # Add assistant message with tool calls
                if self.llm_provider == "openai":
                    messages.append(
                        {
                            "role": "assistant",
                            "content": response["content"],
                            "tool_calls": response["tool_calls"],
                        }
                    )
                else:  # anthropic
                    messages.append(
                        {
                            "role": "assistant",
                            "content": [
                                {"type": "text", "text": response["content"] or ""}
                            ]
                            + [
                                {
                                    "type": "tool_use",
                                    "id": tc["id"],
                                    "name": tc["function"]["name"],
                                    "input": json.loads(tc["function"]["arguments"]),
                                }
                                for tc in response["tool_calls"]
                            ],
                        }
                    )

                # Execute tools
                tool_results = []

                for tool_call in response["tool_calls"]:
                    func_name = tool_call["function"]["name"]
                    func_args = json.loads(tool_call["function"]["arguments"])

                    print(f"\n🔧 Calling tool: {func_name} with args: {func_args}")

                    result = self._execute_tool(func_name, func_args)

                    if result.success:
                        print(f"✅ Tool succeeded")
                    else:
                        print(f"❌ Tool failed: {result.error}")

                    tool_results.append(
                        {
                            "tool_call_id": (
                                tool_call["id"]
                                if "id" in tool_call
                                else tool_call["function"]["name"]
                            ),
                            "result": result,
                        }
                    )

                # Add tool results to messages
                if self.llm_provider == "openai":
                    for tr in tool_results:
                        messages.append(
                            {
                                "role": "tool",
                                "tool_call_id": tr["tool_call_id"],
                                "content": json.dumps(
                                    {
                                        "success": tr["result"].success,
                                        "data": tr["result"].data,
                                        "error": tr["result"].error,
                                    }
                                ),
                            }
                        )
                else:  # anthropic
                    messages.append(
                        {
                            "role": "user",
                            "content": [
                                {
                                    "type": "tool_result",
                                    "tool_use_id": tr["tool_call_id"],
                                    "content": json.dumps(
                                        {
                                            "success": tr["result"].success,
                                            "data": tr["result"].data,
                                            "error": tr["result"].error,
                                        }
                                    ),
                                }
                                for tr in tool_results
                            ],
                        }
                    )

            else:
                # No more tool calls, we have the final answer
                return {
                    "symbol": symbol,
                    "analysis": response["content"],
                    "iterations": iteration,
                    "conversation": messages,
                }

        return {
            "symbol": symbol,
            "analysis": "Analysis incomplete - reached max iterations",
            "iterations": iteration,
            "conversation": messages,
        }

    def compare_stocks(
        self, symbols: List[str], investment_horizon: str = "5y"
    ) -> Dict:
        """
        Compare multiple stocks and recommend the best one

        Args:
            symbols: List of stock ticker symbols
            investment_horizon: Investment time horizon

        Returns:
            Comparative analysis and top recommendation
        """
        analyses = {}

        print(f"\n📊 Analyzing {len(symbols)} stocks for comparison...\n")

        for symbol in symbols:
            print(f"\n{'='*60}")
            print(f"Analyzing {symbol}...")
            print(f"{'='*60}")

            analysis = self.analyze_stock(symbol, investment_horizon)
            analyses[symbol] = analysis

        # Create comparison prompt
        comparison_prompt = f"""Based on the detailed analyses of the following stocks:

{json.dumps({k: v['analysis'] for k, v in analyses.items()}, indent=2)}

Please provide:
1. A comparative summary highlighting key differences
2. Your top recommendation for long-term investment ({investment_horizon})
3. Ranking of all stocks from best to worst
4. Final investment allocation suggestion if investing $100,000

Consider:
- Growth potential
- Risk/reward ratio
- Financial stability
- Market position
- Valuation"""

        messages = [{"role": "user", "content": comparison_prompt}]

        response = self._call_llm(messages)

        return {
            "individual_analyses": analyses,
            "comparison": response["content"],
            "symbols_analyzed": symbols,
        }


def main():
    """Example usage of the Finance Agent"""

    print("🤖 Finance Agent - Long-term Stock Investment Advisor\n")
    print("=" * 70)

    # Initialize agent
    # You can use 'openai' or 'anthropic'
    agent = FinanceAgent(llm_provider="anthropic")

    # Example 1: Analyze a single stock
    print("\n📈 Example 1: Single Stock Analysis")
    print("-" * 70)

    symbol = "AAPL"
    print(f"\nAnalyzing {symbol} for 5-year investment horizon...\n")

    result = agent.analyze_stock(symbol, investment_horizon="5y")

    print("\n" + "=" * 70)
    print("ANALYSIS RESULT")
    print("=" * 70)
    print(result["analysis"])
    print(f"\nCompleted in {result['iterations']} iterations")

    # Example 2: Compare multiple stocks
    print("\n\n📊 Example 2: Compare Multiple Stocks")
    print("-" * 70)

    symbols = ["AAPL", "MSFT", "GOOGL"]
    print(f"\nComparing {', '.join(symbols)} for best long-term investment...\n")

    comparison = agent.compare_stocks(symbols, investment_horizon="5y")

    print("\n" + "=" * 70)
    print("COMPARATIVE ANALYSIS")
    print("=" * 70)
    print(comparison["comparison"])


if __name__ == "__main__":
    # Note: You need to set these environment variables:
    # - ALPHA_VANTAGE_API_KEY (get from https://www.alphavantage.co/support/#api-key)
    # - OPENAI_API_KEY or ANTHROPIC_API_KEY (depending on which LLM you use)

    main()
