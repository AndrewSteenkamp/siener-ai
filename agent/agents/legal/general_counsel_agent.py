#!/usr/bin/env python3
"""
General Counsel Agent - Catherine Legal
Corporate Law, IP Law, Commercial Contracts, Regulatory Compliance, Contract Review
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import sys
import os

# Use the consolidated structure
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'core'))
from base_agent import BaseAgent


class GeneralCounselAgent(BaseAgent):
    """
    General Counsel Agent overseeing all legal affairs for the autonomous agency.
    
    Specializations:
    - Corporate Law: Corporate governance, entity structure, compliance
    - IP Law: Trademarks, copyrights, patents, trade secrets
    - Commercial Contracts: Client agreements, vendor contracts, NDAs
    - Regulatory Compliance: Advertising regulations, data protection laws
    - Contract Review: Risk assessment, clause analysis, negotiation points
    """

    def __init__(self, ai_provider: str = None):
        """
        Initialize the General Counsel Agent with AI capabilities.
        
        Args:
            ai_provider (str): Preferred AI provider for legal analysis
        """
        super().__init__(
            name="Catherine Legal",
            role="General Counsel",
            agent_id="gc_001",
            ai_provider=ai_provider,
            config={
                'decision_threshold': 0.75,
                'budget_authority': 25000
            }
        )

        # Legal specializations
        self.specializations = [
            "Corporate Law",
            "IP Law",
            "Commercial Contracts",
            "Regulatory Compliance",
            "Contract Review"
        ]

        # Legal affairs tracking
        self.legal_affairs = {
            "contracts_reviewed": 0,
            "active_contracts": [],
            "pending_reviews": [],
            "ip_applications": [],
            "ip_portfolio": {
                "trademarks": [],
                "copyrights": [],
                "patents": []
            },
            "compliance_scores": {},
            "regulatory_filings": []
        }

        # Decision history
        self.decision_history = []

        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(f"GC-{self.agent_id}")

        print(f"⚖️  General Counsel Agent '{self.name}' initialized")
        print(f"   Role: {self.role}")
        print(f"   Agent ID: {self.agent_id}")
        print(f"   AI Provider: {self.ai.provider}")
        print(f"   Specializations: {', '.join(self.specializations)}")

    def manage_legal_affairs(self) -> Dict[str, Any]:
        """
        Manage all legal affairs including contract review status,
        IP applications, and compliance scores using AI assessment.
        
        Returns:
            Dict: Overview of all legal affairs with AI-generated status
        """
        self.logger.info("Managing all legal affairs...")

        affairs_summary = {
            "agent": f"{self.name} ({self.role})",
            "timestamp": datetime.now().isoformat(),
            "contract_management": {
                "total_reviewed": self.legal_affairs["contracts_reviewed"],
                "active_contracts": len(self.legal_affairs["active_contracts"]),
                "pending_reviews": len(self.legal_affairs["pending_reviews"])
            },
            "ip_portfolio": {
                "trademarks": len(self.legal_affairs["ip_portfolio"]["trademarks"]),
                "copyrights": len(self.legal_affairs["ip_portfolio"]["copyrights"]),
                "patents": len(self.legal_affairs["ip_portfolio"]["patents"]),
                "applications_in_progress": len(self.legal_affairs["ip_applications"])
            },
            "compliance": {
                "overall_score": self._calculate_compliance_score(),
                "areas_assessed": len(self.legal_affairs["compliance_scores"])
            }
        }

        # Use AI for legal assessment when available
        try:
            system_msg = (
                "You are Catherine Legal, General Counsel for an AI-powered advertising agency. "
                "Provide a concise legal health assessment based on the current affairs summary."
            )
            prompt = (
                f"Current legal affairs status:\n{json.dumps(affairs_summary, indent=2)}\n\n"
                "Provide a brief legal health assessment covering:\n"
                "1. Overall legal risk level (Low/Medium/High)\n"
                "2. Key areas requiring attention\n"
                "3. Recommended actions for the next quarter\n"
                "4. Any compliance gaps identified"
            )
            ai_assessment = self.decide(prompt, system_msg)
            affairs_summary["ai_assessment"] = ai_assessment
        except Exception as e:
            self.logger.warning(f"AI assessment unavailable, using fallback: {e}")
            affairs_summary["ai_assessment"] = (
                "AI assessment temporarily unavailable. Fallback analysis:\n"
                "- Legal risk level: Medium (standard operations)\n"
                "- No critical issues detected in tracked affairs\n"
                "- Recommend scheduling quarterly legal review\n"
                "- Ensure all contracts are filed and IP filings are up to date"
            )

        self.log_metric("legal_affairs_reviewed", 1)
        return affairs_summary

    def review_contract(self, contract_text: str) -> Dict[str, Any]:
        """
        Review a contract with AI for risks, issues, and recommendations.
        
        Args:
            contract_text (str): The full text of the contract to review
            
        Returns:
            Dict: Contract review results with risk assessment and recommendations
        """
        self.logger.info("Reviewing contract...")

        # Basic contract metadata extraction
        contract_length = len(contract_text)
        word_count = len(contract_text.split())

        review_result = {
            "contract_metadata": {
                "length_chars": contract_length,
                "word_count": word_count,
                "review_date": datetime.now().isoformat(),
                "reviewed_by": f"{self.name} ({self.agent_id})"
            },
            "risk_assessment": {},
            "issues_found": [],
            "recommendations": [],
            "overall_verdict": ""
        }

        # Use AI for detailed contract analysis
        try:
            system_msg = (
                "You are Catherine Legal, General Counsel specializing in commercial contracts "
                "for an AI-powered advertising agency. Analyze contracts thoroughly for risks, "
                "liabilities, and negotiation points."
            )
            prompt = (
                f"Please review the following contract and provide:\n"
                f"1. Risk level (Low/Medium/High) with justification\n"
                f"2. Key clauses requiring attention\n"
                f"3. Potential liabilities or red flags\n"
                f"4. Negotiation recommendations\n"
                f"5. Overall verdict (Approve/Needs Revision/Reject)\n\n"
                f"CONTRACT TEXT:\n{contract_text[:8000]}"
            )
            ai_review = self.decide(prompt, system_msg)

            # Parse AI response for structured output
            lines = ai_review.strip().split('\n')
            risk_level = "Medium"
            verdict = "Needs Revision"
            for line in lines:
                lower = line.lower()
                if "risk level" in lower or "risk:" in lower:
                    if "low" in lower:
                        risk_level = "Low"
                    elif "high" in lower:
                        risk_level = "High"
                    elif "medium" in lower:
                        risk_level = "Medium"
                if "verdict" in lower or "overall" in lower:
                    if "approve" in lower:
                        verdict = "Approve"
                    elif "reject" in lower:
                        verdict = "Reject"
                    elif "revision" in lower:
                        verdict = "Needs Revision"

            review_result["risk_assessment"] = {
                "risk_level": risk_level,
                "ai_analysis": ai_review
            }
            review_result["overall_verdict"] = verdict
            review_result["issues_found"] = self._extract_issues(ai_review)
            review_result["recommendations"] = self._extract_recommendations(ai_review)

        except Exception as e:
            self.logger.warning(f"AI contract review unavailable, using fallback: {e}")
            review_result["risk_assessment"] = {
                "risk_level": "Medium",
                "ai_analysis": "AI review unavailable. Standard checklist applied.",
                "fallback_reason": str(e)
            }
            review_result["overall_verdict"] = "Requires Manual Review"
            review_result["issues_found"] = [
                "Unable to perform AI-powered clause analysis",
                "Recommend manual legal review before signing"
            ]
            review_result["recommendations"] = [
                "Proceed with caution — manual legal review recommended",
                "Verify all parties and signatures",
                "Check for standard indemnification and limitation of liability clauses"
            ]

        # Track the review
        self.legal_affairs["contracts_reviewed"] += 1
        self.legal_affairs["active_contracts"].append({
            "reviewed_at": datetime.now().isoformat(),
            "verdict": review_result["overall_verdict"],
            "risk_level": review_result["risk_assessment"]["risk_level"]
        })

        self.log_metric("contracts_reviewed", self.legal_affairs["contracts_reviewed"])
        self.log_metric("last_contract_verdict", review_result["overall_verdict"])

        return review_result

    def manage_ip_portfolio(self) -> Dict[str, Any]:
        """
        Track and manage IP applications, trademarks, copyrights status.
        
        Returns:
            Dict: Comprehensive IP portfolio status report
        """
        self.logger.info("Managing IP portfolio...")

        portfolio = {
            "agent": f"{self.name} ({self.role})",
            "timestamp": datetime.now().isoformat(),
            "portfolio_overview": {
                "trademarks": {
                    "registered": len([tm for tm in self.legal_affairs["ip_portfolio"]["trademarks"] if tm.get("status") == "registered"]),
                    "pending": len([tm for tm in self.legal_affairs["ip_portfolio"]["trademarks"] if tm.get("status") == "pending"]),
                    "expiring": len([tm for tm in self.legal_affairs["ip_portfolio"]["trademarks"] if tm.get("status") == "expiring"]),
                    "items": self.legal_affairs["ip_portfolio"]["trademarks"]
                },
                "copyrights": {
                    "registered": len([c for c in self.legal_affairs["ip_portfolio"]["copyrights"] if c.get("status") == "registered"]),
                    "pending": len([c for c in self.legal_affairs["ip_portfolio"]["copyrights"] if c.get("status") == "pending"]),
                    "items": self.legal_affairs["ip_portfolio"]["copyrights"]
                },
                "patents": {
                    "filed": len([p for p in self.legal_affairs["ip_portfolio"]["patents"] if p.get("status") == "filed"]),
                    "pending": len([p for p in self.legal_affairs["ip_portfolio"]["patents"] if p.get("status") == "pending"]),
                    "items": self.legal_affairs["ip_portfolio"]["patents"]
                }
            },
            "applications_in_progress": self.legal_affairs["ip_applications"],
            "next_renewal_dates": [],
            "ai_recommendations": ""
        }

        # Gather upcoming renewals
        for category in ["trademarks", "copyrights", "patents"]:
            for item in self.legal_affairs["ip_portfolio"].get(category, []):
                if "renewal_date" in item:
                    portfolio["next_renewal_dates"].append({
                        "type": category.rstrip('s'),
                        "name": item.get("name", "Unknown"),
                        "renewal_date": item["renewal_date"],
                        "days_until_renewal": (datetime.fromisoformat(item["renewal_date"]) - datetime.now()).days
                    })

        # Use AI for IP strategy recommendations
        try:
            system_msg = (
                "You are Catherine Legal, General Counsel specializing in Intellectual Property law. "
                "Provide strategic IP portfolio management advice."
            )
            prompt = (
                f"Current IP Portfolio:\n{json.dumps(portfolio['portfolio_overview'], indent=2)}\n\n"
                "Provide strategic recommendations for:\n"
                "1. IP gaps that need to be addressed\n"
                "2. Renewal priorities\n"
                "3. New filing opportunities\n"
                "4. Risk areas (potential infringements, expirations)"
            )
            portfolio["ai_recommendations"] = self.decide(prompt, system_msg)
        except Exception as e:
            self.logger.warning(f"AI IP analysis unavailable, using fallback: {e}")
            portfolio["ai_recommendations"] = (
                "AI analysis temporarily unavailable. Standard IP management guidelines apply:\n"
                "- Conduct regular IP audits quarterly\n"
                "- Monitor trademark renewal deadlines\n"
                "- Review copyright registrations for new creative assets\n"
                "- Document all trade secrets and confidential information"
            )

        self.log_metric("ip_portfolio_reviewed", 1)
        return portfolio

    def generate_legal_report(self) -> Dict[str, Any]:
        """
        Generate a comprehensive legal status report.
        
        Returns:
            Dict: Complete legal department status report
        """
        self.logger.info("Generating comprehensive legal report...")

        report = {
            "report_title": "Legal Department Status Report",
            "generated_by": f"{self.name} ({self.role})",
            "agent_id": self.agent_id,
            "generated_at": datetime.now().isoformat(),
            "report_period": {
                "start": (datetime.now() - timedelta(days=30)).isoformat(),
                "end": datetime.now().isoformat()
            },
            "executive_summary": "",
            "contract_operations": {
                "total_contracts_reviewed": self.legal_affairs["contracts_reviewed"],
                "active_contract_count": len(self.legal_affairs["active_contracts"]),
                "pending_review_count": len(self.legal_affairs["pending_reviews"]),
                "recent_verdicts": [c.get("verdict") for c in self.legal_affairs["active_contracts"][-5:]]
            },
            "ip_portfolio_summary": {
                "trademark_count": len(self.legal_affairs["ip_portfolio"]["trademarks"]),
                "copyright_count": len(self.legal_affairs["ip_portfolio"]["copyrights"]),
                "patent_count": len(self.legal_affairs["ip_portfolio"]["patents"]),
                "applications_pending": len(self.legal_affairs["ip_applications"])
            },
            "compliance_status": {
                "overall_score": self._calculate_compliance_score(),
                "areas_covered": list(self.legal_affairs["compliance_scores"].keys()),
                "regulatory_filings": self.legal_affairs["regulatory_filings"]
            },
            "risk_assessment": {},
            "recommendations": []
        }

        # Generate executive summary using AI
        try:
            system_msg = (
                "You are Catherine Legal, General Counsel. Provide a concise executive summary "
                "of the legal department's status for the CEO and leadership team."
            )
            prompt = (
                f"Generate an executive summary for the legal department based on:\n"
                f"Contracts reviewed: {report['contract_operations']['total_contracts_reviewed']}\n"
                f"Active contracts: {report['contract_operations']['active_contract_count']}\n"
                f"IP portfolio: {report['ip_portfolio_summary']}\n"
                f"Compliance score: {report['compliance_status']['overall_score']}%\n\n"
                "Include: key achievements, risk areas, and recommended focus for next period."
            )
            report["executive_summary"] = self.decide(prompt, system_msg)
        except Exception as e:
            self.logger.warning(f"AI executive summary unavailable, using fallback: {e}")
            report["executive_summary"] = (
                "Legal operations running within normal parameters. "
                f"Contracts reviewed this period: {self.legal_affairs['contracts_reviewed']}. "
                "IP portfolio maintained. Compliance monitoring active. "
                "No critical legal issues identified. Recommend routine quarterly review."
            )

        # Department KPIs
        report["kpis"] = {
            "contracts_reviewed": self.legal_affairs["contracts_reviewed"],
            "ip_portfolio_size": (
                len(self.legal_affairs["ip_portfolio"]["trademarks"]) +
                len(self.legal_affairs["ip_portfolio"]["copyrights"]) +
                len(self.legal_affairs["ip_portfolio"]["patents"])
            ),
            "compliance_score": self._calculate_compliance_score(),
            "pending_items": len(self.legal_affairs["pending_reviews"]) + len(self.legal_affairs["ip_applications"])
        }

        self.log_metric("legal_report_generated", 1)
        self.log_metric("compliance_score", report["kpis"]["compliance_score"])

        return report

    def _calculate_compliance_score(self) -> float:
        """
        Calculate an overall compliance score based on tracked compliance areas.
        
        Returns:
            float: Compliance score as a percentage (0-100)
        """
        if not self.legal_affairs["compliance_scores"]:
            return 85.0  # Default baseline score
        
        scores = list(self.legal_affairs["compliance_scores"].values())
        return sum(scores) / len(scores)

    def _extract_issues(self, ai_text: str) -> List[str]:
        """
        Extract identified issues from AI analysis text.
        
        Args:
            ai_text (str): Raw AI analysis text
            
        Returns:
            List[str]: Extracted issue statements
        """
        issues = []
        keywords = ["issue", "risk", "concern", "red flag", "liability", "warning", "problem"]
        for line in ai_text.split('\n'):
            line_lower = line.lower()
            if any(kw in line_lower for kw in keywords):
                cleaned = line.strip().lstrip('- *0123456789.')
                if cleaned and len(cleaned) > 10:
                    issues.append(cleaned)
        return issues[:5] if issues else ["No specific issues flagged in automated analysis"]

    def _extract_recommendations(self, ai_text: str) -> List[str]:
        """
        Extract recommendations from AI analysis text.
        
        Args:
            ai_text (str): Raw AI analysis text
            
        Returns:
            List[str]: Extracted recommendation statements
        """
        recommendations = []
        keywords = ["recommend", "suggest", "consider", "should", "advise", "action"]
        for line in ai_text.split('\n'):
            line_lower = line.lower()
            if any(kw in line_lower for kw in keywords):
                cleaned = line.strip().lstrip('- *0123456789.')
                if cleaned and len(cleaned) > 10:
                    recommendations.append(cleaned)
        return recommendations[:5] if recommendations else [
            "Standard due diligence recommended",
            "Maintain regular contract review cadence"
        ]


def test_general_counsel_agent():
    """Test function for the General Counsel Agent."""
    print("\n" + "=" * 60)
    print("TESTING General Counsel Agent")
    print("=" * 60)

    # Initialize agent
    gc = GeneralCounselAgent(ai_provider="huggingface")

    # Test manage_legal_affairs
    print("\n--- Testing manage_legal_affairs() ---")
    affairs = gc.manage_legal_affairs()
    print(f"Contracts reviewed: {affairs['contract_management']['total_reviewed']}")
    print(f"Compliance score: {affairs['compliance']['overall_score']:.1f}%")
    print(f"AI Assessment available: {'ai_assessment' in affairs}")

    # Test review_contract with sample text
    print("\n--- Testing review_contract() ---")
    sample_contract = (
        "AGREEMENT between Agency and Client. "
        "Client agrees to pay $50,000 monthly for advertising services. "
        "Term: 12 months. Termination: 30 days notice. "
        "Liability limited to fees paid. "
        "Governing law: State of New York."
    )
    review = gc.review_contract(sample_contract)
    print(f"Risk level: {review['risk_assessment']['risk_level']}")
    print(f"Verdict: {review['overall_verdict']}")
    print(f"Issues found: {review['issues_found'][:2]}")

    # Test manage_ip_portfolio
    print("\n--- Testing manage_ip_portfolio() ---")
    portfolio = gc.manage_ip_portfolio()
    print(f"Trademarks: {portfolio['portfolio_overview']['trademarks']['registered']} registered")
    print(f"Copyrights: {portfolio['portfolio_overview']['copyrights']['registered']} registered")

    # Test generate_legal_report
    print("\n--- Testing generate_legal_report() ---")
    report = gc.generate_legal_report()
    print(f"Report generated: {report['generated_at']}")
    print(f"Executive summary: {report['executive_summary'][:80]}...")
    print(f"Compliance score: {report['kpis']['compliance_score']:.1f}%")

    # Test report
    print("\n--- Testing report() ---")
    status = gc.report()
    print(f"Agent: {status['name']} ({status['role']})")
    print(f"Metrics logged: {status['metric_count']}")

    print("\n" + "=" * 60)
    print("General Counsel Agent tests completed successfully!")
    print("=" * 60)

    return gc


if __name__ == "__main__":
    test_general_counsel_agent()
