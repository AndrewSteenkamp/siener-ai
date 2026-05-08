"""
Siener AI — Agent Orchestrator.

Launches the full 13-agent department structure for Siener AI.
Each agent operates independently using Siener's own API keys.
"""

import os
import sys
from pathlib import Path

# Ensure Siener's own core and agents are on path
SIENER_ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(SIENER_ROOT / "core"))
sys.path.insert(0, str(SIENER_ROOT))

from dotenv import load_dotenv
env_path = SIENER_ROOT / "config" / ".env"
if env_path.exists():
    load_dotenv(env_path)

from config.business import SIENER_CONFIG


class SienerOrchestrator:
    """Full agent team for Siener AI — financial market analysis SaaS."""

    def __init__(self):
        self.business = SIENER_CONFIG
        self.provider = os.getenv("AI_PROVIDER", "deepseek")

    def deploy_all_agents(self):
        """Initialize all 8 departments with their agents."""
        print(f"🚀 Deploying Siener AI Agent Team")
        print(f"   Provider: {self.provider}")
        print(f"   Domain: {self.business['domain']}")

        departments = {}

        # Executive
        from agents.ceo_agent import CEOAgent
        from agents.cfo_agent import CFOAgent
        from agents.coo_agent import COOAgent
        departments["executive"] = {
            "ceo": CEOAgent(config=self.business),
            "cfo": CFOAgent(config=self.business),
            "coo": COOAgent(config=self.business),
        }

        # Sales & Marketing
        from agents.sales_agent import SalesAgent
        from agents.marketing_director_agent import MarketingDirectorAgent
        departments["sales_marketing"] = {
            "sales": SalesAgent(config=self.business),
            "marketing_director": MarketingDirectorAgent(config=self.business),
        }

        # Finance
        from agents.finance.accounts_receivable_agent import AccountsReceivableAgent
        from agents.finance.treasury_manager_agent import TreasuryManagerAgent
        departments["finance"] = {
            "accounts_receivable": AccountsReceivableAgent(config=self.business),
            "treasury": TreasuryManagerAgent(config=self.business),
        }

        # Legal
        from agents.legal.general_counsel_agent import GeneralCounselAgent
        from agents.legal.data_privacy_officer_agent import DataPrivacyOfficerAgent
        departments["legal"] = {
            "general_counsel": GeneralCounselAgent(config=self.business),
            "data_privacy": DataPrivacyOfficerAgent(config=self.business),
        }

        # Technology
        from agents.technology.cto_agent import CTOAgent
        from agents.technology.engineering_agent import EngineeringAgent
        from agents.technology.product_agent import ProductAgent
        departments["technology"] = {
            "cto": CTOAgent(config=self.business),
            "engineering": EngineeringAgent(config=self.business),
            "product": ProductAgent(config=self.business),
        }

        # Creative
        from agents.creative_agent import CreativeAgent
        departments["creative"] = {
            "creative_director": CreativeAgent(config=self.business),
        }

        # HR
        from agents.hr.chro_agent import CHROAgent
        departments["hr"] = {
            "chro": CHROAgent(config=self.business),
        }

        # Customer Success
        from agents.customer_success_agent import CustomerSuccessAgent
        departments["customer_success"] = {
            "customer_success": CustomerSuccessAgent(config=self.business),
        }

        print(f"   ✅ {len(departments)} departments, 13 agents deployed")
        print(f"   Business: {self.business['company']}")
        print(f"   Product: {self.business['product']['tiers'][0]['name']} — ${self.business['product']['tiers'][0]['price_usd']}/mo")

        return departments

    def run_daily_operations(self):
        """Run standard daily operations for Siener AI."""
        depts = self.deploy_all_agents()

        # Daily tasks for Siener:
        # 1. CEO: Strategic market positioning
        # 2. Marketing Director: Plan content for social channels
        # 3. CTO: Monitor engine health
        # 4. Product Agent: Analyze market data for reports
        # 5. CFO: Track usage costs, revenue projections

        return {
            "business": self.business["company"],
            "status": "operational",
            "departments_active": len(depts),
        }


if __name__ == "__main__":
    orch = SienerOrchestrator()
    orch.deploy_all_agents()
