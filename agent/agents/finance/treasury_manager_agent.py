"""Treasury Manager Agent — Michael Treasury."""

import sys
import os
from typing import Dict, Any, Optional

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'core'))
from base_agent import BaseAgent


class TreasuryManagerAgent(BaseAgent):
    """Treasury manager: cash position, forex exposure, investments.

    Extends BaseAgent with treasury-specific capabilities including
    cash flow tracking, forex risk management, investment oversight,
    and full treasury status reporting.
    """

    def __init__(self, ai_provider: Optional[str] = None,
                 config: Optional[Dict[str, Any]] = None):
        super().__init__(
            name="Michael Treasury",
            role="Treasury Manager",
            agent_id="treasury_001",
            ai_provider=ai_provider,
            config=config,
        )
        # Internal treasury state
        self._cash_balance: float = 0.0
        self._forex_positions: Dict[str, Dict[str, Any]] = {}
        self._investments: list = []
        self._cash_flow_log: list = []

    def manage_treasury(self) -> Dict[str, Any]:
        """Manage overall treasury: cash position, forex, investments.

        Returns a current snapshot of the treasury position with AI
        recommendations for optimisation (liquidity, hedging, etc.).
        """
        total_investments = sum(
            inv.get("value", 0) for inv in self._investments
        )
        forex_summary = {
            pair: {
                "exposure": pos.get("exposure", 0),
                "hedged": pos.get("hedged", False),
            }
            for pair, pos in self._forex_positions.items()
        }

        position = {
            "cash_balance": round(self._cash_balance, 2),
            "total_investments": round(total_investments, 2),
            "net_liquidity": round(self._cash_balance + total_investments, 2),
            "forex_positions": forex_summary,
            "investment_count": len(self._investments),
        }

        # AI treasury advisory
        try:
            advisory_prompt = (
                f"Current treasury position: cash £{self._cash_balance:.2f}, "
                f"investments £{total_investments:.2f}, "
                f"forex pairs {len(self._forex_positions)}. "
                f"Recommend liquidity adjustments or hedging actions."
            )
            position["ai_recommendation"] = self.decide(
                advisory_prompt,
                "You are a seasoned treasury manager."
            )
        except Exception:
            position["ai_recommendation"] = (
                "Maintain current cash buffer; review forex exposures weekly."
            )

        self.log_metric("treasury_cash", self._cash_balance)
        self.log_metric("treasury_investments", total_investments)
        return position

    def track_cash_flow(self) -> Dict[str, Any]:
        """Track operating, investing, and financing cash flows.

        Aggregates internal cash flow log into three standard categories
        and provides an AI commentary on cash health.
        """
        operating = sum(
            cf["amount"] for cf in self._cash_flow_log
            if cf.get("type") == "operating"
        )
        investing = sum(
            cf["amount"] for cf in self._cash_flow_log
            if cf.get("type") == "investing"
        )
        financing = sum(
            cf["amount"] for cf in self._cash_flow_log
            if cf.get("type") == "financing"
        )
        net_flow = operating + investing + financing

        result = {
            "operating_cash_flow": round(operating, 2),
            "investing_cash_flow": round(investing, 2),
            "financing_cash_flow": round(financing, 2),
            "net_cash_flow": round(net_flow, 2),
            "transaction_count": len(self._cash_flow_log),
        }

        # AI commentary
        try:
            flow_prompt = (
                f"Cash flows: operating £{operating:.2f}, investing £{investing:.2f}, "
                f"financing £{financing:.2f}, net £{net_flow:.2f}. "
                f"Assess cash health and flag any concerns."
            )
            result["ai_commentary"] = self.decide(
                flow_prompt,
                "You are a cash-flow analyst."
            )
        except Exception:
            result["ai_commentary"] = (
                "Net cash flow is stable."
                if net_flow >= 0
                else "Negative net cash flow — review spending."
            )

        self.log_metric("cash_flow_net", net_flow)
        return result

    def manage_forex_exposure(self) -> Dict[str, Any]:
        """Manage foreign exchange risk.

        Reviews all open forex positions, calculates net exposure,
        and provides hedging recommendations via AI.
        """
        if not self._forex_positions:
            return {
                "status": "no_exposure",
                "total_exposure": 0.0,
                "hedged_percentage": 100.0,
                "positions": {},
                "note": "No forex positions currently held.",
            }

        total_exposure = sum(
            pos.get("exposure", 0) for pos in self._forex_positions.values()
        )
        hedged_exposure = sum(
            pos.get("exposure", 0) for pos in self._forex_positions.values()
            if pos.get("hedged")
        )
        hedged_pct = round(
            (hedged_exposure / total_exposure * 100) if total_exposure else 100, 2
        )

        result = {
            "status": "exposure_detected",
            "total_exposure": round(total_exposure, 2),
            "hedged_amount": round(hedged_exposure, 2),
            "hedged_percentage": hedged_pct,
            "positions": {
                pair: {
                    "exposure": round(pos.get("exposure", 0), 2),
                    "hedged": pos.get("hedged", False),
                    "hedge_instrument": pos.get("hedge_instrument", None),
                }
                for pair, pos in self._forex_positions.items()
            },
        }

        # AI hedging recommendation
        try:
            forex_prompt = (
                f"Total forex exposure £{total_exposure:.2f}, "
                f"hedged {hedged_pct}%. Positions: {result['positions']}. "
                f"Recommend hedging adjustments."
            )
            result["ai_hedging_advice"] = self.decide(
                forex_prompt,
                "You are a forex risk manager."
            )
        except Exception:
            result["ai_hedging_advice"] = (
                "Consider forward contracts to cover unhedged positions."
            )

        self.log_metric("forex_exposure", total_exposure)
        self.log_metric("forex_hedged_pct", hedged_pct)
        return result

    def generate_treasury_report(self) -> Dict[str, Any]:
        """Full treasury status report.

        Combines cash position, cash flows, forex exposure, and
        investments into one comprehensive report with an AI-generated
        executive summary.
        """
        treasury = self.manage_treasury()
        cash_flow = self.track_cash_flow()
        forex = self.manage_forex_exposure()

        report = {
            "report_type": "Treasury Status Report",
            "agent": self.name,
            "agent_id": self.agent_id,
            "treasury_position": treasury,
            "cash_flow_analysis": cash_flow,
            "forex_exposure": forex,
            "investments": {
                "count": len(self._investments),
                "total_value": round(
                    sum(inv.get("value", 0) for inv in self._investments), 2
                ),
                "holdings": self._investments,
            },
        }

        # Executive summary from AI
        try:
            summary_prompt = (
                f"Treasury report: {treasury} | "
                f"Cash flow: {cash_flow} | Forex: {forex}. "
                f"Write a concise executive summary for the CFO."
            )
            report["executive_summary"] = self.decide(
                summary_prompt,
                "You are a CFO reviewing treasury operations."
            )
        except Exception:
            report["executive_summary"] = (
                f"Cash £{treasury.get('cash_balance', 0):.2f}, "
                f"net flow £{cash_flow.get('net_cash_flow', 0):.2f}, "
                f"forex exposure £{forex.get('total_exposure', 0):.2f}."
            )

        self.log_metric("treasury_report_generated", 1)
        return report


