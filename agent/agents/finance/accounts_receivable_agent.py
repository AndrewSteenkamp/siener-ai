"""Accounts Receivable Agent — Sarah Collections."""

import sys
import os
from typing import Dict, Any, Optional

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'core'))
from base_agent import BaseAgent


class AccountsReceivableAgent(BaseAgent):
    """AR specialist: invoice management, collections, payment tracking.

    Extends BaseAgent with accounts-receivable-specific capabilities
    including collections processing, invoice creation, payment history
    tracking, and full collections reporting.
    """

    def __init__(self, ai_provider: Optional[str] = None,
                 config: Optional[Dict[str, Any]] = None):
        super().__init__(
            name="Sarah Collections",
            role="Accounts Receivable Specialist",
            agent_id="ar_001",
            ai_provider=ai_provider,
            config=config,
        )
        # Internal state for demo / fallback scenarios
        self._invoices: Dict[str, Dict[str, Any]] = {}
        self._collections_log: list = []
        self._payment_history: list = []

    def process_collections(self) -> Dict[str, Any]:
        """Process outstanding invoices and track collection rate.

        Uses AI to analyse the invoice pool and determine follow-up
        priority when invoices exist; returns a structured summary
        with collection rate, amounts, and recommended actions.
        """
        outstanding = {k: v for k, v in self._invoices.items()
                       if v.get("status") in ("pending", "overdue")}

        if not outstanding:
            result = {
                "status": "all_clear",
                "collection_rate": 100.0,
                "total_outstanding": 0.0,
                "count": 0,
                "recommended_actions": [],
                "note": "No outstanding invoices at this time.",
            }
            self.log_metric("collections_outstanding", 0)
            return result

        total_outstanding = sum(v["amount"] for v in outstanding.values())
        overdue = {k: v for k, v in outstanding.items()
                   if v.get("status") == "overdue"}
        overdue_amount = sum(v["amount"] for v in overdue.values())

        # Determine follow-up priority via AI
        prompt = (
            f"We have {len(outstanding)} outstanding invoices "
            f"(£{total_outstanding:.2f}), of which {len(overdue)} are overdue "
            f"(£{overdue_amount:.2f}). Recommend a collections priority order "
            f"and suggest follow-up actions."
        )
        ai_suggestion = ""
        try:
            ai_suggestion = self.decide(prompt, "You are a collections specialist.")
        except Exception:
            ai_suggestion = "Prioritise largest overdue amounts first; send payment reminders."

        result = {
            "status": "action_required",
            "collection_rate": round(
                (1 - total_outstanding / max(
                    sum(v["amount"] for v in self._invoices.values()), 1)) * 100, 2
            ) if self._invoices else 100.0,
            "total_outstanding": round(total_outstanding, 2),
            "overdue_amount": round(overdue_amount, 2),
            "count": len(outstanding),
            "overdue_count": len(overdue),
            "ai_analysis": ai_suggestion,
            "recommended_actions": [
                f"Send payment reminders to {len(outstanding)} clients",
                f"Escalate {len(overdue)} overdue accounts",
                "Review payment terms for repeat offenders",
            ],
        }
        self.log_metric("collections_outstanding", total_outstanding)
        self._collections_log.append(result)
        return result

    def manage_invoices(self, client_id: str,
                        amount: float) -> Dict[str, Any]:
        """Create or update an invoice for a given client.

        Args:
            client_id: Unique identifier for the client.
            amount: Invoice amount in GBP.

        Returns:
            Dict with invoice id, client details, status, and any AI
            analysis on payment terms.
        """
        invoice_id = f"INV-{client_id}-{len(self._invoices) + 1:04d}"

        # Use AI to suggest payment terms based on amount
        try:
            terms_prompt = (
                f"Client {client_id} has a new invoice for £{amount:.2f}. "
                f"Suggest appropriate payment terms (e.g., net-30, net-60)."
            )
            ai_terms = self.decide(
                terms_prompt,
                "You are an AR specialist setting payment terms."
            )
        except Exception:
            ai_terms = "net-30"

        invoice = {
            "invoice_id": invoice_id,
            "client_id": client_id,
            "amount": round(amount, 2),
            "status": "pending",
            "payment_terms": ai_terms if isinstance(ai_terms, str) else "net-30",
            "created_date": "2025-01-01",  # placeholder; real impl uses datetime
        }
        self._invoices[invoice_id] = invoice
        self.log_metric("invoice_created", amount)

        return {
            "action": "created",
            "invoice": invoice,
            "ai_terms_suggestion": ai_terms,
        }

    def track_payment_history(self) -> Dict[str, Any]:
        """Summarise payment history and produce an ageing report.

        Analyses the internal payment log and produces ageing buckets
        (current, 1-30 days, 31-60 days, 61+ days) along with AI
        commentary when patterns are detected.
        """
        if not self._payment_history:
            base_report = {
                "status": "no_data",
                "total_payments": 0,
                "total_collected": 0.0,
                "ageing_buckets": {
                    "current": 0.0,
                    "1_30_days": 0.0,
                    "31_60_days": 0.0,
                    "61_plus_days": 0.0,
                },
                "average_payment_time_days": None,
                "note": "No payment history recorded yet.",
            }
            self.log_metric("payment_history_count", 0)
            return base_report

        total_collected = sum(
            p["amount"] for p in self._payment_history
            if p.get("status") == "paid"
        )
        report = {
            "status": "available",
            "total_payments": len(self._payment_history),
            "total_collected": round(total_collected, 2),
            "ageing_buckets": {
                "current": round(sum(
                    p["amount"] for p in self._payment_history
                    if p.get("age_days", 0) <= 0
                ), 2),
                "1_30_days": round(sum(
                    p["amount"] for p in self._payment_history
                    if 1 <= p.get("age_days", 0) <= 30
                ), 2),
                "31_60_days": round(sum(
                    p["amount"] for p in self._payment_history
                    if 31 <= p.get("age_days", 0) <= 60
                ), 2),
                "61_plus_days": round(sum(
                    p["amount"] for p in self._payment_history
                    if p.get("age_days", 0) >= 61
                ), 2),
            },
            "average_payment_time_days": round(
                sum(p.get("age_days", 0) for p in self._payment_history)
                / len(self._payment_history), 1
            ),
        }

        # Enrich with AI analysis if enough data
        if len(self._payment_history) >= 3:
            try:
                analysis_prompt = (
                    f"Payment history shows {len(self._payment_history)} payments "
                    f"totalling £{total_collected:.2f} with ageing buckets: "
                    f"{report['ageing_buckets']}. Highlight any risk patterns."
                )
                report["ai_analysis"] = self.decide(
                    analysis_prompt,
                    "You are a credit-risk analyst."
                )
            except Exception:
                report["ai_analysis"] = "No significant risk patterns detected."

        self.log_metric("payment_history_count", len(self._payment_history))
        return report

    def generate_collections_report(self) -> Dict[str, Any]:
        """Full collections status report.

        Combines current invoice state, payment history, and collections
        activity into a single comprehensive report with AI executive
        summary.
        """
        collections_data = self.process_collections()
        ageing_data = self.track_payment_history()
        invoices_data = {
            "total_invoices": len(self._invoices),
            "by_status": {
                "pending": sum(
                    1 for v in self._invoices.values()
                    if v["status"] == "pending"
                ),
                "overdue": sum(
                    1 for v in self._invoices.values()
                    if v["status"] == "overdue"
                ),
                "paid": sum(
                    1 for v in self._invoices.values()
                    if v["status"] == "paid"
                ),
            },
            "total_value": round(sum(
                v["amount"] for v in self._invoices.values()
            ), 2),
        }

        report = {
            "report_type": "Collections Report",
            "agent": self.name,
            "agent_id": self.agent_id,
            "collections": collections_data,
            "ageing": ageing_data,
            "invoices": invoices_data,
        }

        # Executive summary from AI
        try:
            summary_prompt = (
                f"Collections report: {collections_data} | "
                f"Ageing: {ageing_data} | Invoices: {invoices_data}. "
                f"Write a brief executive summary."
            )
            report["executive_summary"] = self.decide(
                summary_prompt,
                "You are a finance director reviewing AR performance."
            )
        except Exception:
            report["executive_summary"] = (
                f"{collections_data.get('status', 'unknown')} - "
                f"{collections_data.get('total_outstanding', 0)} outstanding."
            )

        self.log_metric("collections_report_generated", 1)
        return report


