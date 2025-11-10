# Finance Agent - Long-term Stock Investment Advisor

A comprehensive AI-powered finance agent that analyzes stocks using real market data, financial statements, news sentiment, and provides long-term investment recommendations with predictive insights.

## 🎯 Overview

This agent helps investors make informed decisions for long-term stock investments (2-5 years) by:
- Fetching and analyzing real-time stock data
- Reviewing quarterly/annual financial reports
- Analyzing market news and sentiment
- Predicting future company performance
- Providing actionable investment recommendations with risk assessments

## 🏗️ Architecture

### Agent Components

```
┌─────────────────────────────────────────────────────────────┐
│                      Finance Agent                          │
│  (LLM-powered reasoning with tool calling)                  │
└─────────────────────────────────────────────────────────────┘
                              │
          ┌───────────────────┼───────────────────┐
          │                   │                   │
          ▼                   ▼                   ▼
┌──────────────────┐  ┌──────────────┐  ┌─────────────────┐
│  Stock Data Tool │  │ Financial    │  │ Market News &   │
│  - Price history │  │ Statements   │  │ Sentiment Tool  │
│  - Returns       │  │ - Income     │  │ - News feed     │
│  - Volatility    │  │ - Balance    │  │ - Sentiment     │
└──────────────────┘  │ - Cash Flow  │  └─────────────────┘
                      └──────────────┘
                              │
                      ┌──────────────┐
                      │ Company      │
                      │ Overview     │
                      │ - Valuation  │
                      │ - Metrics    │
                      └──────────────┘
```

### Tool-Calling Framework

The agent uses a **ReAct** (Reasoning + Acting) pattern:

1. **Thought**: LLM reasons about what information is needed
2. **Action**: Calls appropriate tools to gather data
3. **Observation**: Processes tool results
4. **Repeat**: Continues until analysis is complete
5. **Recommendation**: Provides final investment decision

## 📋 Features

### 1. **Comprehensive Data Gathering**
- Historical stock prices and performance
- Financial statements (Income, Balance Sheet, Cash Flow)
- Quarterly and annual reports
- Real-time market news
- Sentiment analysis

### 2. **Multi-dimensional Analysis**
- **Financial Health**: Revenue growth, profitability, cash flow trends
- **Valuation Metrics**: P/E ratio, PEG ratio, dividend yield
- **Market Sentiment**: News analysis and investor sentiment
- **Risk Assessment**: Volatility, beta, market conditions
- **Future Projections**: 2-5 year growth predictions

### 3. **Investment Recommendations**
- **Rating**: Strong Buy / Buy / Hold / Sell / Strong Sell
- **Target Price Range**: 2-5 year projections
- **Expected Returns**: Annual return estimates
- **Risk Level**: Low / Medium / High
- **Detailed Reasoning**: Evidence-based explanations

### 4. **Stock Comparison**
- Compare multiple stocks side-by-side
- Rank by investment potential
- Portfolio allocation suggestions

## 🚀 Getting Started

### Prerequisites

1. **Python 3.8+**
2. **API Keys** (set as environment variables):
   ```bash
   export ALPHA_VANTAGE_API_KEY="your_alpha_vantage_key"
   export ANTHROPIC_API_KEY="your_anthropic_key"  # or OPENAI_API_KEY
   ```

### Installation

```bash
# Install required packages
pip install torch requests anthropic openai

# Or using requirements.txt
pip install -r requirements.txt
```

### Get API Keys

1. **Alpha Vantage** (Free): https://www.alphavantage.co/support/#api-key
   - Provides stock data, financial statements, and news
   - Free tier: 25 requests/day

2. **Anthropic Claude** or **OpenAI**:
   - Anthropic: https://console.anthropic.com/
   - OpenAI: https://platform.openai.com/

## 💻 Usage

### Basic Example: Single Stock Analysis

```python
from build_agent import FinanceAgent

# Initialize the agent
agent = FinanceAgent(llm_provider="anthropic")

# Analyze a stock for 5-year investment
result = agent.analyze_stock(
    symbol="AAPL",
    investment_horizon="5y"
)

print(result["analysis"])
```

