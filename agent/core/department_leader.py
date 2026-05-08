"""
DepartmentLeader — Base class for department leaders.
Each department leader manages specialist agents and reports up to the Deputy CEO.

Chain of command:
  Specialist Agent → Department Leader (quality check) → Deputy CEO → CEO
"""

import json
import logging
from datetime import datetime
from typing import Dict, List, Any, Optional

logger = logging.getLogger(__name__)


class DepartmentLeader:
    """
    Base class for department leaders who manage teams of specialist agents.

    Each department leader:
    - Manages their department's agents (specialists)
    - Aggregates reports from specialists
    - Performs quality checks before passing reports upward
    - Sets departmental KPIs and targets
    - Routes decisions to appropriate specialist or upward to Deputy CEO
    """

    def __init__(self, name: str, department: str, agent_id: str,
                 managed_agents: Optional[List[Any]] = None):
        self.name = name
        self.department = department
        self.agent_id = agent_id
        self.managed_agents = managed_agents or []
        self.department_kpis = {}
        self.quality_threshold = 0.8  # Minimum quality score to pass upward
        self.incidents = []

    def add_agent(self, agent: Any) -> None:
        """Add an agent to this department."""
        self.managed_agents.append(agent)
        logger.info(f"{agent.name} added to {self.department} department")

    def collect_reports(self) -> List[Dict[str, Any]]:
        """Collect reports from all managed agents."""
        reports = []
        for agent in self.managed_agents:
            try:
                if hasattr(agent, 'report'):
                    reports.append(agent.report())
                else:
                    reports.append({
                        "agent_id": getattr(agent, 'agent_id', 'unknown'),
                        "name": getattr(agent, 'name', 'Unknown'),
                        "role": getattr(agent, 'role', 'Agent'),
                        "status": "report_unavailable"
                    })
            except Exception as e:
                logger.error(f"Failed to get report from {agent}: {e}")
                reports.append({
                    "agent_id": getattr(agent, 'agent_id', 'unknown'),
                    "error": str(e)
                })
        return reports

    def quality_check(self, reports: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Perform quality check on reports before passing upward.

        Returns quality score (0-1), issues found, and passed reports.
        """
        issues = []
        passed_reports = []

        for report in reports:
            issues_found = self._evaluate_report_quality(report)
            if issues_found:
                issues.append({
                    "agent_id": report.get("agent_id", "unknown"),
                    "issues": issues_found
                })
            passed_reports.append(report)

        quality_score = 1.0 - (len(issues) / max(len(reports), 1)) * 0.25

        return {
            "department": self.department,
            "department_leader": self.name,
            "quality_score": round(quality_score, 2),
            "quality_threshold_met": quality_score >= self.quality_threshold,
            "total_reports": len(reports),
            "reports_with_issues": len(issues),
            "issues": issues,
            "passed_reports": passed_reports,
            "checked_at": datetime.now().isoformat()
        }

    def _evaluate_report_quality(self, report: Dict[str, Any]) -> List[str]:
        """Evaluate a single report for quality issues."""
        issues = []
        if "error" in report:
            issues.append(f"Report contains error: {report['error']}")
        return issues

    def compile_department_report(self) -> Dict[str, Any]:
        """
        Compile the full department report with quality check results.

        This is what gets sent to the Deputy CEO.
        """
        reports = self.collect_reports()
        quality = self.quality_check(reports)

        return {
            "department": self.department,
            "leader": self.name,
            "leader_id": self.agent_id,
            "quality_check": quality,
            "agent_reports": reports,
            "department_kpis": self.department_kpis,
            "compiled_at": datetime.now().isoformat()
        }

    def set_kpi(self, key: str, value: Any) -> None:
        """Set a departmental KPI."""
        self.department_kpis[key] = {"value": value, "updated_at": datetime.now().isoformat()}

    def log_incident(self, incident_type: str, details: str) -> None:
        """Log a department incident."""
        self.incidents.append({
            "type": incident_type,
            "details": details,
            "timestamp": datetime.now().isoformat()
        })

    def __str__(self) -> str:
        return f"{self.agent_id} | {self.name} | {self.department} Dept | {len(self.managed_agents)} agents"
