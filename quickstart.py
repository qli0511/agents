#!/usr/bin/env python3
"""
Quick Start Guide for Finance Agent
Run this script to test the agent with mock data or real API calls
"""

import os
import sys


def check_environment():
    """Check if environment is properly set up"""
    print("🔍 Checking Environment Setup...\n")

    required_vars = {
        "ALPHA_VANTAGE_API_KEY": "Get free API key from https://www.alphavantage.co/support/#api-key",
        "ANTHROPIC_API_KEY": "Get API key from https://console.anthropic.com/ (or use OPENAI_API_KEY)",
    }

    missing = []
    for var, instruction in required_vars.items():
        if var == "ANTHROPIC_API_KEY" and os.getenv("OPENAI_API_KEY"):
            print(f"✅ OPENAI_API_KEY found (alternative to ANTHROPIC_API_KEY)")
            continue

        if not os.getenv(var):
            print(f"❌ {var} not found")
            print(f"   → {instruction}\n")
            missing.append(var)
        else:
            masked = os.getenv(var)[:10] + "..." if len(os.getenv(var)) > 10 else "***"
            print(f"✅ {var} found: {masked}\n")

    if missing and "ANTHROPIC_API_KEY" in missing and not os.getenv("OPENAI_API_KEY"):
        return False

    return len([m for m in missing if m != "ANTHROPIC_API_KEY"]) == 0


def check_dependencies():
    """Check if required packages are installed"""
    print("\n📦 Checking Dependencies...\n")

    packages = {
        "torch": "PyTorch",
        "requests": "HTTP library",
        "anthropic": "Anthropic Claude API (optional)",
        "openai": "OpenAI GPT API (optional)",
    }

    missing = []
    for package, description in packages.items():
        try:
            __import__(package)
            print(f"✅ {package} - {description}")
        except ImportError:
            if package not in ["anthropic", "openai"]:
                print(f"❌ {package} - {description}")
                missing.append(package)
            else:
                print(f"⚠️  {package} - {description} (optional)")

    if missing:
        print(f"\n❌ Missing dependencies: {', '.join(missing)}")
        print("Run: pip install -r requirements.txt")
        return False

    return True


def run_demo():
    """Run a demo analysis"""
    print("\n" + "=" * 70)
    print("🚀 Running Finance Agent Demo")
    print("=" * 70 + "\n")

    from build_agent import FinanceAgent

    # Determine which LLM provider to use
    llm_provider = "anthropic" if os.getenv("ANTHROPIC_API_KEY") else "openai"
    print(f"Using LLM Provider: {llm_provider.upper()}\n")

    # Initialize agent
    agent = FinanceAgent(llm_provider=llm_provider)

    # Simple analysis
    symbol = "AAPL"
    print(f"📊 Analyzing {symbol} for 5-year investment horizon...\n")
    print("This will take 30-60 seconds as the agent gathers data...\n")

    try:
        result = agent.analyze_stock(symbol, investment_horizon="5y")

        print("\n" + "=" * 70)
        print("📈 ANALYSIS COMPLETE")
        print("=" * 70 + "\n")
        print(result["analysis"])
        print(f"\n✅ Analysis completed in {result['iterations']} iterations")

    except Exception as e:
        print(f"\n❌ Error during analysis: {str(e)}")
        print("\nCommon issues:")
        print("1. API rate limit exceeded (wait a minute and try again)")
        print("2. Invalid API key (check your environment variables)")
        print("3. Network connection issue")
        return False

    return True


def main():
    """Main function"""
    print("\n" + "=" * 70)
    print("🤖 Finance Agent - Quick Start Guide")
    print("=" * 70 + "\n")

    # Check environment
    if not check_environment():
        print(
            "\n❌ Environment setup incomplete. Please set required environment variables:"
        )
        print("\nOn Linux/Mac:")
        print("  export ALPHA_VANTAGE_API_KEY='your_key_here'")
        print("  export ANTHROPIC_API_KEY='your_key_here'  # or OPENAI_API_KEY")
        print("\nOn Windows:")
        print("  set ALPHA_VANTAGE_API_KEY=your_key_here")
        print("  set ANTHROPIC_API_KEY=your_key_here  # or OPENAI_API_KEY")
        return 1

    # Check dependencies
    if not check_dependencies():
        return 1

    print("\n✅ Environment check passed!\n")

    # Ask user if they want to run demo
    try:
        response = (
            input("Would you like to run a demo analysis? (y/n): ").strip().lower()
        )
        if response in ["y", "yes"]:
            success = run_demo()
            if success:
                print("\n" + "=" * 70)
                print("🎉 Demo completed successfully!")
                print("=" * 70)
                print("\nNext steps:")
                print("1. Modify build_agent.py to customize the agent")
                print("2. Try analyzing different stocks")
                print("3. Compare multiple stocks using agent.compare_stocks()")
                print("4. Read README.md for more examples and documentation")
                print("\nHappy investing! 📈")
            return 0 if success else 1
        else:
            print("\nSkipping demo. You can run the agent by importing FinanceAgent:")
            print("\n  from build_agent import FinanceAgent")
            print("  agent = FinanceAgent(llm_provider='anthropic')")
            print("  result = agent.analyze_stock('AAPL', '5y')")
            return 0
    except KeyboardInterrupt:
        print("\n\nDemo cancelled by user.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