### Advanced Example: Compare Multiple Stocks

```python
# Compare stocks to find the best investment
comparison = agent.compare_stocks(
    symbols=["AAPL", "MSFT", "GOOGL", "NVDA"],
    investment_horizon="5y"
)

print(comparison["comparison"])
```

### Custom Analysis

```python
# Analyze with different time horizons
result_2y = agent.analyze_stock("TSLA", investment_horizon="2y")
result_3y = agent.analyze_stock("TSLA", investment_horizon="3y")
result_5y = agent.analyze_stock("TSLA", investment_horizon="5y")
```

## 🛠️ How It Works

### Step-by-Step Process

1. **User Request**: Specify stock symbol and investment horizon
   ```python
   agent.analyze_stock("AAPL", "5y")
   ```

2. **Agent Reasoning**: LLM determines what data is needed
   ```
   "I need to gather comprehensive data about Apple Inc.
   Let me start with company overview, then financials..."
   ```

3. **Tool Execution**: Agent calls tools to gather data
   ```python
   get_company_overview("AAPL")
   get_stock_data("AAPL", "5y")
   get_financial_statements("AAPL", "income")
   get_market_news("AAPL")
   ```

4. **Data Analysis**: LLM processes all gathered information
   ```
   - Revenue growth: 8% annually over 5 years
   - P/E ratio: 28.5 (slightly above sector average)
   - Sentiment: Positive (0.35 score)
   - Volatility: Medium
   ```

5. **Prediction**: Projects future performance
   ```
   Based on trends:
   - 2-year projection: 10-15% annual growth
   - 5-year projection: 8-12% annual growth
   - Target price: $220-$250
   ```

6. **Recommendation**: Provides actionable advice
   ```
   Rating: BUY
   Expected Return: 11% annually
   Risk Level: Medium
   Reasoning: Strong fundamentals, market leader...
   ```

## 📊 Analysis Framework

### The agent follows a systematic framework:

#### 1. **Company Overview**
- Business model and operations
- Sector and industry position
- Competitive advantages
- Market capitalization

#### 2. **Financial Health**
- Revenue trends (5-year analysis)
- Earnings growth
- Profit margins
- Cash flow stability
- Debt levels

#### 3. **Valuation Analysis**
- P/E ratio (compared to sector)
- PEG ratio (growth-adjusted)
- Price-to-book ratio
- Dividend yield
- Fair value estimation

#### 4. **Market Sentiment**
- Recent news analysis
- Analyst ratings
- Investor sentiment scores
- Social media trends

#### 5. **Future Outlook**
- Growth projections (2-5 years)
- Market expansion opportunities
- Technology and innovation pipeline
- Regulatory considerations

#### 6. **Risk Assessment**
- Market volatility (beta)
- Sector-specific risks
- Competition analysis
- Macroeconomic factors

## 🔧 Customization

### Add New Tools

You can extend the agent with additional tools:

```python
class EarningsCallTool(FinancialTool):
    """Analyze earnings call transcripts"""

    def execute(self, symbol: str, **kwargs) -> ToolResult:
        # Fetch and analyze earnings calls
        pass

    def get_schema(self) -> Dict:
        return {
            "name": "analyze_earnings_calls",
            "description": "Analyze earnings call transcripts",
            "parameters": {...}
        }

# Add to agent
agent.tools["analyze_earnings_calls"] = EarningsCallTool()
```

### Modify Analysis Prompt

Customize the agent's reasoning by editing the system prompt:

```python
system_prompt = """You are a value investing expert in the style of Warren Buffett.
Focus on:
- Long-term competitive advantages (moats)
- Management quality
- Capital allocation efficiency
- Intrinsic value calculation
..."""
```

### Change LLM Provider

```python
# Use OpenAI instead of Anthropic
agent = FinanceAgent(llm_provider="openai")

# Or use a local model (requires implementation)
agent = FinanceAgent(llm_provider="local", model_path="path/to/model")
```

## 📈 Example Output

