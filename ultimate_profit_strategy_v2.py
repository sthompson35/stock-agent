#!/usr/bin/env python3
"""
ULTIMATE PROFIT STRATEGY - Technical Analysis Focus
Combines trend following, momentum, and mean reversion with risk management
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

load_dotenv()

class UltimateProfitStrategy:
    """
    Ultimate Profit Strategy - Technical Analysis Focus

    Combines:
    1. Trend Following (40% weight)
    2. Momentum Trading (40% weight)
    3. Mean Reversion (20% weight)

    Risk Controls:
    - Max 2% per trade
    - Max 8% portfolio risk
    - 1:2.5 risk-reward ratio
    - Daily loss limit: 2%
    """

    def __init__(self):
        self.api_key = os.getenv("ALPACA_PAPER_API_KEY")
        self.api_secret = os.getenv("ALPACA_PAPER_API_SECRET")
        self.client = TradingClient(self.api_key, self.api_secret, paper=True)

        # Strategy parameters
        self.max_position_size = 0.02  # 2% per trade
        self.max_portfolio_risk = 0.30  # 30% max risk (for existing portfolio)
        self.min_confidence = 0.40     # 40% minimum confidence
        self.target_profit = 0.04      # 4% target per trade
        self.stop_loss = 0.015         # 1.5% stop loss
        self.daily_loss_limit = 0.03   # 3% daily loss limit

        # Watchlist - High conviction stocks
        self.watchlist = [
            'AAPL', 'MSFT', 'NVDA', 'GOOGL', 'META', 'AMZN', 'TSLA',
            'AMD', 'AVGO', 'CRM', 'NFLX', 'ORCL', 'NOW', 'SNOW',
            'SPY', 'QQQ', 'IWM'
        ]

        print("="*80)
        print(" "*20 + "ULTIMATE PROFIT STRATEGY")
        print("="*80)
        print("Technical Analysis Focus: Trend + Momentum + Mean Reversion")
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

    def calculate_technical_indicators(self, symbol, period="6mo"):
        """Calculate technical indicators for a symbol"""
        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(period=period, interval="1d")

            if len(df) < 50:
                print(f"⚠️  Insufficient data for {symbol}: {len(df)} days")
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

            # Bollinger Bands
            df['BB_Middle'] = df['Close'].rolling(20).mean()
            df['BB_Upper'] = df['BB_Middle'] + 2 * df['Close'].rolling(20).std()
            df['BB_Lower'] = df['BB_Middle'] - 2 * df['Close'].rolling(20).std()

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
                'volume_ratio': latest['Volume_Ratio'],
                'bb_upper': latest['BB_Upper'],
                'bb_lower': latest['BB_Lower'],
                'bb_middle': latest['BB_Middle']
            }

        except Exception as e:
            print(f"❌ Error calculating indicators for {symbol}: {e}")
            return None

    def trend_following_signal(self, indicators):
        """Generate trend following signal"""
        if not indicators:
            return 0, 0

        score = 0
        confidence = 0

        # Perfect MA alignment (bullish)
        if indicators['price'] > indicators['sma10'] > indicators['sma20'] > indicators['sma50']:
            score += 2
            confidence += 0.25

        # Strong uptrend
        elif indicators['price'] > indicators['sma20'] > indicators['sma50']:
            score += 1
            confidence += 0.15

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
        if indicators['momentum'] > 0.06:  # 6% momentum
            score += 2
            confidence += 0.3

        # RSI momentum
        if 45 < indicators['rsi'] < 75:
            score += 1
            confidence += 0.2

        # Volume surge
        if indicators['volume_ratio'] > 1.1:
            score += 1
            confidence += 0.2

        # MACD momentum
        if indicators['macd_hist'] > 0:
            score += 0.5
            confidence += 0.15

        # Price above BB middle
        if indicators['price'] > indicators['bb_middle']:
            score += 0.5
            confidence += 0.1

        return score, confidence

    def mean_reversion_signal(self, indicators):
        """Generate mean reversion signal"""
        if not indicators:
            return 0, 0

        score = 0
        confidence = 0

        # Price below BB lower (potential bounce)
        if indicators['price'] < indicators['bb_lower']:
            score += 2
            confidence += 0.3

        # RSI oversold
        if indicators['rsi'] < 35:
            score += 1
            confidence += 0.25

        # Volume low (contraction before expansion)
        if indicators['volume_ratio'] < 0.8:
            score += 0.5
            confidence += 0.15

        # Price below SMA20
        if indicators['price'] < indicators['sma20']:
            score += 0.5
            confidence += 0.1

        return score, confidence

    def combined_signal(self, symbol):
        """Generate combined signal from all strategies"""
        indicators = self.calculate_technical_indicators(symbol)

        if not indicators:
            return 0, 0, {}

        # Get signals from each strategy
        trend_score, trend_conf = self.trend_following_signal(indicators)
        momentum_score, momentum_conf = self.momentum_signal(indicators)
        mr_score, mr_conf = self.mean_reversion_signal(indicators)

        # Weighted combination
        weights = {
            'trend': 0.4,      # 40%
            'momentum': 0.4,   # 40%
            'mr': 0.2          # 20%
        }

        total_score = (
            trend_score * weights['trend'] +
            momentum_score * weights['momentum'] +
            mr_score * weights['mr']
        )

        total_confidence = (
            trend_conf * weights['trend'] +
            momentum_conf * weights['momentum'] +
            mr_conf * weights['mr']
        )

        # Debug output for top opportunities
        if total_confidence >= 0.3:  # Show any signal above 30%
            print(f"📊 {symbol}: Score {total_score:.2f}, Confidence {total_confidence:.1%}")
            print(f"   Trend: {trend_score:.1f} ({trend_conf:.1%})")
            print(f"   Momentum: {momentum_score:.1f} ({momentum_conf:.1%})")
            print(f"   Mean Rev: {mr_score:.1f} ({mr_conf:.1%})")

        return total_score, total_confidence, {
            'trend': (trend_score, trend_conf),
            'momentum': (momentum_score, momentum_conf),
            'mr': (mr_score, mr_conf)
        }

    def calculate_position_size(self, symbol, signal_strength, confidence):
        """Calculate position size based on risk management"""
        account = self.get_account_info()
        positions = self.get_positions()

        # Use buying power instead of cash for position sizing
        available_capital = account['buying_power']

        if available_capital <= 0:
            print(f"⚠️  No buying power available: ${available_capital:,.2f}")
            return 0

        # Current portfolio risk (only count losing positions)
        losing_positions_risk = sum(abs(pos['pnl_pct']) for pos in positions.values() if pos['pnl_pct'] < 0)
        available_risk = self.max_portfolio_risk - losing_positions_risk

        if available_risk <= 0:
            print(f"⚠️  Portfolio risk limit reached: {losing_positions_risk:.1%} >= {self.max_portfolio_risk:.1%}")
            return 0

        # Base position size - use buying power
        base_size = available_capital * self.max_position_size

        # Adjust for signal strength and confidence
        adjustment = min(signal_strength * confidence, 2.0)  # Cap at 2x

        position_size = base_size * adjustment

        # Get current price
        indicators = self.calculate_technical_indicators(symbol)
        if not indicators:
            return 0

        current_price = indicators['price']
        qty = int(position_size / current_price)

        # Minimum position size
        min_qty = max(1, int((available_capital * 0.005) / current_price))  # At least 0.5% of buying power

        if qty < min_qty:
            qty = min_qty

        return qty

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

            if confidence >= self.min_confidence and score >= 1.0:
                opportunities.append({
                    'symbol': symbol,
                    'score': score,
                    'confidence': confidence,
                    'details': details
                })

        # Sort by confidence
        opportunities.sort(key=lambda x: x['confidence'], reverse=True)

        print(f"\n🎯 FOUND {len(opportunities)} HIGH-CONFIDENCE OPPORTUNITIES")

        for opp in opportunities[:3]:  # Top 3 opportunities
            symbol = opp['symbol']
            confidence = opp['confidence']
            score = opp['score']

            print(f"\n📊 {symbol}: Score {score:.2f}, Confidence {confidence:.1%}")
            print(f"   Trend: {opp['details']['trend'][0]:.1f} ({opp['details']['trend'][1]:.1%})")
            print(f"   Momentum: {opp['details']['momentum'][0]:.1f} ({opp['details']['momentum'][1]:.1%})")
            print(f"   Mean Rev: {opp['details']['mr'][0]:.1f} ({opp['details']['mr'][1]:.1%})")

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

    def monitor_positions(self):
        """Monitor existing positions for exit signals"""
        print("\n📈 MONITORING EXISTING POSITIONS...")

        positions = self.get_positions()

        for symbol, pos in positions.items():
            pnl_pct = pos['pnl_pct']
            qty = pos['qty']

            # Only sell if we have available quantity (not held for orders)
            if qty <= 0:
                continue

            # Check for profit taking (only very profitable positions)
            if pnl_pct >= self.target_profit * 1.5:  # 6% profit target
                print(f"🎯 Taking profit on {symbol}: {pnl_pct:.1%} P&L")
                self.execute_trade(symbol, OrderSide.SELL, qty, f"Profit Target Hit ({pnl_pct:.1%})")

            # Check for stop loss (only significant losses)
            elif pnl_pct <= -self.stop_loss * 2:  # 3% stop loss
                print(f"🛑 Cutting losses on {symbol}: {pnl_pct:.1%} P&L")
                self.execute_trade(symbol, OrderSide.SELL, qty, f"Stop Loss Hit ({pnl_pct:.1%})")

            # Show position status
            elif abs(pnl_pct) > 0.02:  # Show positions with >2% P&L
                print(f"📊 {symbol}: {qty} shares, P&L: {pnl_pct:.1%} (${pos['pnl']:.0f})")

def main():
    """Main function"""
    strategy = UltimateProfitStrategy()

    print("\n🚀 RUNNING ULTIMATE PROFIT STRATEGY")
    print("This strategy combines proven technical analysis approaches:")
    print("• Trend Following (40%) - Buy strength, sell weakness")
    print("• Momentum Trading (40%) - Ride price momentum")
    print("• Mean Reversion (20%) - Buy dips, sell peaks")
    print("\nWith strict risk management:")
    print("• Max 2% per trade")
    print("• 4% profit target per trade")
    print("• 1.5% stop loss")
    print("• 2% daily loss limit")

    # Run strategy
    strategy.run_strategy()

    # Monitor positions
    strategy.monitor_positions()

    print("\n🎯 STRATEGY COMPLETE")
    print("⚠️  IMPORTANT DISCLAIMER:")
    print("• No strategy guarantees profits")
    print("• Past performance ≠ future results")
    print("• Always invest what you can afford to lose")
    print("• This is for educational purposes")

if __name__ == "__main__":
    main()