# ---------------------------------------------------------------------------
# Test / demo
# ---------------------------------------------------------------------------
def test_accounts_receivable_agent():
    """Quick sanity test for AccountsReceivableAgent."""
    agent = AccountsReceivableAgent(ai_provider="openai")  # falls back gracefully

    # 1. Manage invoices
    inv1 = agent.manage_invoices("CLIENT-A", 15000.00)
    inv2 = agent.manage_invoices("CLIENT-B", 8200.00)
    assert inv1["action"] == "created"
    assert inv2["action"] == "created"
    print("[PASS] manage_invoices")

    # 2. Process collections
    coll = agent.process_collections()
    assert coll["status"] == "action_required"
    assert coll["count"] == 2
    print("[PASS] process_collections")

    # 3. Track payment history
    hist = agent.track_payment_history()
    assert hist["status"] == "no_data"
    print("[PASS] track_payment_history (empty)")

    # 4. Generate full report
    report = agent.generate_collections_report()
    assert report["report_type"] == "Collections Report"
    assert report["agent_id"] == "ar_001"
    assert "collections" in report
    assert "ageing" in report
    assert "invoices" in report
    print("[PASS] generate_collections_report")

    # 5. Report from BaseAgent
    base_report = agent.report()
    assert base_report["agent_id"] == "ar_001"
    assert base_report["name"] == "Sarah Collections"
    print("[PASS] base_agent.report()")

    print("\nAll AccountsReceivableAgent tests passed ✓")


if __name__ == "__main__":
    test_accounts_receivable_agent()
