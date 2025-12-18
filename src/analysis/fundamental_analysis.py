from typing import Any, Dict, List

import numpy as np
import pandas as pd

from config.logging_config import get_logger

logger = get_logger(__name__)


class FundamentalAnalysis:
    """Fundamental analysis tools and metrics"""

    def __init__(self):
        self.financial_ratios = {}

    def calculate_valuation_ratios(
        self, fundamentals: Dict[str, Any]
    ) -> Dict[str, float]:
        """Calculate valuation ratios"""
        ratios = {}

        market_cap = fundamentals.get("market_cap")
        revenue = fundamentals.get("revenue")
        net_income = fundamentals.get("net_income")
        eps = fundamentals.get("eps")

        if market_cap and eps and eps > 0:
            ratios["pe_ratio"] = market_cap / (
                eps * fundamentals.get("shares_outstanding", 1)
            )

        if market_cap and revenue and revenue > 0:
            ratios["price_to_sales"] = market_cap / revenue

        if market_cap and net_income and net_income > 0:
            ratios["price_to_earnings"] = market_cap / net_income

        return ratios

    def calculate_profitability_ratios(
        self, fundamentals: Dict[str, Any]
    ) -> Dict[str, float]:
        """Calculate profitability ratios"""
        ratios = {}

        revenue = fundamentals.get("revenue", 0)
        net_income = fundamentals.get("net_income", 0)
        total_assets = fundamentals.get("total_assets", 0)
        total_equity = fundamentals.get("total_equity", 0)

        if revenue > 0:
            ratios["net_profit_margin"] = net_income / revenue
            ratios["gross_profit_margin"] = (
                fundamentals.get("gross_profit", 0) / revenue
            )

        if total_assets > 0:
            ratios["return_on_assets"] = net_income / total_assets

        if total_equity > 0:
            ratios["return_on_equity"] = net_income / total_equity

        return ratios

    def calculate_liquidity_ratios(
        self, fundamentals: Dict[str, Any]
    ) -> Dict[str, float]:
        """Calculate liquidity ratios"""
        ratios = {}

        current_assets = fundamentals.get("current_assets", 0)
        current_liabilities = fundamentals.get("current_liabilities", 0)
        cash = fundamentals.get("cash", 0)

        if current_liabilities > 0:
            ratios["current_ratio"] = current_assets / current_liabilities
            ratios["quick_ratio"] = (
                current_assets - fundamentals.get("inventory", 0)
            ) / current_liabilities
            ratios["cash_ratio"] = cash / current_liabilities

        return ratios

    def calculate_leverage_ratios(
        self, fundamentals: Dict[str, Any]
    ) -> Dict[str, float]:
        """Calculate leverage ratios"""
        ratios = {}

        total_assets = fundamentals.get("total_assets", 0)
        total_liabilities = fundamentals.get("total_liabilities", 0)
        total_equity = fundamentals.get("total_equity", 0)

        if total_assets > 0:
            ratios["debt_to_assets"] = total_liabilities / total_assets

        if total_equity > 0:
            ratios["debt_to_equity"] = total_liabilities / total_equity

        return ratios

    def calculate_growth_rates(
        self, historical_data: List[Dict[str, Any]]
    ) -> Dict[str, float]:
        """Calculate growth rates from historical data"""
        if len(historical_data) < 2:
            return {}

        growth_rates = {}
        sorted_data = sorted(
            historical_data, key=lambda x: x.get("date", pd.Timestamp.min)
        )

        # Revenue growth
        revenues = [d.get("revenue", 0) for d in sorted_data if d.get("revenue", 0) > 0]
        if len(revenues) >= 2:
            growth_rates["revenue_growth"] = (revenues[-1] - revenues[0]) / revenues[0]

        # Net income growth
        net_incomes = [
            d.get("net_income", 0) for d in sorted_data if d.get("net_income", 0) != 0
        ]
        if len(net_incomes) >= 2:
            growth_rates["net_income_growth"] = (
                net_incomes[-1] - net_incomes[0]
            ) / abs(net_incomes[0])

        # EPS growth
        eps_values = [d.get("eps", 0) for d in sorted_data if d.get("eps", 0) != 0]
        if len(eps_values) >= 2:
            growth_rates["eps_growth"] = (eps_values[-1] - eps_values[0]) / abs(
                eps_values[0]
            )

        return growth_rates

    def calculate_intrinsic_value(
        self,
        fundamentals: Dict[str, Any],
        growth_rate: float = 0.03,
        discount_rate: float = 0.1,
    ) -> float:
        """Calculate intrinsic value using DCF model"""
        eps = fundamentals.get("eps", 0)
        if eps <= 0:
            return 0.0

        # Simplified DCF: Gordon Growth Model
        # Value = EPS * (1-g) / (r - g)
        # where g is growth rate, r is discount rate

        if discount_rate <= growth_rate:
            return eps * 20  # Fallback P/E ratio

        intrinsic_value = eps * (1 - growth_rate) / (discount_rate - growth_rate)
        return max(intrinsic_value, 0)

    def get_fair_value_assessment(
        self, current_price: float, intrinsic_value: float
    ) -> Dict[str, Any]:
        """Assess if stock is fairly valued"""
        if intrinsic_value <= 0:
            return {"assessment": "unknown", "margin_of_safety": 0}

        ratio = current_price / intrinsic_value

        if ratio < 0.8:
            assessment = "undervalued"
            margin_of_safety = (1 - ratio) * 100
        elif ratio > 1.2:
            assessment = "overvalued"
            margin_of_safety = (ratio - 1) * 100
        else:
            assessment = "fairly_valued"
            margin_of_safety = abs(1 - ratio) * 100

        return {
            "assessment": assessment,
            "margin_of_safety": margin_of_safety,
            "intrinsic_value": intrinsic_value,
            "current_price": current_price,
            "ratio": ratio,
        }

    def calculate_pe_ratio(self, price: float, eps: float) -> float:
        """Calculate Price-to-Earnings ratio"""
        if eps <= 0:
            return 0.0
        return price / eps

    def calculate_pb_ratio(self, price: float, book_value_per_share: float) -> float:
        """Calculate Price-to-Book ratio"""
        if book_value_per_share <= 0:
            return 0.0
        return price / book_value_per_share

    def calculate_debt_to_equity(
        self, total_liabilities: float, total_equity: float
    ) -> float:
        """Calculate Debt-to-Equity ratio"""
        if total_equity <= 0:
            return 0.0
        return total_liabilities / total_equity

    def calculate_roe(self, net_income: float, total_equity: float) -> float:
        """Calculate Return on Equity"""
        if total_equity <= 0:
            return 0.0
        return net_income / total_equity

    def calculate_intrinsic_value_dcf(
        self,
        free_cash_flow: float,
        growth_rate: float = 0.03,
        discount_rate: float = 0.10,
        num_years: int = 5,
        shares_outstanding: float = 1.0,
    ) -> float:
        """Calculate intrinsic value using Discounted Cash Flow model"""
        if free_cash_flow <= 0:
            return 0.0

        intrinsic_value = 0.0

        # Generate future cash flows with growth
        current_fcf = free_cash_flow
        for year in range(1, num_years + 1):
            current_fcf *= 1 + growth_rate
            intrinsic_value += current_fcf / (1 + discount_rate) ** year

        # Add terminal value
        terminal_value = current_fcf * (1 + growth_rate) / (discount_rate - growth_rate)
        intrinsic_value += terminal_value / (1 + discount_rate) ** num_years

        return intrinsic_value / shares_outstanding

    def get_quality_score(self, fundamentals: Dict[str, Any]) -> Dict[str, Any]:
        """Get overall quality score based on multiple factors"""
        score = 0.0
        max_score = 0.0

        # ROE score (0-1)
        roe = fundamentals.get("return_on_equity", 0)
        if roe > 0.15:  # 15% ROE is excellent
            score += 1.0
        elif roe > 0.10:  # 10% ROE is good
            score += 0.7
        elif roe > 0.05:  # 5% ROE is acceptable
            score += 0.4
        max_score += 1.0

        # Debt-to-Equity score (0-1, lower is better)
        dte = fundamentals.get("debt_to_equity", 0)
        if dte < 0.5:  # Less than 0.5 is excellent
            score += 1.0
        elif dte < 1.0:  # Less than 1.0 is good
            score += 0.7
        elif dte < 2.0:  # Less than 2.0 is acceptable
            score += 0.4
        max_score += 1.0

        # Current ratio score (0-1, higher is better)
        current_ratio = fundamentals.get("current_ratio", 0)
        if current_ratio > 2.0:  # Greater than 2.0 is excellent
            score += 1.0
        elif current_ratio > 1.5:  # Greater than 1.5 is good
            score += 0.7
        elif current_ratio > 1.0:  # Greater than 1.0 is acceptable
            score += 0.4
        max_score += 1.0

        overall_score = score / max_score if max_score > 0 else 0.0

        # Generate recommendation
        if overall_score >= 0.8:
            recommendation = "excellent"
        elif overall_score >= 0.6:
            recommendation = "good"
        elif overall_score >= 0.4:
            recommendation = "fair"
        else:
            recommendation = "poor"

        return {"overall_score": overall_score, "recommendation": recommendation}

    def get_valuation_score(self, fundamentals: Dict[str, Any]) -> Dict[str, Any]:
        """Get valuation score based on price ratios"""
        score = 0.0
        max_score = 0.0

        # P/E ratio score (0-1, lower is better for value investing)
        pe_ratio = fundamentals.get("pe_ratio", 0)
        if pe_ratio > 0:
            if pe_ratio < 15:  # Less than 15 is excellent value
                score += 1.0
            elif pe_ratio < 20:  # Less than 20 is good value
                score += 0.7
            elif pe_ratio < 25:  # Less than 25 is acceptable
                score += 0.4
            max_score += 1.0

        # P/B ratio score (0-1, lower is better for value investing)
        pb_ratio = fundamentals.get("pb_ratio", 0)
        if pb_ratio > 0:
            if pb_ratio < 1.5:  # Less than 1.5 is excellent value
                score += 1.0
            elif pb_ratio < 2.5:  # Less than 2.5 is good value
                score += 0.7
            elif pb_ratio < 3.5:  # Less than 3.5 is acceptable
                score += 0.4
            max_score += 1.0

        overall_score = score / max_score if max_score > 0 else 0.0

        # Generate recommendation
        if overall_score >= 0.8:
            recommendation = "undervalued"
        elif overall_score >= 0.6:
            recommendation = "fairly_valued"
        elif overall_score >= 0.4:
            recommendation = "overvalued"
        else:
            recommendation = "highly_overvalued"

        return {"overall_score": overall_score, "recommendation": recommendation}

    def calculate_Altman_Z_Score(self, fundamentals: Dict[str, Any]) -> float:
        """Calculate Altman Z-Score for bankruptcy prediction"""
        # Altman Z-Score = 1.2A + 1.4B + 3.3C + 0.6D + 1.0E
        # A = Working Capital / Total Assets
        # B = Retained Earnings / Total Assets
        # C = EBIT / Total Assets
        # D = Market Value of Equity / Total Liabilities
        # E = Sales / Total Assets

        total_assets = fundamentals.get("total_assets", 0)
        if total_assets <= 0:
            return 0.0

        working_capital = fundamentals.get("current_assets", 0) - fundamentals.get(
            "current_liabilities", 0
        )
        retained_earnings = fundamentals.get("retained_earnings", 0)
        ebit = fundamentals.get("ebit", 0)
        market_cap = fundamentals.get("market_cap", 0)
        total_liabilities = fundamentals.get("total_liabilities", 0)
        revenue = fundamentals.get("revenue", 0)

        a = working_capital / total_assets
        b = retained_earnings / total_assets
        c = ebit / total_assets
        d = market_cap / total_liabilities if total_liabilities > 0 else 0
        e = revenue / total_assets

        z_score = 1.2 * a + 1.4 * b + 3.3 * c + 0.6 * d + 1.0 * e

        return z_score

    def interpret_altman_z_score(self, z_score: float) -> str:
        """Interpret Altman Z-Score"""
        if z_score > 3.0:
            return "Safe Zone (Low bankruptcy risk)"
        elif z_score > 1.8:
            return "Grey Zone (Moderate bankruptcy risk)"
        else:
            return "Distress Zone (High bankruptcy risk)"

    def calculate_piotroski_score(
        self, fundamentals: Dict[str, Any], previous_fundamentals: Dict[str, Any]
    ) -> int:
        """Calculate Piotroski F-Score for financial strength"""
        score = 0

        # Profitability
        current_roa = fundamentals.get("return_on_assets", 0)
        if current_roa > 0:
            score += 1

        prev_roa = previous_fundamentals.get("return_on_assets", 0)
        if current_roa > prev_roa:
            score += 1

        current_cfo = fundamentals.get("operating_cash_flow", 0)
        if current_cfo > 0:
            score += 1

        # Leverage, Liquidity and Source of Funds
        current_leverage = fundamentals.get("total_liabilities", 0) / fundamentals.get(
            "total_assets", 0
        )
        prev_leverage = previous_fundamentals.get(
            "total_liabilities", 0
        ) / previous_fundamentals.get("total_assets", 0)
        if current_leverage < prev_leverage:
            score += 1

        current_liquidity = fundamentals.get("current_assets", 0) / fundamentals.get(
            "current_liabilities", 0
        )
        prev_liquidity = previous_fundamentals.get(
            "current_assets", 0
        ) / previous_fundamentals.get("current_liabilities", 0)
        if current_liquidity > prev_liquidity:
            score += 1

        # Operating Efficiency
        current_gross_margin = fundamentals.get("gross_profit", 0) / fundamentals.get(
            "revenue", 0
        )
        prev_gross_margin = previous_fundamentals.get(
            "gross_profit", 0
        ) / previous_fundamentals.get("revenue", 0)
        if current_gross_margin > prev_gross_margin:
            score += 1

        current_asset_turnover = fundamentals.get("revenue", 0) / fundamentals.get(
            "total_assets", 0
        )
        prev_asset_turnover = previous_fundamentals.get(
            "revenue", 0
        ) / previous_fundamentals.get("total_assets", 0)
        if current_asset_turnover > prev_asset_turnover:
            score += 1

        return score

    def analyze_dividend_policy(self, fundamentals: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze dividend policy"""
        dividend_yield = fundamentals.get("dividend_yield", 0)
        payout_ratio = fundamentals.get("dividend_payout_ratio", 0)
        eps = fundamentals.get("eps", 0)

        analysis = {
            "dividend_yield": dividend_yield,
            "payout_ratio": payout_ratio,
            "dividend_coverage": eps / (eps * payout_ratio) if payout_ratio > 0 else 0,
        }

        # Dividend sustainability assessment
        if payout_ratio > 1:
            analysis["sustainability"] = "Unsustainable (paying out more than earnings)"
        elif payout_ratio > 0.75:
            analysis["sustainability"] = "Aggressive"
        elif payout_ratio > 0.5:
            analysis["sustainability"] = "Moderate"
        elif payout_ratio > 0:
            analysis["sustainability"] = "Conservative"
        else:
            analysis["sustainability"] = "No dividends"

        return analysis

    def calculate_comprehensive_score(
        self, fundamentals: Dict[str, Any], historical_data: List[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """Calculate comprehensive fundamental score"""
        scores = {}

        # Valuation score (lower P/E is better)
        pe_ratio = fundamentals.get("pe_ratio")
        if pe_ratio:
            if pe_ratio < 15:
                scores["valuation"] = 1.0
            elif pe_ratio < 25:
                scores["valuation"] = 0.5
            else:
                scores["valuation"] = 0.0

        # Profitability score
        roe = fundamentals.get("roe", 0)
        roa = fundamentals.get("roa", 0)
        profit_margin = fundamentals.get("net_profit_margin", 0)

        profitability_score = (roe + roa + profit_margin) / 3
        scores["profitability"] = min(max(profitability_score, 0), 1)

        # Growth score
        if historical_data:
            growth_rates = self.calculate_growth_rates(historical_data)
            revenue_growth = growth_rates.get("revenue_growth", 0)
            eps_growth = growth_rates.get("eps_growth", 0)
            growth_score = (revenue_growth + eps_growth) / 2
            scores["growth"] = min(max(growth_score, 0), 1)

        # Financial health score
        current_ratio = fundamentals.get("current_ratio", 0)
        debt_to_equity = fundamentals.get("debt_to_equity", 0)

        health_score = 0
        if current_ratio > 1.5:
            health_score += 0.5
        if debt_to_equity < 1:
            health_score += 0.5

        scores["financial_health"] = health_score

        # Overall score
        valid_scores = [s for s in scores.values() if s is not None]
        overall_score = np.mean(valid_scores) if valid_scores else 0.5

        return {
            "overall_score": overall_score,
            "component_scores": scores,
            "recommendation": (
                "BUY"
                if overall_score > 0.7
                else "HOLD" if overall_score > 0.4 else "SELL"
            ),
        }
