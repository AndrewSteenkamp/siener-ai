#!/usr/bin/env python3
"""
Deputy CEO Orchestrator — The central nervous system of VelocityAI.

This is me (the Deputy CEO). I:
1. Deploy and manage all department leaders and their specialist agents
2. Quality-check everything before it reaches the CEO
3. Route decisions to the right department
4. Aggregate reports for executive review
5. Escalate critical issues that need human CEO attention
"""

import sys
import os
import json
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'core'))
from base_agent import BaseAgent
from ai_helper import AIHelper
from department_leader import DepartmentLeader

logger = logging.getLogger(__name__)


@dataclass
class DepartmentConfig:
    """Configuration for a department in the VelocityAI system."""
    name: str
    leader_name: str
    leader_id: str
    agents: List[Dict[str, Any]] = field(default_factory=list)
    enabled: bool = True


class DeputyCEOOrchestrator:
    """
    Deputy CEO — Orchestrates all departments and agents.

    This is the quality control layer between specialists and the CEO.

    Architecture:
        Specialist Agents
            → Department Leaders (quality check)
                → Deputy CEO (aggregation, quality check)
                    → Human CEO (strategic decisions, final approval)

    The Deputy CEO:
    - Deploys all agents and department leaders
    - Runs daily operations across all departments
    - Quality-checks department reports before reaching CEO
    - Escalates critical items requiring human judgment
    - Maintains system health and performance metrics
    """

    def __init__(self, ai_provider: Optional[str] = None):
        self.title = "Deputy CEO"
        self.company = "VelocityAI Media (Pty) Ltd"
        self.location = "South Africa"
        self.incubation_period = True  # First days — learning mode
        self.ai = AIHelper(provider=ai_provider or os.getenv('AI_PROVIDER', 'huggingface'))

        # Department structure
        self.departments: Dict[str, DepartmentLeader] = {}
        self.all_agents: Dict[str, Any] = {}
        self.system_health = {
            "status": "INITIALIZING",
            "uptime": 0,
            "total_agents": 0,
            "active_departments": 0,
            "last_daily_run": None,
            "errors": []
        }

        # Quality control
        self.quality_threshold = 0.8  # Minimum quality score
        self.daily_run_count = 0
        self.escalation_queue = []

        print(f"\n{'='*60}")
        print(f"🏢 VelocityAI Media (Pty) Ltd")
        print(f"👔 Deputy CEO Orchestrator Initializing...")
        print(f"{'='*60}")

    def deploy_all_agents(self) -> None:
        """Deploy all agents and organize into departments."""
        print("\n📋 Deploying all agents into departments...")

        # Import all agent classes
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'agents'))

        # ---- Executive Department ----
        from ceo_agent import CEOAgent
        from cfo_agent import CFOAgent
        from coo_agent import COOAgent

        exec_dept = DepartmentLeader(
            "Andrew Sterling", "Executive", "exec_leader_001"
        )
        ceo = CEOAgent()
        cfo = CFOAgent()
        coo = COOAgent()
        exec_dept.add_agent(ceo)
        exec_dept.add_agent(cfo)
        exec_dept.add_agent(coo)
        exec_dept.set_kpi("monthly_revenue_target", 3000000)
        exec_dept.set_kpi("profit_margin_target", 85)
        self.departments["executive"] = exec_dept
        self.all_agents["ceo"] = ceo
        self.all_agents["cfo"] = cfo
        self.all_agents["coo"] = coo
        print(f"   ✅ Executive: CEO, CFO, COO deployed")

        # ---- Sales & Marketing Department ----
        from sales_agent import SalesAgent
        from marketing_director_agent import MarketingDirectorAgent

        sales_mkt_dept = DepartmentLeader(
            "Robert Revenue", "Sales & Marketing", "sales_mkt_leader_001"
        )
        sales = SalesAgent()
        marketing = MarketingDirectorAgent()
        sales_mkt_dept.add_agent(sales)
        sales_mkt_dept.add_agent(marketing)
        sales_mkt_dept.set_kpi("monthly_new_clients_target", 15)
        sales_mkt_dept.set_kpi("marketing_lead_target", 300)
        self.departments["sales_marketing"] = sales_mkt_dept
        self.all_agents["sales"] = sales
        self.all_agents["marketing"] = marketing
        print(f"   ✅ Sales & Marketing: Sales, Marketing Director deployed")

        # ---- Finance Department ----
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'agents', 'finance'))
        from accounts_receivable_agent import AccountsReceivableAgent
        from treasury_manager_agent import TreasuryManagerAgent

        finance_dept = DepartmentLeader(
            "Marcus Johannesburg", "Finance", "finance_leader_001"
        )
        ar = AccountsReceivableAgent()
        treasury = TreasuryManagerAgent()
        finance_dept.add_agent(ar)
        finance_dept.add_agent(treasury)
        finance_dept.set_kpi("collection_rate_target", 0.95)
        self.departments["finance"] = finance_dept
        self.all_agents["accounts_receivable"] = ar
        self.all_agents["treasury"] = treasury
        print(f"   ✅ Finance: Accounts Receivable, Treasury Manager deployed")

        # ---- Legal & Compliance Department ----
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'agents', 'legal'))
        from general_counsel_agent import GeneralCounselAgent
        from data_privacy_officer_agent import DataPrivacyOfficerAgent

        legal_dept = DepartmentLeader(
            "Catherine Legal", "Legal & Compliance", "legal_leader_001"
        )
        gc = GeneralCounselAgent()
        dpo = DataPrivacyOfficerAgent()
        legal_dept.add_agent(gc)
        legal_dept.add_agent(dpo)
        legal_dept.set_kpi("compliance_score_target", 95)
        self.departments["legal"] = legal_dept
        self.all_agents["general_counsel"] = gc
        self.all_agents["dpo"] = dpo
        print(f"   ✅ Legal & Compliance: General Counsel, Privacy Officer deployed")

        # ---- Technology Department ----
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'agents', 'technology'))
        from cto_agent import CTOAgent

        tech_dept = DepartmentLeader(
            "Alex Technology", "Technology", "tech_leader_001"
        )
        cto = CTOAgent()
        tech_dept.add_agent(cto)
        tech_dept.set_kpi("uptime_target", 99.5)
        tech_dept.set_kpi("security_score_target", 95)
        self.departments["technology"] = tech_dept
        self.all_agents["cto"] = cto
        print(f"   ✅ Technology: CTO deployed")

        # ---- Creative Department ----
        from creative_agent import CreativeAgent

        creative_dept = DepartmentLeader(
            "Maya Creative", "Creative", "creative_leader_001"
        )
        creative = CreativeAgent()
        creative_dept.add_agent(creative)
        creative_dept.set_kpi("monthly_video_target", 2000)
        self.departments["creative"] = creative_dept
        self.all_agents["creative"] = creative
        print(f"   ✅ Creative: Creative Director deployed")

        # ---- HR Department ----
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'agents', 'hr'))
        from chro_agent import CHROAgent

        hr_dept = DepartmentLeader(
            "Diana People", "Human Resources", "hr_leader_001"
        )
        chro = CHROAgent()
        hr_dept.add_agent(chro)
        hr_dept.set_kpi("satisfaction_target", 4.5)
        hr_dept.set_kpi("retention_target", 95)
        self.departments["hr"] = hr_dept
        self.all_agents["chro"] = chro
        print(f"   ✅ HR: CHRO deployed")

        # ---- Customer Success Department ----
        from customer_success_agent import CustomerSuccessAgent

        cs_dept = DepartmentLeader(
            "Jennifer Success", "Customer Success", "cs_leader_001"
        )
        cs = CustomerSuccessAgent()
        cs_dept.add_agent(cs)
        cs_dept.set_kpi("satisfaction_target", 4.5)
        cs_dept.set_kpi("retention_target", 0.95)
        self.departments["customer_success"] = cs_dept
        self.all_agents["customer_success"] = cs
        print(f"   ✅ Customer Success: Customer Success Manager deployed")

        # Update system health
        self.system_health["status"] = "OPERATIONAL"
        self.system_health["total_agents"] = len(self.all_agents)
        self.system_health["active_departments"] = len(self.departments)
        print(f"\n   🎯 Total: {len(self.all_agents)} agents across {len(self.departments)} departments")
        print(f"   🏢 Company: {self.company}")
        print(f"   🌍 Location: {self.location}")

    async def run_daily_operations(self) -> Dict[str, Any]:
        """Execute daily operations across all departments."""
        print(f"\n{'='*60}")
        print(f"🌅 DAILY OPERATIONS - Day {self.daily_run_count + 1}")
        print(f"📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}")

        self.daily_run_count += 1
        operations_results = {}

        # Phase 1: Collect department reports
        print("\n📊 PHASE 1: COLLECTING DEPARTMENT REPORTS")
        print("-" * 40)

        for dept_name, dept_leader in self.departments.items():
            try:
                print(f"   📋 {dept_name.upper()}...", end=" ")
                dept_report = dept_leader.compile_department_report()
                operations_results[dept_name] = dept_report
                qc = dept_report["quality_check"]
                score = qc["quality_score"]
                issues = qc["reports_with_issues"]
                status = "✅" if qc["quality_threshold_met"] else "⚠️"
                print(f"{status} Quality: {score:.0%}, Issues: {issues}")
            except Exception as e:
                print(f"❌ ERROR: {e}")
                operations_results[dept_name] = {"error": str(e)}
                self.system_health["errors"].append(f"{dept_name}: {e}")

        # Phase 2: Quality check — Deputy CEO reviews all department reports
        print("\n🔍 PHASE 2: DEPUTY CEO QUALITY CHECK")
        print("-" * 40)

        quality_results = self._quality_check_all(operations_results)

        # Phase 3: Escalate critical issues
        print("\n🚨 PHASE 3: ESCALATION CHECK")
        print("-" * 40)

        escalations = self._check_escalations(quality_results)
        if escalations:
            print(f"   ⚠️ {len(escalations)} items require CEO attention")
            for esc in escalations:
                print(f"      • [{esc['priority']}] {esc['department']}: {esc['summary'][:100]}")
        else:
            print("   ✅ No critical issues requiring escalation")

        # Phase 4: Generate executive summary
        print("\n📈 PHASE 4: EXECUTIVE SUMMARY")
        print("-" * 40)

        summary = self._generate_executive_summary(operations_results, quality_results, escalations)

        # Update system health
        self.system_health["last_daily_run"] = datetime.now().isoformat()

        # Phase 5: Print summary
        print(f"\n{'='*60}")
        print(f"✅ DAILY OPERATIONS COMPLETE")
        print(f"{'='*60}")

        return {
            "summary": summary,
            "department_reports": operations_results,
            "quality_check": quality_results,
            "escalations": escalations,
            "run_timestamp": datetime.now().isoformat(),
            "run_number": self.daily_run_count
        }

    def _quality_check_all(self, dept_reports: Dict[str, Any]) -> Dict[str, Any]:
        """Deputy CEO performs comprehensive quality check on all departments."""
        passed = 0
        failed = 0
        total_issues = 0
        dept_statuses = {}

        for dept_name, report in dept_reports.items():
            if "error" in report:
                failed += 1
                dept_statuses[dept_name] = {"status": "ERROR", "issues": 1, "score": 0}
                total_issues += 1
                continue

            qc = report.get("quality_check", {})
            score = qc.get("quality_score", 0)
            issues = qc.get("reports_with_issues", 0)
            threshold_met = qc.get("quality_threshold_met", False)

            total_issues += issues

            if threshold_met:
                passed += 1
                dept_statuses[dept_name] = {"status": "PASS", "issues": issues, "score": score}
            else:
                failed += 1
                dept_statuses[dept_name] = {"status": "BELOW_THRESHOLD", "issues": issues, "score": score}

        overall_score = sum(s["score"] for s in dept_statuses.values()) / max(len(dept_statuses), 1)

        return {
            "overall_quality_score": round(overall_score, 2),
            "threshold_met": overall_score >= self.quality_threshold,
            "departments_passed": passed,
            "departments_failed": failed,
            "total_issues": total_issues,
            "department_statuses": dept_statuses,
            "checked_by": "Deputy CEO",
            "checked_at": datetime.now().isoformat()
        }

    def _check_escalations(self, quality_check: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Check which issues need CEO attention."""
        escalations = []

        # Check for failing departments
        for dept_name, status in quality_check.get("department_statuses", {}).items():
            if status.get("status") == "ERROR":
                escalations.append({
                    "department": dept_name,
                    "priority": "HIGH",
                    "summary": f"{dept_name} department reported an error during operations",
                    "recommended_action": "Review department configuration and agent health"
                })
            elif status.get("status") == "BELOW_THRESHOLD":
                escalations.append({
                    "department": dept_name,
                    "priority": "MEDIUM",
                    "summary": f"{dept_name} department quality score ({status.get('score', 0):.0%}) below threshold",
                    "recommended_action": "Review department reports for quality issues"
                })

        self.escalation_queue = escalations
        return escalations

    def _generate_executive_summary(self, operations: Dict, quality: Dict, escalations: List) -> Dict:
        """Generate the executive summary for CEO review."""
        return {
            "company": self.company,
            "report_date": datetime.now().isoformat(),
            "daily_run": self.daily_run_count,
            "incubation_period": self.incubation_period,
            "key_metrics": {
                "active_departments": len(self.departments),
                "total_agents": len(self.all_agents),
                "quality_score": quality.get("overall_quality_score", 0),
                "departments_passed": quality.get("departments_passed", 0),
                "departments_with_issues": quality.get("departments_failed", 0),
                "escalations": len(escalations)
            },
            "system_health": self.system_health,
            "next_steps": [
                "Review department reports for any flagged issues",
                "Approve or reject escalated items",
                "Set strategic direction for next operations cycle",
                "Monitor incubation period metrics"
            ],
            "generated_by": "Deputy CEO Orchestrator"
        }

    def get_agent(self, agent_id: str) -> Optional[Any]:
        """Get an agent by its ID key."""
        return self.all_agents.get(agent_id)

    def get_department_report(self, dept_name: str) -> Optional[Dict]:
        """Get a quick report from a specific department."""
        dept = self.departments.get(dept_name)
        if dept:
            return dept.compile_department_report()
        return None

    def status_report(self) -> Dict[str, Any]:
        """Get the full system status report."""
        return {
            "company": self.company,
            "deputy_ceo": self.title,
            "status": self.system_health["status"],
            "departments": {
                name: {
                    "leader": dept.leader_name,
                    "agents": len(dept.managed_agents),
                    "kpis": dept.department_kpis
                }
                for name, dept in self.departments.items()
            },
            "total_agents": self.system_health["total_agents"],
            "total_departments": self.system_health["active_departments"],
            "incubation_period": self.incubation_period,
            "last_daily_run": self.system_health["last_daily_run"],
            "escalations_pending": len(self.escalation_queue)
        }

    def __str__(self) -> str:
        return f"👔 Deputy CEO | {self.company} | {self.system_health['total_agents']} agents, {self.system_health['active_departments']} departments"


async def main():
    """Test the full system."""
    print("🚀 Initializing VelocityAI System...")

    # Initialize Deputy CEO
    deputy_ceo = DeputyCEOOrchestrator()

    # Deploy all agents
    deputy_ceo.deploy_all_agents()

    # Run daily operations
    results = await deputy_ceo.run_daily_operations()

    print(f"\n📊 System Status:")
    print(f"   Departments: {len(deputy_ceo.departments)}")
    print(f"   Agents: {len(deputy_ceo.all_agents)}")
    print(f"   Quality Score: {results['quality_check']['overall_quality_score']:.0%}")
    print(f"   Escalations: {len(results['escalations'])}")

    print(f"\n🎉 SYSTEM FULLY OPERATIONAL!")
    return deputy_ceo


if __name__ == "__main__":
    asyncio.run(main())