# ---------------------------------------------------------------------------
# Test / demo
# ---------------------------------------------------------------------------
def test_treasury_manager_agent():
    """Quick sanity test for TreasuryManagerAgent."""
    agent = TreasuryManagerAgent(ai_provider="openai")

    # 1. Seed some forex positions
    agent._forex_positions = {
        "EUR/USD": {"exposure": 500000, "hedged": True, "hedge_instrument": "Forward"},
        "GBP/JPY": {"exposure": 250000, "hedged": False, "hedge_instrument": None},
    }
    agent._investments = [
        {"name": "Gov Bond", "value": 1000000, "type": "fixed_income"},
        {"name": "Corp Bond", "value": 500000, "type": "fixed_income"},
    ]
    agent._cash_flow_log = [
        {"amount": 150000, "type": "operating", "desc": "Sales receipts"},
        {"amount": -50000, "type": "investing", "desc": "Equipment purchase"},
        {"amount": 75000, "type": "financing", "desc": "Bond issuance"},
    ]

    # 2. Manage treasury
    treasury = agent.manage_treasury()
    assert "cash_balance" in treasury
    assert "net_liquidity" in treasury
    assert "ai_recommendation" in treasury
    print("[PASS] manage_treasury")

    # 3. Track cash flow
    cash_flow = agent.track_cash_flow()
    assert cash_flow["operating_cash_flow"] == 150000.0
    assert cash_flow["net_cash_flow"] == 175000.0
    assert "ai_commentary" in cash_flow
    print("[PASS] track_cash_flow")

    # 4. Manage forex exposure
    forex = agent.manage_forex_exposure()
    assert forex["status"] == "exposure_detected"
    assert forex["total_exposure"] == 750000.0
    assert forex["hedged_percentage"] == 66.67  # 500k/750k
    print("[PASS] manage_forex_exposure")

    # 5. Generate treasury report
    report = agent.generate_treasury_report()
    assert report["report_type"] == "Treasury Status Report"
    assert report["agent_id"] == "treasury_001"
    assert "treasury_position" in report
    assert "cash_flow_analysis" in report
    assert "forex_exposure" in report
    assert "investments" in report
    print("[PASS] generate_treasury_report")

    # 6. BaseAgent report
    base_report = agent.report()
    assert base_report["agent_id"] == "treasury_001"
    assert base_report["name"] == "Michael Treasury"
    print("[PASS] base_agent.report()")

    # 7. Empty forex exposure
    agent_empty = TreasuryManagerAgent(ai_provider="openai")
    empty_forex = agent_empty.manage_forex_exposure()
    assert empty_forex["status"] == "no_exposure"
    print("[PASS] manage_forex_exposure (empty)")

    print("\nAll TreasuryManagerAgent tests passed ✓")


if __name__ == "__main__":
    test_treasury_manager_agent()
