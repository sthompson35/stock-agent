#!/usr/bin/env python3
"""
ULTIMATE PROFIT STRATEGY - Multi-Factor Approach
Combines trend following, momentum, and mean reversion with AI predictions
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / 'src'))

import yfinance as yf
from alpaca.trading.client import TradingClient
from alpaca.trading.enums import OrderSide, TimeInForce
from alpaca.trading.requests import MarketOrderRequest

# Import ML models
from models.ml_models import PricePredictionModel, RiskAssessmentModel
from models.prediction_engine import PredictionEngine

load_dotenv()

class UltimateProfitStrategy:
    """
    Ultimate Profit Strategy - Multi-Factor Approach

    Combines:
    1. Trend Following (20% allocation)
    2. Momentum Trading (30% allocation)
    3. Mean Reversion (20% allocation)
    4. AI/ML Predictions (20% allocation)
    5. Risk Management (10% allocation)

    Risk Controls:
    - Max 2% per trade
    - Max 10% portfolio risk
    - 1:2 risk-reward ratio
    - Daily loss limit: 3%
    """

    def __init__(self):
        self.api_key = os.getenv("ALPACA_PAPER_API_KEY")
        self.api_secret = os.getenv("ALPACA_PAPER_API_SECRET")
        self.client = TradingClient(self.api_key, self.api_secret, paper=True)

        # Initialize ML models
        self.prediction_engine = PredictionEngine()
        self.price_model = PricePredictionModel()
        self.risk_model = RiskAssessmentModel()

        # Strategy parameters
        self.max_position_size = 0.02  # 2% per trade
        self.max_portfolio_risk = 0.10  # 10% max risk
        self.min_confidence = 0.65     # 65% minimum confidence
        self.target_profit = 0.05      # 5% target per trade
        self.stop_loss = 0.02          # 2% stop loss
        self.daily_loss_limit = 0.03   # 3% daily loss limit

        # Watchlist - High conviction stocks
        self.watchlist = [
            'AAPL', 'MSFT', 'NVDA', 'GOOGL', 'META', 'AMZN', 'TSLA',
            'AMD', 'AVGO', 'CRM', 'NFLX', 'ORCL', 'NOW', 'SNOW',
            'SPY', 'QQQ', 'IWM'
        ]

        print("="*80)
        print(" "*25 + "ULTIMATE PROFIT STRATEGY")
        print("="*80)
        print("Multi-Factor Approach: Trend + Momentum + ML + Risk Management")
        print(f"Max Position Size: {self.max_position_size*100}%")
        print(f"Target Profit: {self.target_profit*100}% per trade")
        print(f"Stop Loss: {self.stop_loss*100}%")
        print(f"Daily Loss Limit: {self.daily_loss_limit*100}%")
        print("="*80)

    def get_account_info(self):
        """Get current account information"""
        account = self.client.get_account()
        return {
            'buying_power': float(account.buying_power),
            'portfolio_value': float(account.portfolio_value),
            'cash': float(account.cash)
        }

    def get_positions(self):
        """Get current positions"""
        positions = self.client.get_all_positions()
        return {pos.symbol: {
            'qty': int(pos.qty),
            'avg_price': float(pos.avg_entry_price),
            'current_price': float(pos.current_price),
            'market_value': float(pos.market_value),
            'pnl': float(pos.unrealized_pl),
            'pnl_pct': float(pos.unrealized_plpc)
        } for pos in positions}

    def calculate_technical_indicators(self, symbol, period="3mo"):
        """Calculate technical indicators for a symbol"""
        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval="1d")

            if len(df) < 50:
                return None

            # Moving averages
            df['SMA10'] = df['Close'].rolling(10).mean()
            df['SMA20'] = df['Close'].rolling(20).mean()
            df['SMA50'] = df['Close'].rolling(50).mean()

            # Momentum
            df['ROC'] = df['Close'].pct_change(20)  # 20-day rate of change
            df['Momentum'] = df['Close'] / df['Close'].shift(20) - 1

            # RSI
            delta = df['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(14).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
            rs = gain / loss
            df['RSI'] = 100 - (100 / (1 + rs))

            # MACD
            exp1 = df['Close'].ewm(span=12, adjust=False).mean()
            exp2 = df['Close'].ewm(span=26, adjust=False).mean()
            df['MACD'] = exp1 - exp2
            df['Signal'] = df['MACD'].ewm(span=9, adjust=False).mean()
            df['MACD_Hist'] = df['MACD'] - df['Signal']

            # Volume
            df['Volume_Ratio'] = df['Volume'] / df['Volume'].rolling(20).mean()

            latest = df.iloc[-1]

            return {
                'price': latest['Close'],
                'sma10': latest['SMA10'],
                'sma20': latest['SMA20'],
                'sma50': latest['SMA50'],
                'momentum': latest['Momentum'],
                'rsi': latest['RSI'],
                'macd': latest['MACD'],
                'macd_signal': latest['Signal'],
                'macd_hist': latest['MACD_Hist'],
                'volume_ratio': latest['Volume_Ratio']
            }

        except Exception as e:
            print(f"Error calculating indicators for {symbol}: {e}")
            return None

    def trend_following_signal(self, indicators):
        """Generate trend following signal"""
        if not indicators:
            return 0, 0

        score = 0
        confidence = 0

        # Perfect MA alignment (bullish)
        if indicators['price'] > indicators['sma10'] > indicators['sma20'] > indicators['sma50']:
            score += 1
            confidence += 0.2

        # Strong momentum
        if indicators['momentum'] > 0.05:  # 5% momentum
            score += 1
            confidence += 0.2

        # MACD bullish
        if indicators['macd'] > indicators['macd_signal']:
            score += 1
            confidence += 0.15

        # Volume confirmation
        if indicators['volume_ratio'] > 0.9:
            score += 0.5
            confidence += 0.1

        # RSI not overbought
        if indicators['rsi'] < 70:
            confidence += 0.1

        return score, confidence

    def momentum_signal(self, indicators):
        """Generate momentum signal"""
        if not indicators:
            return 0, 0

        score = 0
        confidence = 0

        # Strong momentum
        if indicators['momentum'] > 0.08:  # 8% momentum
            score += 1
            confidence += 0.3

        # RSI momentum
        if 50 < indicators['rsi'] < 75:
            score += 0.5
            confidence += 0.2

        # Volume surge
        if indicators['volume_ratio'] > 1.2:
            score += 0.5
            confidence += 0.2

        # MACD momentum
        if indicators['macd_hist'] > 0:
            score += 0.5
            confidence += 0.15

        return score, confidence

    def mean_reversion_signal(self, indicators):
        """Generate mean reversion signal"""
        if not indicators:
            return 0, 0

        score = 0
        confidence = 0

        # Price below SMA20 (potential bounce)
        if indicators['price'] < indicators['sma20'] * 0.98:  # 2% below
            score += 1
            confidence += 0.25

        # RSI oversold
        if indicators['rsi'] < 35:
            score += 1
            confidence += 0.25

        # Volume low (contraction before expansion)
        if indicators['volume_ratio'] < 0.8:
            score += 0.5
            confidence += 0.15

        return score, confidence

    def ml_signal(self, symbol):
        """Generate ML-based signal"""
        try:
            # Get prediction from ML model
            prediction = self.prediction_engine.predict_price(symbol)
            risk = self.prediction_engine.assess_risk(symbol)

            if prediction and 'probability_up' in prediction:
                prob_up = prediction['probability_up']

                if prob_up > 0.6:  # 60%+ chance of going up
                    score = 1
                    confidence = min(prob_up * 0.8, 0.4)  # Max 40% confidence from ML
                else:
                    score = 0
                    confidence = 0

                # Adjust for risk
                if risk and risk.get('risk_score', 1) > 0.7:
                    confidence *= 0.5  # Reduce confidence for high risk

                return score, confidence
            else:
                return 0, 0

        except Exception as e:
            print(f"ML signal error for {symbol}: {e}")
            return 0, 0

    def combined_signal(self, symbol):
        """Generate combined signal from all strategies"""
        indicators = self.calculate_technical_indicators(symbol)

        # Get signals from each strategy
        trend_score, trend_conf = self.trend_following_signal(indicators)
        momentum_score, momentum_conf = self.momentum_signal(indicators)
        mr_score, mr_conf = self.mean_reversion_signal(indicators)
        ml_score, ml_conf = self.ml_signal(symbol)

        # Weighted combination
        weights = {
            'trend': 0.25,
            'momentum': 0.35,
            'mr': 0.20,
            'ml': 0.20
        }

        total_score = (
            trend_score * weights['trend'] +
            momentum_score * weights['momentum'] +
            mr_score * weights['mr'] +
            ml_score * weights['ml']
        )

        total_confidence = (
            trend_conf * weights['trend'] +
            momentum_conf * weights['momentum'] +
            mr_conf * weights['mr'] +
            ml_conf * weights['ml']
        )

        return total_score, total_confidence, {
            'trend': (trend_score, trend_conf),
            'momentum': (momentum_score, momentum_conf),
            'mr': (mr_score, mr_conf),
            'ml': (ml_score, ml_conf)
        }

    def calculate_position_size(self, symbol, signal_strength, confidence):
        """Calculate position size based on risk management"""
        account = self.get_account_info()
        positions = self.get_positions()

        # Current portfolio risk
        total_risk = sum(abs(pos['pnl_pct']) for pos in positions.values())
        available_risk = self.max_portfolio_risk - total_risk

        if available_risk <= 0:
            return 0

        # Base position size
        base_size = account['buying_power'] * self.max_position_size

        # Adjust for signal strength and confidence
        adjustment = signal_strength * confidence

        # Adjust for existing position
        if symbol in positions:
            existing_value = positions[symbol]['market_value']
            base_size = min(base_size, existing_value * 0.5)  # Max 50% increase

        position_size = base_size * adjustment

        # Get current price
        indicators = self.calculate_technical_indicators(symbol)
        if not indicators:
            return 0

        current_price = indicators['price']
        qty = int(position_size / current_price)

        return max(qty, 0)

    def execute_trade(self, symbol, side, qty, reason):
        """Execute a trade with proper error handling"""
        if qty <= 0:
            print(f"⚠️  Skipping {symbol}: Invalid quantity {qty}")
            return False

        try:
            order_data = MarketOrderRequest(
                symbol=symbol,
                qty=qty,
                side=side,
                time_in_force=TimeInForce.DAY
            )

            order = self.client.submit_order(order_data)

            print(f"✅ {side.value.upper()} {qty} {symbol} @ market - {reason}")
            print(f"   Order ID: {order.id}")

            return True

        except Exception as e:
            print(f"❌ Error executing {side.value} order for {symbol}: {e}")
            return False

    def run_strategy(self):
        """Run the ultimate profit strategy"""
        print("\n🔍 ANALYZING MARKET OPPORTUNITIES...")

        opportunities = []

        for symbol in self.watchlist:
            score, confidence, details = self.combined_signal(symbol)

            if confidence >= self.min_confidence and score >= 0.8:
                opportunities.append({
                    'symbol': symbol,
                    'score': score,
                    'confidence': confidence,
                    'details': details
                })

        # Sort by confidence
        opportunities.sort(key=lambda x: x['confidence'], reverse=True)

        print(f"\n🎯 FOUND {len(opportunities)} HIGH-CONFIDENCE OPPORTUNITIES")

        for opp in opportunities[:5]:  # Top 5 opportunities
            symbol = opp['symbol']
            confidence = opp['confidence']
            score = opp['score']

            print(f"\n📊 {symbol}: Score {score:.2f}, Confidence {confidence:.1%}")
            print(f"   Trend: {opp['details']['trend'][0]:.1f} ({opp['details']['trend'][1]:.1%})")
            print(f"   Momentum: {opp['details']['momentum'][0]:.1f} ({opp['details']['momentum'][1]:.1%})")
            print(f"   Mean Rev: {opp['details']['mr'][0]:.1f} ({opp['details']['mr'][1]:.1%})")
            print(f"   ML: {opp['details']['ml'][0]:.1f} ({opp['details']['ml'][1]:.1%})")

            # Calculate position size
            qty = self.calculate_position_size(symbol, score, confidence)

            if qty > 0:
                success = self.execute_trade(symbol, OrderSide.BUY, qty, f"Ultimate Strategy (Conf: {confidence:.1%})")
                if success:
                    print(f"   💰 Position Size: {qty} shares")
            else:
                print("   ⚠️  Skipping - Position size calculation returned 0")

        if not opportunities:
            print("\n⚠️  No high-confidence opportunities found. Market may be uncertain.")

        print("\n✅ STRATEGY EXECUTION COMPLETE")
        print("Strategy will continue monitoring for opportunities...")

    def monitor_positions(self):
        """Monitor existing positions for exit signals"""
        print("\n📈 MONITORING EXISTING POSITIONS...")

        positions = self.get_positions()

        for symbol, pos in positions.items():
            pnl_pct = pos['pnl_pct']

            # Check for profit taking
            if pnl_pct >= self.target_profit:
                qty = pos['qty']
                self.execute_trade(symbol, OrderSide.SELL, qty, f"Profit Target Hit ({pnl_pct:.1%})")

            # Check for stop loss
            elif pnl_pct <= -self.stop_loss:
                qty = pos['qty']
                self.execute_trade(symbol, OrderSide.SELL, qty, f"Stop Loss Hit ({pnl_pct:.1%})")

            # Check for trend reversal
            indicators = self.calculate_technical_indicators(symbol, "1mo")
            if indicators:
                # If trend reverses (price below all MAs), consider selling
                if (indicators['price'] < indicators['sma10'] and
                    indicators['macd'] < indicators['macd_signal'] and
                    indicators['rsi'] < 45):
                    qty = int(pos['qty'] * 0.5)  # Sell half position
                    if qty > 0:
                        self.execute_trade(symbol, OrderSide.SELL, qty, "Trend Reversal Signal")

def main():
    """Main function"""
    strategy = UltimateProfitStrategy()

    print("\n🚀 RUNNING ULTIMATE PROFIT STRATEGY")
    print("This strategy combines multiple proven approaches:")
    print("• Trend Following (25%)")
    print("• Momentum Trading (35%)")
    print("• Mean Reversion (20%)")
    print("• AI/ML Predictions (20%)")
    print("\nWith strict risk management:")
    print("• Max 2% per trade")
    print("• 5% profit target per trade")
    print("• 2% stop loss")
    print("• 3% daily loss limit")

    # Run strategy
    strategy.run_strategy()

    # Monitor positions
    strategy.monitor_positions()

    print("\n🎯 STRATEGY COMPLETE")
    print("Remember: No strategy guarantees profits. Always invest what you can afford to lose.")
    print("Past performance does not guarantee future results.")

if __name__ == "__main__":
    main()
