#!/usr/bin/env python3
"""
Crypto Trading Bot - 24/7 Operation
Specialized bot for cryptocurrency trading with continuous operation
"""

import os
from datetime import datetime

import yfinance as yf
from alpaca.trading.client import TradingClient
from alpaca.trading.enums import AssetClass
from alpaca.trading.requests import GetAssetsRequest
from dotenv import load_dotenv

load_dotenv()


class CryptoBot:
    """24/7 Cryptocurrency trading bot"""

    def __init__(self, client: TradingClient):
        self.client = client
        self.name = "CryptoBot 24/7"

        # Crypto pairs to monitor
        self.crypto_pairs = [
            'BTC/USD',   # Bitcoin
            'ETH/USD',   # Ethereum
            'LTC/USD',   # Litecoin
            'BCH/USD',   # Bitcoin Cash
            'DOGE/USD',  # Dogecoin
        ]

        # Trading parameters
        self.rsi_oversold = 30
        self.rsi_overbought = 70
        self.min_trade_size = 10  # Minimum $10 per trade

    def is_tradeable(self) -> bool:
        """Crypto is always tradeable (24/7)"""
        return True

    def get_available_cryptos(self):
        """Get available crypto assets from Alpaca"""
        try:
            assets = self.client.get_all_assets(
                GetAssetsRequest(asset_class=AssetClass.CRYPTO, status='active')
            )
            return [asset.symbol for asset in assets if asset.tradable]
        except Exception as e:
            print(f"  ⚠ Error fetching crypto assets: {e}")
            return self.crypto_pairs  # Fallback to default list

    def calculate_rsi(self, data, period=14):
        """Calculate RSI indicator"""
        if len(data) < period + 1:
            return 50  # Neutral if not enough data

        delta = data['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()

        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))

        return rsi.iloc[-1] if not rsi.empty else 50

    def analyze_crypto(self, symbol, capital_per_crypto):
        """Analyze a cryptocurrency for trading signals"""
        try:
            # Get crypto data (24h history)
            ticker = yf.Ticker(symbol.replace('/', '-'))
            data = ticker.history(period='7d', interval='1h')

            if data.empty or len(data) < 20:
                return None

            current_price = data['Close'].iloc[-1]

            # Calculate indicators
            rsi = self.calculate_rsi(data)

            # Simple momentum
            price_change_24h = ((current_price - data['Close'].iloc[-24]) /
                               data['Close'].iloc[-24]) if len(data) >= 24 else 0

            # Volume analysis
            avg_volume = data['Volume'].mean()
            current_volume = data['Volume'].iloc[-1]
            volume_ratio = current_volume / avg_volume if avg_volume > 0 else 0

            # Generate signal
            signal = None
            reason = ""

            # Oversold + volume spike = BUY
            if rsi < self.rsi_oversold and volume_ratio > 1.2:
                signal = 'BUY'
                reason = f"Oversold (RSI: {rsi:.1f}) + Volume Spike"

            # Overbought = potential reversal, wait
            elif rsi > self.rsi_overbought:
                reason = f"Overbought (RSI: {rsi:.1f}), waiting"

            # Strong downtrend + oversold = opportunity
            elif price_change_24h < -0.05 and rsi < 35:
                signal = 'BUY'
                reason = f"Strong dip ({price_change_24h*100:.1f}%) + Low RSI"

            if signal == 'BUY':
                # Calculate quantity
                notional = min(capital_per_crypto, capital_per_crypto * 0.5)  # Max 50% of allocation
                if notional >= self.min_trade_size:
                    return {
                        'symbol': symbol,
                        'action': 'BUY',
                        'notional': notional,  # Crypto uses notional (dollar amount)
                        'current_price': current_price,
                        'rsi': rsi,
                        'volume_ratio': volume_ratio,
                        'price_change_24h': price_change_24h,
                        'reason': reason,
                        'timestamp': datetime.now()
                    }

            return None

        except Exception as e:
            print(f"  ⚠ Error analyzing {symbol}: {e}")
            return None

    def scan(self, available_capital):
        """Scan crypto markets for opportunities (works 24/7)"""
        print(f"\n{'='*70}")
        print(f"🪙 {self.name} - 24/7 CRYPTO SCAN")
        print(f"{'='*70}")
        print(f"Available Capital: ${available_capital:,.2f}")
        print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} (24/7 Operation)")
        print(f"{'='*70}")

        signals = []

        if available_capital < self.min_trade_size:
            print(f"⚠ Insufficient capital (min ${self.min_trade_size})")
            return signals

        # Get available cryptos
        available = self.get_available_cryptos()
        cryptos_to_scan = [c for c in self.crypto_pairs if c in available][:5]  # Top 5

        if not cryptos_to_scan:
            print("⚠ No tradeable crypto pairs found")
            return signals

        capital_per_crypto = available_capital / len(cryptos_to_scan)

        print(f"\n🔍 Scanning {len(cryptos_to_scan)} crypto pairs...")
        print(f"Capital per crypto: ${capital_per_crypto:,.2f}\n")

        for symbol in cryptos_to_scan:
            signal = self.analyze_crypto(symbol, capital_per_crypto)
            if signal:
                signals.append(signal)
                print(f"✅ {symbol}")
                print(f"   Action: {signal['action']}")
                print(f"   Amount: ${signal['notional']:.2f}")
                print(f"   Price: ${signal['current_price']:.4f}")
                print(f"   RSI: {signal['rsi']:.1f}")
                print(f"   Reason: {signal['reason']}")

        print(f"\n{'='*70}")
        print(f"📊 CRYPTO SCAN COMPLETE: {len(signals)} signals generated")
        print(f"{'='*70}\n")

        return signals

    def get_stats(self):
        """Get bot statistics"""
        return {
            'name': self.name,
            'type': 'Crypto 24/7',
            'asset_class': 'Cryptocurrency',
            'trading_hours': '24/7/365',
            'pairs_monitored': len(self.crypto_pairs),
            'min_trade': f"${self.min_trade_size}",
            'strategy': 'RSI Momentum + Volume'
        }


if __name__ == "__main__":
    # Test the crypto bot
    print("Testing Crypto Bot (24/7 Operation)...")

    client = TradingClient(
        os.getenv('ALPACA_PAPER_API_KEY'),
        os.getenv('ALPACA_PAPER_API_SECRET'),
        paper=True
    )

    bot = CryptoBot(client)

    # Test scan
    signals = bot.scan(1000)

    print("\nBot Stats:")
    stats = bot.get_stats()
    for key, value in stats.items():
        print(f"  {key}: {value}")

    print(f"\n✅ Crypto bot is {'ALWAYS' if bot.is_tradeable() else 'NOT'} tradeable")
    print(f"   Current day: {datetime.now().strftime('%A, %B %d, %Y')}")
    print(f"   Current time: {datetime.now().strftime('%H:%M:%S')}")
