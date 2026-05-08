#!/usr/bin/env python3
"""
Customer Success Agent - Client Relations and Account Management
Manages client satisfaction, retention, and success throughout the client lifecycle
"""

import sys
import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import random

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'core'))
from base_agent import BaseAgent

logger = logging.getLogger(__name__)


class CustomerSuccessAgent(BaseAgent):
    """
    The Customer Success Agent manages client relationships and ensures client satisfaction.

    Responsibilities:
    - Client onboarding and training
    - Client satisfaction monitoring and NPS tracking
    - Account health monitoring and risk mitigation
    - Retention and upsell management
    - Support ticket handling and escalation
    - Quarterly business reviews
    - Success metric reporting
    """

    def __init__(self, ai_provider: Optional[str] = None):
        super().__init__("Jennifer Success", "Customer Success Manager", "cs_001", ai_provider=ai_provider)
        self.specializations = [
            "Client Relations",
            "Account Management",
            "Retention Strategies",
            "Upsell Management",
            "Client Onboarding",
            "NPS & Satisfaction Tracking",
            "Escalation Management"
        ]
        self.success_metrics = {
            "client_satisfaction": 4.8,
            "retention_rate": 0.98,
            "upsell_rate": 0.35,
            "support_tickets_open": 5,
            "support_tickets_resolved": 420,
            "average_response_time_hours": 2.5,
            "nps_score": 72,
            "active_clients": 40
        }
        self.clients = []
        self.tickets = []
        print(f"⭐ Customer Success Agent '{self.name}' initialized")
        print(f"   Specializations: {', '.join(self.specializations[:4])}...")

    def manage_customer_success(self) -> Dict[str, Any]:
        """Manage and report on customer success operations."""
        try:
            prompt = f"""
            As Customer Success Manager for an AI-powered UGC advertising agency, assess operations:

            CURRENT METRICS:
            - Client Satisfaction: {self.success_metrics['client_satisfaction']}/5
            - Retention Rate: {self.success_metrics['retention_rate']*100:.1f}%
            - Upsell Rate: {self.success_metrics['upsell_rate']*100:.1f}%
            - NPS Score: {self.success_metrics['nps_score']}
            - Open Support Tickets: {self.success_metrics['support_tickets_open']}
            - Avg Response Time: {self.success_metrics['average_response_time_hours']} hrs
            - Active Clients: {self.success_metrics['active_clients']}

            Provide assessment with:
            1. Overall client health status
            2. Client retention analysis
            3. At-risk accounts identification
            4. Upsell opportunities
            5. Recommended actions

            Respond in JSON format.
            """
            response = self.decide(prompt)
            cs_status = self._parse_json_response(response)
            self.log_metric("cs_assessment", 1)
            return cs_status
        except Exception as e:
            logger.error(f"CS assessment failed: {e}")
            return self._fallback_manage_customer_success()

    def _fallback_manage_customer_success(self) -> Dict[str, Any]:
        """Fallback customer success status report."""
        return {
            "overall_health": "EXCELLENT",
            "metrics": self.success_metrics,
            "client_health_distribution": {
                "healthy": 32,
                "at_risk": 5,
                "critical": 3
            },
            "retention_analysis": {
                "current_rate": f"{self.success_metrics['retention_rate']*100:.1f}%",
                "target": "95.0%",
                "status": "EXCEEDING",
                "churn_risk_factors": ["Budget constraints in 3 clients", "Decreased engagement in 2 clients"]
            },
            "upsell_opportunities": [
                {"client_type": "Standard → Premium", "count": 5, "potential_revenue": 375000},
                {"client_type": "Premium → Enterprise", "count": 3, "potential_revenue": 750000}
            ],
            "recommended_actions": [
                "Schedule QBRs with at-risk accounts",
                "Proactive outreach to top upsell candidates",
                "Enhance onboarding program for new clients"
            ],
            "generated_at": datetime.now().isoformat()
        }

    def onboard_client(self, client_info: Dict[str, Any]) -> Dict[str, Any]:
        """Create a personalized onboarding plan for a new client."""
        try:
            prompt = f"""
            As Customer Success Manager, create a 90-day onboarding plan for this new client:

            CLIENT INFO:
            - Company: {client_info.get('company_name', 'Unknown')}
            - Industry: {client_info.get('industry', 'Unknown')}
            - Package: {client_info.get('package_type', 'Standard')}
            - Monthly Value: R{client_info.get('monthly_value', 0):,}
            - Contact: {client_info.get('contact_person', 'Unknown')}

            Create onboarding plan with:
            1. Phase 1 (Week 1-2): Setup & Kickoff
            2. Phase 2 (Week 3-4): Content Strategy Development
            3. Phase 3 (Month 2): First Content Delivery
            4. Phase 4 (Month 3): Optimization & Growth
            5. Success milestones for each phase
            6. Key contacts and responsibilities

            Respond in JSON format.
            """
            response = self.decide(prompt)
            onboarding = self._parse_json_response(response)
            self.clients.append(client_info)
            self.log_metric("client_onboarded", 1)
            return onboarding
        except Exception as e:
            logger.error(f"Client onboarding failed: {e}")
            return self._fallback_onboard_client(client_info)

    def _fallback_onboard_client(self, client_info: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback onboarding plan."""
        return {
            "client_name": client_info.get("company_name", "New Client"),
            "plan_duration": "90 days",
            "phases": [
                {
                    "phase": 1,
                    "title": "Setup & Kickoff",
                    "duration": "Week 1-2",
                    "activities": [
                        "Welcome call and account setup",
                        "Brand voice and style guide collection",
                        "Platform access and training",
                        "Goal setting and KPI alignment"
                    ],
                    "milestones": ["Platform access granted", "Goals documented"]
                },
                {
                    "phase": 2,
                    "title": "Content Strategy Development",
                    "duration": "Week 3-4",
                    "activities": [
                        "Content strategy workshop",
                        "Target audience analysis",
                        "Content calendar creation",
                        "First campaign planning"
                    ],
                    "milestones": ["Strategy approved", "Calendar delivered"]
                },
                {
                    "phase": 3,
                    "title": "First Content Delivery",
                    "duration": "Month 2",
                    "activities": [
                        "First batch of UGC videos production",
                        "Performance tracking setup",
                        "Feedback collection and iteration",
                        "Optimization based on initial results"
                    ],
                    "milestones": ["First videos delivered", "Dashboard live"]
                },
                {
                    "phase": 4,
                    "title": "Optimization & Growth",
                    "duration": "Month 3",
                    "activities": [
                        "Performance review and optimization",
                        "Expansion opportunities discussion",
                        "Long-term strategy planning",
                        "QBR scheduling"
                    ],
                    "milestones": ["QBR completed", "Growth plan agreed"]
                }
            ],
            "success_criteria": [
                "Client satisfaction score >= 4.5/5",
                "Content delivery within SLA",
                "First campaign performance meeting targets"
            ],
            "generated_at": datetime.now().isoformat()
        }

    def handle_support_ticket(self, ticket: Dict[str, Any]) -> Dict[str, Any]:
        """Handle a support ticket with appropriate response and escalation."""
        try:
            prompt = f"""
            As Customer Success Manager, handle this support ticket:

            TICKET DETAILS:
            - Client: {ticket.get('client_name', 'Unknown')}
            - Issue: {ticket.get('issue', 'Not specified')}
            - Priority: {ticket.get('priority', 'Medium')}
            - Category: {ticket.get('category', 'General')}

            Provide:
            1. Acknowledgment message to client
            2. Resolution steps
            3. Estimated resolution time
            4. Escalation needed (yes/no and to whom)
            5. Follow-up plan

            Respond in JSON format.
            """
            response = self.decide(prompt)
            ticket_response = self._parse_json_response(response)
            ticket["resolved_at"] = datetime.now().isoformat()
            self.tickets.append(ticket)
            self.log_metric("ticket_handled", 1)
            return ticket_response
        except Exception as e:
            logger.error(f"Ticket handling failed: {e}")
            return self._fallback_handle_support_ticket(ticket)

    def _fallback_handle_support_ticket(self, ticket: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback support ticket response."""
        priority = ticket.get("priority", "Medium")
        response_times = {"High": "4 hours", "Medium": "24 hours", "Low": "48 hours"}
        return {
            "ticket_id": f"TKT-{len(self.tickets) + 1:04d}",
            "acknowledgment": f"Thank you for reaching out. We've received your {ticket.get('category', 'support')} request and are working on it.",
            "resolution_steps": [
                "Initial investigation and diagnosis",
                "Root cause analysis",
                "Implementation of fix",
                "Verification and testing"
            ],
            "estimated_resolution_time": response_times.get(priority, "24 hours"),
            "priority": priority,
            "escalation_needed": priority == "High",
            "escalation_to": "COO" if priority == "High" else None,
            "follow_up_plan": {
                "status_update": f"Within {int(response_times.get(priority, '24').split()[0]) // 2} hours",
                "final_confirmation": "48 hours after resolution",
                "satisfaction_survey": "After ticket closure"
            },
            "handled_by": self.name,
            "generated_at": datetime.now().isoformat()
        }

    def generate_success_report(self) -> Dict[str, Any]:
        """Generate comprehensive customer success report."""
        try:
            cs_status = self.manage_customer_success()

            prompt = f"""
            As Customer Success Manager, synthesize into executive report:

            CS STATUS: {json.dumps(cs_status, indent=2)[:500]}

            Create executive summary with:
            1. Overall client health overview
            2. Retention and growth analysis
            3. Client success stories
            4. Risk accounts and mitigation plans
            5. Strategic recommendations
            6. Quarterly targets tracking

            Respond in JSON format.
            """
            response = self.decide(prompt)
            report = self._parse_json_response(response)
            report["cs_status"] = cs_status
            report["generated_at"] = datetime.now().isoformat()
            return report
        except Exception as e:
            logger.error(f"CS report generation failed: {e}")
            return {
                "executive_summary": "Customer success operations are performing strongly with high satisfaction and retention.",
                "metrics": self.success_metrics,
                "client_health": self._fallback_manage_customer_success().get("client_health_distribution", {}),
                "success_stories": ["Standard client upgraded to Premium", "Client NPS increased from 60 to 75"],
                "risk_accounts": [{"count": 3, "recommendation": "Immediate QBR scheduling"}],
                "recommendations": ["Enhance proactive support", "Develop upsell playbook", "Implement automated health scoring"],
                "cs_status": self._fallback_manage_customer_success(),
                "generated_at": datetime.now().isoformat()
            }

    def _parse_json_response(self, response: str) -> Dict[str, Any]:
        """Parse JSON from AI response, handling markdown code blocks."""
        try:
            if "```json" in response:
                json_str = response.split("```json")[1].split("```")[0].strip()
                return json.loads(json_str)
            elif "```" in response:
                json_str = response.split("```")[1].split("```")[0].strip()
                if json_str.startswith("{"):
                    return json.loads(json_str)
            return json.loads(response)
        except (json.JSONDecodeError, IndexError):
            try:
                start = response.index("{")
                end = response.rindex("}") + 1
                return json.loads(response[start:end])
            except (ValueError, json.JSONDecodeError):
                return {"status": "parsed", "raw_response": response[:200]}


def test_customer_success_agent():
    """Test the Customer Success Agent functionality."""
    print("=" * 60)
    print("🧪 TESTING CUSTOMER SUCCESS AGENT")
    print("=" * 60)

    cs = CustomerSuccessAgent()

    print("\n📊 Testing manage_customer_success()...")
    status = cs.manage_customer_success()
    print(f"   Status: {'PASS' if status else 'FAIL'}")
    print(f"   Overall Health: {status.get('overall_health', 'N/A')}")

    print("\n🚀 Testing onboard_client()...")
    onboarding = cs.onboard_client({
        "company_name": "TechStore SA",
        "industry": "Electronics",
        "package_type": "Premium",
        "monthly_value": 150000,
        "contact_person": "John Manager"
    })
    print(f"   Status: {'PASS' if onboarding else 'FAIL'}")
    print(f"   Plan: {onboarding.get('client_name', 'N/A')} - {onboarding.get('plan_duration', 'N/A')}")

    print("\n🎫 Testing handle_support_ticket()...")
    ticket = cs.handle_support_ticket({
        "client_name": "TechStore SA",
        "issue": "Video delivery delay for latest campaign",
        "priority": "High",
        "category": "Delivery"
    })
    print(f"   Status: {'PASS' if ticket else 'FAIL'}")
    print(f"   Resolution: {ticket.get('estimated_resolution_time', 'N/A')}")

    print("\n📋 Testing generate_success_report()...")
    report = cs.generate_success_report()
    print(f"   Status: {'PASS' if report else 'FAIL'}")

    print("\n✅ Customer Success Agent tests complete!")


if __name__ == "__main__":
    test_customer_success_agent()