```
🤖 Finance Agent Analysis for AAPL

═══════════════════════════════════════════════════════════════

COMPANY OVERVIEW
─────────────────
Name: Apple Inc.
Sector: Technology
Industry: Consumer Electronics
Market Cap: $2.8T

FINANCIAL ANALYSIS
──────────────────
Revenue Growth (5Y avg): 8.2%
Earnings Growth (5Y avg): 10.5%
Profit Margin: 25.3%
Current P/E Ratio: 28.5
PEG Ratio: 2.4

MARKET SENTIMENT
────────────────
Recent News: Very Positive (0.42 score)
- "Apple unveils new AI features"
- "Strong iPhone 15 sales in Q4"
- "Services revenue hits record high"

FUTURE PROJECTIONS
──────────────────
2-Year Outlook: 12-15% annual return
5-Year Outlook: 9-12% annual return
Target Price Range: $220 - $250

RECOMMENDATION
─────────────
Rating: ★★★★☆ BUY
Expected Annual Return: 11%
Risk Level: MEDIUM

KEY REASONS:
✓ Market leader with strong moat
✓ Growing services revenue
✓ Strong brand loyalty
✓ Innovation in AI and AR/VR
✓ Solid balance sheet

RISKS TO CONSIDER:
⚠ High valuation multiples
⚠ Regulatory scrutiny
⚠ Dependency on iPhone sales
⚠ China market exposure

═══════════════════════════════════════════════════════════════
```

## 🎓 Key Concepts

### 1. **Tool Calling / Function Calling**
The agent doesn't just generate text—it actively calls functions to retrieve real data:
- LLM decides which tool to use
- Executes the tool with appropriate parameters
- Processes the result
- Continues reasoning

### 2. **Agentic AI**
Unlike simple chatbots, this agent:
- Plans multi-step analyses
- Gathers information autonomously
- Makes decisions based on data
- Provides actionable recommendations

### 3. **ReAct Pattern**
Combines reasoning and acting in a loop:
```
Think → Act → Observe → Think → Act → ...
```

## ⚠️ Limitations & Disclaimers

1. **Not Financial Advice**: This agent is for educational purposes only. Always consult with a licensed financial advisor before making investment decisions.

2. **API Rate Limits**: Free tier APIs have limited requests per day. Consider premium plans for production use.

3. **Data Accuracy**: Market data may have delays. Real-time trading requires professional-grade data feeds.

4. **LLM Limitations**:
   - Predictions are based on historical patterns
   - Cannot predict black swan events
   - May have biases from training data

5. **Market Volatility**: Past performance doesn't guarantee future results.

## 🚧 Future Enhancements

- [ ] Technical analysis (RSI, MACD, Bollinger Bands)
- [ ] Sector rotation analysis
- [ ] Portfolio optimization
- [ ] Real-time alerts and monitoring
- [ ] Backtesting capabilities
- [ ] Integration with brokerage APIs
- [ ] Multi-asset support (crypto, bonds, commodities)
- [ ] Machine learning price predictions
- [ ] Earnings call transcript analysis
- [ ] Insider trading monitoring

## 📚 Resources

### Financial Data APIs
- **Alpha Vantage**: https://www.alphavantage.co/
- **Yahoo Finance**: https://pypi.org/project/yfinance/
- **IEX Cloud**: https://iexcloud.io/
- **Polygon.io**: https://polygon.io/

### LLM Providers
- **Anthropic Claude**: https://www.anthropic.com/
- **OpenAI GPT**: https://openai.com/
- **Google Gemini**: https://ai.google.dev/

### Learning Resources
- **Agent Design**: https://lilianweng.github.io/posts/2023-06-23-agent/
- **Tool Calling**: https://docs.anthropic.com/claude/docs/tool-use
- **Financial Analysis**: https://www.investopedia.com/

## 🤝 Contributing

Feel free to extend this agent with:
- New financial tools
- Additional analysis frameworks
- Better prediction models
- UI/Dashboard integration

## 📝 License

MIT License - Feel free to use and modify for your needs.

---

**Remember**: Investing involves risk. This agent is a tool to assist research, not a replacement for professional financial advice.

Happy Investing! 📈
