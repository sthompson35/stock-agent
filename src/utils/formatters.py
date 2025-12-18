"""
Data formatters and display utilities for the stock agent
"""

from datetime import datetime
from typing import Any, Dict, List, Union

import pandas as pd

from .helpers import format_currency, format_percentage


class DataFormatter:
    """Format data for display and reporting"""

    @staticmethod
    def format_market_data(data: pd.DataFrame) -> pd.DataFrame:
        """Format market data DataFrame for display"""
        if data.empty:
            return data

        formatted = data.copy()

        # Format price columns
        price_columns = ['open', 'high', 'low', 'close']
        for col in price_columns:
            if col in formatted.columns:
                formatted[col] = formatted[col].apply(lambda x: f"{x:.2f}")

        # Format volume
        if 'volume' in formatted.columns:
            formatted['volume'] = formatted['volume'].apply(lambda x: f"{x:,.0f}")

        return formatted

    @staticmethod
    def format_portfolio_summary(portfolio: Dict[str, Any]) -> Dict[str, Any]:
        """Format portfolio summary for display"""
        formatted = portfolio.copy()

        # Format monetary values
        money_fields = ['total_value', 'cash', 'invested', 'daily_pnl', 'total_pnl']
        for field in money_fields:
            if field in formatted:
                formatted[field] = format_currency(formatted[field])

        # Format percentages
        pct_fields = ['daily_return_pct', 'total_return_pct', 'allocation_pct']
        for field in pct_fields:
            if field in formatted:
                formatted[field] = format_percentage(formatted[field])

        # Format positions
        if 'positions' in formatted:
            for position in formatted['positions']:
                if 'value' in position:
                    position['value'] = format_currency(position['value'])
                if 'pnl' in position:
                    position['pnl'] = format_currency(position['pnl'])
                if 'pnl_pct' in position:
                    position['pnl_pct'] = format_percentage(position['pnl_pct'])

        return formatted

    @staticmethod
    def format_backtest_results(results: Dict[str, Any]) -> Dict[str, Any]:
        """Format backtest results for display"""
        formatted = results.copy()

        # Format returns
        return_fields = ['total_return', 'annualized_return', 'benchmark_return', 'alpha']
        for field in return_fields:
            if field in formatted:
                formatted[field] = format_percentage(formatted[field])

        # Format ratios
        ratio_fields = ['sharpe_ratio', 'beta', 'volatility']
        for field in ratio_fields:
            if field in formatted:
                formatted[field] = f"{formatted[field]:.3f}"

        # Format drawdown
        if 'max_drawdown' in formatted:
            formatted['max_drawdown'] = format_percentage(formatted['max_drawdown'])

        # Format win rate
        if 'win_rate' in formatted:
            formatted['win_rate'] = format_percentage(formatted['win_rate'])

        # Format trades
        if 'trades' in formatted:
            for trade in formatted['trades']:
                if 'price' in trade:
                    trade['price'] = f"{trade['price']:.2f}"
                if 'pnl' in trade:
                    trade['pnl'] = format_currency(trade['pnl'])

        return formatted

    @staticmethod
    def format_decision_signal(signal: Dict[str, Any]) -> Dict[str, Any]:
        """Format decision signal for display"""
        formatted = signal.copy()

        # Format confidence
        if 'confidence' in formatted:
            formatted['confidence'] = format_percentage(formatted['confidence'])

        # Format scores
        score_fields = ['technical_score', 'fundamental_score', 'sentiment_score', 'ml_score']
        for field in score_fields:
            if field in formatted:
                formatted[field] = f"{formatted[field]:.3f}"

        # Format risk score
        if 'risk_score' in formatted:
            formatted['risk_score'] = f"{formatted['risk_score']:.3f}"

        return formatted

