"""
Siener AI — Agent Team (Multi-Nodal, Persistent Memory).

Agents learn their business from memory, work using their own keys,
and save what they learn back to memory. They stay with the business.
"""

import os, sys
from pathlib import Path

SIENER_ROOT = Path(__file__).resolve().parent
SHARED = Path.home() / "Manus-Projects-WORKING" / "_consolidated" / "01-velocityai-core"

sys.path.insert(0, str(SIENER_ROOT))
sys.path.insert(0, str(SHARED / "core"))
sys.path.insert(0, str(SHARED / "agents"))

from dotenv import load_dotenv
load_dotenv(SIENER_ROOT / "config" / ".env")

from agent_memory import SIENER_MEMORY as mem
from business_context import SIENER_CONTEXT

from ceo_agent import CEOAgent
from cfo_agent import CFOAgent
from coo_agent import COOAgent
from sales_agent import SalesAgent
from marketing_director_agent import MarketingDirectorAgent
from creative_agent import CreativeAgent
from customer_success_agent import CustomerSuccessAgent
from finance.accounts_receivable_agent import AccountsReceivableAgent
from finance.treasury_manager_agent import TreasuryManagerAgent
from hr.chro_agent import CHROAgent
from legal.general_counsel_agent import GeneralCounselAgent
from legal.data_privacy_officer_agent import DataPrivacyOfficerAgent
from technology.cto_agent import CTOAgent


class SienerTeam:
    def __init__(self):
        ctx = SIENER_CONTEXT
        self.memory = mem

        self.ceo = CEOAgent(); self.ceo.business = ctx; self.ceo.memory = mem
        self.cfo = CFOAgent(); self.cfo.business = ctx; self.cfo.memory = mem
        self.coo = COOAgent(); self.coo.business = ctx; self.coo.memory = mem
        self.sales = SalesAgent(); self.sales.business = ctx; self.sales.memory = mem
        self.marketing = MarketingDirectorAgent(); self.marketing.business = ctx; self.marketing.memory = mem
        self.creative = CreativeAgent(); self.creative.business = ctx; self.creative.memory = mem
        self.cs = CustomerSuccessAgent(); self.cs.business = ctx; self.cs.memory = mem
        self.ar = AccountsReceivableAgent(); self.ar.business = ctx; self.ar.memory = mem
        self.treasury = TreasuryManagerAgent(); self.treasury.business = ctx; self.treasury.memory = mem
        self.chro = CHROAgent(); self.chro.business = ctx; self.chro.memory = mem
        self.gc = GeneralCounselAgent(); self.gc.business = ctx; self.gc.memory = mem
        self.dpo = DataPrivacyOfficerAgent(); self.dpo.business = ctx; self.dpo.memory = mem
        self.cto = CTOAgent(); self.cto.business = ctx; self.cto.memory = mem

        key = os.getenv("DEEPSEEK_API_KEY", "NONE")[:12]
        print(f"🚀 Siener AI Team: 13 agents | {ctx.domain} | key:{key}...")
        print(f"   Memory: {len(mem.data['conversations'])} observations, "
              f"{len(mem.data['knowledge']['decisions_made'])} decisions")

    def run_daily(self):
        """Each department runs its tasks, learns, and saves."""
        results = {}

        results["ceo"] = self.ceo.decide(self.ceo.business_prompt(
            "Review Siener AI's current state from memory. What is today's single most important action?"
        ))
        self.memory.agent_note("CEO", f"Daily review completed")

        results["cto"] = self.cto.decide(self.cto.business_prompt(
            "From memory, Siener engine is built but not deployed to sienerai.com. "
            "What's the concrete deployment plan — specific steps, not general advice?"
        ))
        self.memory.agent_note("CTO", "Deployment plan reviewed")

        results["marketing"] = self.marketing.decide(self.marketing.business_prompt(
            "Siener has zero social presence. Plan first 3 actions to attract users with $0 budget. "
            "Target: traders and investors who want market analysis."
        ))
        self.memory.agent_note("Marketing", "Launch strategy planned")

        self.memory.learn("Daily operations completed by CEO, CTO, and Marketing")
        return results


team = SienerTeam()

if __name__ == "__main__":
    print("\n═══ SIENER AI — AGENT OPERATIONS ═══\n")
    results = team.run_daily()
    for dept, result in results.items():
        print(f"── {dept.upper()} ──")
        print(result[:500] if result else "No result")
        print()
    print(f"Memory saved: {team.memory.path}")