class ReportGenerator:
    """Generate formatted reports"""

    @staticmethod
    def generate_portfolio_report(portfolio_data: Dict[str, Any]) -> str:
        """Generate portfolio summary report"""
        report = []
        report.append("=" * 50)
        report.append("PORTFOLIO SUMMARY REPORT")
        report.append("=" * 50)

        report.append(f"Report Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")

        # Portfolio overview
        report.append("PORTFOLIO OVERVIEW:")
        report.append("-" * 20)
        report.append(f"Total Value: {portfolio_data.get('total_value', 'N/A')}")
        report.append(f"Cash: {portfolio_data.get('cash', 'N/A')}")
        report.append(f"Invested: {portfolio_data.get('invested', 'N/A')}")
        report.append(f"Daily P&L: {portfolio_data.get('daily_pnl', 'N/A')}")
        report.append(f"Total P&L: {portfolio_data.get('total_pnl', 'N/A')}")
        report.append("")

        # Positions
        positions = portfolio_data.get('positions', [])
        if positions:
            report.append("POSITIONS:")
            report.append("-" * 10)
            report.append("<10")
            report.append("-" * 70)

            for _pos in positions:
                report.append("<10")
        else:
            report.append("No open positions.")

        report.append("")
        report.append("=" * 50)

        return "\n".join(report)

    @staticmethod
    def generate_performance_report(performance_data: Dict[str, Any]) -> str:
        """Generate performance summary report"""
        report = []
        report.append("=" * 50)
        report.append("PERFORMANCE SUMMARY REPORT")
        report.append("=" * 50)

        report.append(f"Report Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")

        # Performance metrics
        report.append("PERFORMANCE METRICS:")
        report.append("-" * 20)
        report.append(f"Total Return: {performance_data.get('total_return', 'N/A')}")
        report.append(f"Annualized Return: {performance_data.get('annualized_return', 'N/A')}")
        report.append(f"Sharpe Ratio: {performance_data.get('sharpe_ratio', 'N/A')}")
        report.append(f"Max Drawdown: {performance_data.get('max_drawdown', 'N/A')}")
        report.append(f"Win Rate: {performance_data.get('win_rate', 'N/A')}")
        report.append(f"Total Trades: {performance_data.get('total_trades', 'N/A')}")
        report.append("")

        # Risk metrics
        report.append("RISK METRICS:")
        report.append("-" * 12)
        report.append(f"Volatility: {performance_data.get('volatility', 'N/A')}")
        report.append(f"Beta: {performance_data.get('beta', 'N/A')}")
        report.append(f"Alpha: {performance_data.get('alpha', 'N/A')}")
        report.append("")

        report.append("=" * 50)

        return "\n".join(report)

    @staticmethod
    def generate_decision_report(decision_data: Dict[str, Any]) -> str:
        """Generate decision analysis report"""
        report = []
        report.append("=" * 50)
        report.append("DECISION ANALYSIS REPORT")
        report.append("=" * 50)

        report.append(f"Symbol: {decision_data.get('symbol', 'N/A')}")
        report.append(f"Decision: {decision_data.get('action', 'N/A')}")
        report.append(f"Confidence: {decision_data.get('confidence', 'N/A')}")
        report.append(f"Timestamp: {decision_data.get('timestamp', datetime.now()).strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("")

        # Analysis breakdown
        report.append("ANALYSIS BREAKDOWN:")
        report.append("-" * 20)
        report.append(f"Technical Score: {decision_data.get('technical_score', 'N/A')}")
        report.append(f"Fundamental Score: {decision_data.get('fundamental_score', 'N/A')}")
        report.append(f"Sentiment Score: {decision_data.get('sentiment_score', 'N/A')}")
        report.append(f"ML Score: {decision_data.get('ml_score', 'N/A')}")
        report.append(f"Risk Score: {decision_data.get('risk_score', 'N/A')}")
        report.append("")

        # Reasons
        reasons = decision_data.get('reasons', [])
        if reasons:
            report.append("DECISION REASONS:")
            report.append("-" * 16)
            for reason in reasons:
                report.append(f"- {reason}")
        else:
            report.append("No specific reasons provided.")

        report.append("")
        report.append("=" * 50)

        return "\n".join(report)

class TableFormatter:
    """Format data as tables"""

    @staticmethod
    def create_table(headers: List[str], rows: List[List[Any]], inline_size: int = 80) -> str:
        """Create formatted table from headers and rows"""
        if not headers or not rows:
            return "No data to display"

        # Convert all data to strings
        str_headers = [str(h) for h in headers]
        str_rows = [[str(cell) for cell in row] for row in rows]

        # Calculate column widths
        col_widths = []
        for i, header in enumerate(str_headers):
            col_data = [header] + [row[i] if i < len(row) else '' for row in str_rows]
            col_widths.append(max(len(cell) for cell in col_data))

        # Ensure total width doesn't exceed inline_size
        total_width = sum(col_widths) + len(col_widths) * 3 + 1
        if total_width > inline_size:
            # Truncate columns proportionally
            scale_factor = inline_size / total_width
            col_widths = [int(w * scale_factor) for w in col_widths]

        # Create table
        table_lines = []

        # Header
        header_line = "┌" + "┬".join("─" * (w + 2) for w in col_widths) + "┐"
        table_lines.append(header_line)

        header_cells = []
        for i, header in enumerate(str_headers):
            cell = f" {header:<{col_widths[i]}} "
            header_cells.append(cell)
        table_lines.append("│" + "│".join(header_cells) + "│")

        # Separator
        sep_line = "├" + "┼".join("─" * (w + 2) for w in col_widths) + "┤"
        table_lines.append(sep_line)

        # Data rows
        for row in str_rows:
            row_cells = []
            for i, cell in enumerate(row):
                if i < len(col_widths):
                    # Truncate if too long
                    cell_str = str(cell)
                    if len(cell_str) > col_widths[i]:
                        cell_str = cell_str[:col_widths[i]-3] + "..."
                    row_cells.append(f" {cell_str:<{col_widths[i]}} ")
                else:
                    row_cells.append(" " * (col_widths[-1] + 2))

            table_lines.append("│" + "│".join(row_cells) + "│")

        # Bottom
        bottom_line = "└" + "┴".join("─" * (w + 2) for w in col_widths) + "┘"
        table_lines.append(bottom_line)

        return "\n".join(table_lines)

    @staticmethod
    def format_dataframe_as_table(df: pd.DataFrame, max_rows: int = 20) -> str:
        """Format pandas DataFrame as table"""
        if df.empty:
            return "DataFrame is empty"

        # Limit rows for display
        display_df = df.head(max_rows)
        if len(df) > max_rows:
            display_df = pd.concat([display_df, pd.DataFrame([['...'] * len(df.columns)], columns=df.columns)])

        headers = list(display_df.columns)
        rows = display_df.values.tolist()

        return TableFormatter.create_table(headers, rows)

class ExportFormatter:
    """Format data for export"""

    @staticmethod
    def to_csv(data: Union[pd.DataFrame, Dict[str, Any], List[Dict[str, Any]]],
               filename: str) -> bool:
        """Export data to CSV file"""
        try:
            if isinstance(data, pd.DataFrame):
                data.to_csv(filename, index=True)
            elif isinstance(data, dict):
                pd.DataFrame([data]).to_csv(filename, index=False)
            elif isinstance(data, list) and data and isinstance(data[0], dict):
                pd.DataFrame(data).to_csv(filename, index=False)
            else:
                return False
            return True
        except Exception:
            return False

    @staticmethod
    def to_json(data: Any, filename: str, indent: int = 2) -> bool:
        """Export data to JSON file"""
        try:
            import json
            with open(filename, 'w') as f:
                json.dump(data, f, indent=indent, default=str)
            return True
        except Exception:
            return False

    @staticmethod
    def to_excel(data: Dict[str, pd.DataFrame], filename: str) -> bool:
        """Export multiple DataFrames to Excel file"""
        try:
            with pd.ExcelWriter(filename, engine='openpyxl') as writer:
                for sheet_name, df in data.items():
                    df.to_excel(writer, sheet_name=sheet_name, index=True)
            return True
        except Exception:
            return False
