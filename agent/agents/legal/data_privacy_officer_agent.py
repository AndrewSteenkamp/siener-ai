#!/usr/bin/env python3
"""
Data Privacy Officer Agent - Emma Privacy
POPIA, GDPR, Data Governance, Privacy Audits, Data Breach Response
SA-specific: Includes POPIA (South Africa's Protection of Personal Information Act) compliance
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


class DataPrivacyOfficerAgent(BaseAgent):
    """
    Data Privacy Officer Agent ensuring compliance with global privacy regulations.
    
    Specializations:
    - POPIA: South Africa's Protection of Personal Information Act compliance
    - GDPR: General Data Protection Regulation (EU) compliance
    - Data Governance: Data classification, retention policies, access controls
    - Privacy Audits: Departmental privacy assessments
    - Data Breach Response: Incident management and breach notification
    """

    # POPIA compliance conditions (Section 8-25 of POPIA)
    POPIA_CONDITIONS = [
        "Accountability",
        "Processing Limitation",
        "Purpose Specification",
        "Further Processing Limitation",
        "Information Quality",
        "Openness",
        "Security Safeguards",
        "Data Subject Participation"
    ]

    # GDPR core principles
    GDPR_PRINCIPLES = [
        "Lawfulness Fairness Transparency",
        "Purpose Limitation",
        "Data Minimisation",
        "Accuracy",
        "Storage Limitation",
        "Integrity Confidentiality",
        "Accountability"
    ]

    def __init__(self, ai_provider: str = None):
        """
        Initialize the Data Privacy Officer Agent with AI capabilities.
        
        Args:
            ai_provider (str): Preferred AI provider for privacy analysis
        """
        super().__init__(
            name="Emma Privacy",
            role="Data Privacy Officer",
            agent_id="dpo_001",
            ai_provider=ai_provider,
            config={
                'decision_threshold': 0.8,
                'budget_authority': 15000
            }
        )

        # Privacy specializations
        self.specializations = [
            "POPIA",
            "GDPR",
            "Data Governance",
            "Privacy Audits",
            "Data Breach Response"
        ]

        # Compliance tracking
        self.compliance_status = {
            "popia": {
                "compliant": False,
                "last_assessment": None,
                "conditions_met": [],
                "conditions_pending": list(self.POPIA_CONDITIONS),
                "registration_number": None
            },
            "gdpr": {
                "compliant": False,
                "last_assessment": None,
                "principles_met": [],
                "principles_pending": list(self.GDPR_PRINCIPLES),
                "dpo_appointed": True
            }
        }

        # Data breach tracking
        self.data_breaches = []
        self.privacy_requests = []
        self.audit_history = []
        self.data_inventory = {}

        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(f"DPO-{self.agent_id}")

        print(f"🛡️  Data Privacy Officer Agent '{self.name}' initialized")
        print(f"   Role: {self.role}")
        print(f"   Agent ID: {self.agent_id}")
        print(f"   AI Provider: {self.ai.provider}")
        print(f"   Specializations: {', '.join(self.specializations)}")
        print(f"   Frameworks: POPIA (SA), GDPR (EU)")

    def ensure_privacy_compliance(self) -> Dict[str, Any]:
        """
        Check compliance with POPIA and GDPR, track data breaches and privacy requests.
        
        Returns:
            Dict: Comprehensive compliance status overview
        """
        self.logger.info("Checking privacy compliance status...")

        compliance_report = {
            "agent": f"{self.name} ({self.role})",
            "timestamp": datetime.now().isoformat(),
            "popia_status": {
                "compliant": self.compliance_status["popia"]["compliant"],
                "last_assessment": self.compliance_status["popia"]["last_assessment"],
                "conditions_met": len(self.compliance_status["popia"]["conditions_met"]),
                "conditions_pending": len(self.compliance_status["popia"]["conditions_pending"]),
                "total_conditions": len(self.POPIA_CONDITIONS),
                "conditions_detail": {
                    "met": self.compliance_status["popia"]["conditions_met"],
                    "pending": self.compliance_status["popia"]["conditions_pending"]
                },
                "registration_number": self.compliance_status["popia"]["registration_number"]
            },
            "gdpr_status": {
                "compliant": self.compliance_status["gdpr"]["compliant"],
                "last_assessment": self.compliance_status["gdpr"]["last_assessment"],
                "principles_met": len(self.compliance_status["gdpr"]["principles_met"]),
                "principles_pending": len(self.compliance_status["gdpr"]["principles_pending"]),
                "total_principles": len(self.GDPR_PRINCIPLES),
                "principles_detail": {
                    "met": self.compliance_status["gdpr"]["principles_met"],
                    "pending": self.compliance_status["gdpr"]["principles_pending"]
                },
                "dpo_appointed": self.compliance_status["gdpr"]["dpo_appointed"]
            },
            "data_breaches": {
                "total_recorded": len(self.data_breaches),
                "active_incidents": len([b for b in self.data_breaches if b.get("status") == "active"]),
                "resolved": len([b for b in self.data_breaches if b.get("status") == "resolved"]),
                "recent_breaches": self.data_breaches[-5:] if self.data_breaches else []
            },
            "privacy_requests": {
                "total_received": len(self.privacy_requests),
                "pending": len([r for r in self.privacy_requests if r.get("status") == "pending"]),
                "fulfilled": len([r for r in self.privacy_requests if r.get("status") == "fulfilled"])
            },
            "overall_compliance_score": self._calculate_compliance_score()
        }

        # Use AI for compliance assessment
        try:
            system_msg = (
                "You are Emma Privacy, Data Privacy Officer specializing in POPIA and GDPR compliance. "
                "Provide a privacy compliance assessment for the organization."
            )
            prompt = (
                f"Current compliance status:\n{json.dumps(compliance_report, indent=2)}\n\n"
                "Provide a compliance assessment covering:\n"
                "1. Overall privacy posture (Strong/Moderate/Weak)\n"
                "2. POPIA compliance gaps and remediation steps\n"
                "3. GDPR compliance gaps and remediation steps\n"
                "4. Priority actions for the next 30 days\n"
                "5. Any regulatory risks requiring immediate attention"
            )
            compliance_report["ai_assessment"] = self.decide(prompt, system_msg)
        except Exception as e:
            self.logger.warning(f"AI compliance assessment unavailable, using fallback: {e}")
            compliance_status = "Moderate"
            if (compliance_report["popia_status"]["conditions_met"] >= 6 and
                    compliance_report["gdpr_status"]["principles_met"] >= 5):
                compliance_status = "Strong"
            elif (compliance_report["popia_status"]["conditions_met"] < 3 or
                  compliance_report["gdpr_status"]["principles_met"] < 3):
                compliance_status = "Weak"

            compliance_report["ai_assessment"] = (
                f"AI assessment temporarily unavailable. Fallback analysis:\n"
                f"- Overall privacy posture: {compliance_status}\n"
                f"- POPIA: {compliance_report['popia_status']['conditions_met']}/{compliance_report['popia_status']['total_conditions']} conditions met\n"
                f"- GDPR: {compliance_report['gdpr_status']['principles_met']}/{compliance_report['gdpr_status']['total_principles']} principles met\n"
                f"- Recommend scheduling comprehensive privacy audit\n"
                f"- Ensure data processing register is maintained and up to date"
            )

        self.log_metric("compliance_checked", 1)
        return compliance_report

    def conduct_privacy_audit(self, department: str) -> Dict[str, Any]:
        """
        Conduct a privacy audit of a specific department.
        
        Args:
            department (str): Name of the department to audit
            
        Returns:
            Dict: Audit findings with AI-driven analysis
        """
        self.logger.info(f"Conducting privacy audit of {department}...")

        audit_result = {
            "audit_id": f"AUDIT-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
            "department": department,
            "audit_date": datetime.now().isoformat(),
            "auditor": f"{self.name} ({self.agent_id})",
            "scope": {
                "data_processing_activities": [],
                "data_retention_practices": [],
                "access_controls": [],
                "consent_mechanisms": [],
                "vendor_data_sharing": [],
                "employee_training": []
            },
            "findings": [],
            "risk_level": "Medium",
            "recommendations": [],
            "compliance_score": 0.0,
            "ai_audit_report": ""
        }

        # Use AI for audit analysis
        try:
            system_msg = (
                f"You are Emma Privacy, Data Privacy Officer. Conduct a thorough privacy audit "
                f"of the {department} department. Assess compliance with POPIA and GDPR requirements."
            )
            prompt = (
                f"Conduct a privacy audit for the '{department}' department. "
                f"Assess the following areas and provide detailed findings:\n\n"
                f"1. Data processing activities - what personal data is being processed?\n"
                f"2. Data retention practices - how long is data kept?\n"
                f"3. Access controls - who has access to personal data?\n"
                f"4. Consent mechanisms - how is consent obtained and recorded?\n"
                f"5. Vendor data sharing - is data shared with third parties?\n"
                f"6. Employee training - are staff trained on privacy practices?\n\n"
                f"For each area, provide:\n"
                f"- Status (Compliant/Needs Improvement/Non-Compliant)\n"
                f"- Specific findings\n"
                f"- Recommended remediation actions\n\n"
                f"Also provide:\n"
                f"- Overall risk level (Low/Medium/High/Critical)\n"
                f"- POPIA compliance score (0-100)\n"
                f"- GDPR compliance score (0-100)\n"
                f"- Top 3 priority actions"
            )
            ai_report = self.decide(prompt, system_msg)
            audit_result["ai_audit_report"] = ai_report

            # Parse basic info from AI response
            lines = ai_report.strip().split('\n')
            for line in lines:
                lower = line.lower()
                if "risk level" in lower or "overall risk" in lower:
                    if "low" in lower:
                        audit_result["risk_level"] = "Low"
                    elif "high" in lower:
                        audit_result["risk_level"] = "High"
                    elif "critical" in lower:
                        audit_result["risk_level"] = "Critical"

            audit_result["findings"] = self._extract_findings(ai_report)
            audit_result["recommendations"] = self._extract_recommendations(ai_report)

            # Estimate compliance score from AI text
            audit_result["compliance_score"] = self._estimate_score(ai_report)

        except Exception as e:
            self.logger.warning(f"AI audit unavailable, using fallback: {e}")
            audit_result["ai_audit_report"] = (
                f"AI-powered audit report temporarily unavailable for {department}. "
                "Standard audit checklist applied."
            )
            audit_result["findings"] = [
                f"Standard audit checklist applied for {department}",
                "Unable to perform AI-driven deep analysis",
                "Recommend manual follow-up for detailed assessment"
            ]
            audit_result["risk_level"] = "Medium"
            audit_result["compliance_score"] = 70.0
            audit_result["recommendations"] = [
                f"Schedule a follow-up manual audit for {department}",
                "Review data processing register for completeness",
                "Ensure privacy training records are up to date",
                "Verify consent mechanisms are properly documented"
            ]

        # Record the audit
        self.audit_history.append(audit_result)
        self.log_metric("privacy_audit_conducted", 1)
        self.log_metric(f"audit_score_{department.lower().replace(' ', '_')}", audit_result["compliance_score"])

        return audit_result

    def manage_data_breach_response(self, incident: Dict[str, Any]) -> Dict[str, Any]:
        """
        Manage response to a data breach with AI-guided action plan.
        
        Args:
            incident (Dict): Incident details including:
                - type (str): Type of breach (e.g., "unauthorized_access", "data_leak")
                - description (str): Description of the incident
                - data_affected (str): Type of data compromised
                - affected_parties (int): Number of affected individuals
                - discovered_at (str): When the breach was discovered
                
        Returns:
            Dict: Breach response plan with AI-guided actions
        """
        self.logger.warning(f"Managing data breach response: {incident.get('type', 'Unknown')}")

        incident_id = f"BR-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        breach_record = {
            "incident_id": incident_id,
            "incident": incident,
            "status": "active",
            "reported_at": datetime.now().isoformat(),
            "response_plan": {},
            "notification_requirements": {
                "popia": self._get_popia_notification_requirements(incident),
                "gdpr": self._get_gdpr_notification_requirements(incident)
            },
            "timeline": [
                {"time": datetime.now().isoformat(), "action": "Incident reported to DPO"}
            ],
            "resolution": None
        }

        # Use AI for response plan
        try:
            system_msg = (
                "You are Emma Privacy, Data Privacy Officer. You are managing an active data breach incident. "
                "Provide a structured, legally compliant response plan following POPIA and GDPR breach notification requirements."
            )
            prompt = (
                f"DATA BREACH INCIDENT:\n{json.dumps(incident, indent=2)}\n\n"
                "Provide a comprehensive breach response plan including:\n\n"
                "1. IMMEDIATE ACTIONS (first 24 hours):\n"
                "   - Containment measures\n"
                "   - Investigation steps\n"
                "   - Internal escalation\n\n"
                "2. NOTIFICATION REQUIREMENTS:\n"
                "   - POPIA: Notify Information Regulator within 72 hours\n"
                "   - GDPR: Notify supervisory authority within 72 hours\n"
                "   - Data subjects: When high risk to rights and freedoms\n"
                "   - Content required in notifications\n\n"
                "3. REMEDIATION PLAN:\n"
                "   - Steps to prevent recurrence\n"
                "   - Security improvements\n"
                "   - Timeline for implementation\n\n"
                "4. COMMUNICATION STRATEGY:\n"
                "   - Internal communication\n"
                "   - External stakeholders\n"
                "   - Public relations if applicable\n\n"
                "5. RISK ASSESSMENT:\n"
                "   - Severity (Low/Medium/High/Critical)\n"
                "   - Potential impact on data subjects\n"
                "   - Regulatory risk and potential fines\n"
                "   - POPIA fine exposure (up to R10 million or imprisonment)\n"
                "   - GDPR fine exposure (up to 4% of annual turnover)"
            )
            breach_record["response_plan"]["ai_generated"] = self.decide(prompt, system_msg)
        except Exception as e:
            self.logger.warning(f"AI breach response unavailable, using fallback: {e}")
            breach_record["response_plan"]["ai_generated"] = (
                "AI response plan temporarily unavailable. Standard breach response protocol:\n\n"
                "1. IMMEDIATE ACTIONS (first 24 hours):\n"
                "   - Isolate affected systems immediately\n"
                "   - Preserve evidence for investigation\n"
                "   - Assemble incident response team\n"
                "   - Document all findings\n\n"
                "2. NOTIFICATION:\n"
                "   - POPIA: Notify Information Regulator within 72 hours\n"
                "   - GDPR: Notify lead supervisory authority within 72 hours\n"
                "   - Assess whether data subjects need individual notification\n\n"
                "3. REMEDIATION:\n"
                "   - Implement security patches\n"
                "   - Review and update access controls\n"
                "   - Enhance monitoring and detection\n\n"
                "4. DOCUMENTATION:\n"
                "   - Maintain detailed incident log\n"
                "   - Record all decisions and rationale\n"
                "   - Prepare post-incident report"
            )

        breach_record["response_plan"]["status"] = "initiated"
        breach_record["response_plan"]["initiated_at"] = datetime.now().isoformat()

        # Register the breach
        self.data_breaches.append(breach_record)
        self.log_metric("data_breach_reported", len(self.data_breaches))
        self.log_metric("breach_severity", incident.get("severity", "unknown"))

        return breach_record

    def generate_privacy_report(self) -> Dict[str, Any]:
        """
        Generate a full privacy compliance report.
        
        Returns:
            Dict: Comprehensive privacy department status report
        """
        self.logger.info("Generating comprehensive privacy report...")

        report = {
            "report_title": "Privacy Compliance Report",
            "generated_by": f"{self.name} ({self.role})",
            "agent_id": self.agent_id,
            "generated_at": datetime.now().isoformat(),
            "report_period": {
                "start": (datetime.now() - timedelta(days=90)).isoformat(),
                "end": datetime.now().isoformat()
            },
            "executive_summary": "",
            "regulatory_compliance": {
                "popia": {
                    "status": "Partially Compliant" if self.compliance_status["popia"]["compliant"] else "Non-Compliant",
                    "conditions_met": f"{len(self.compliance_status['popia']['conditions_met'])}/{len(self.POPIA_CONDITIONS)}",
                    "registration_required": self.compliance_status["popia"]["registration_number"] is None,
                    "last_assessment": self.compliance_status["popia"]["last_assessment"] or "Never"
                },
                "gdpr": {
                    "status": "Partially Compliant" if self.compliance_status["gdpr"]["compliant"] else "Non-Compliant",
                    "principles_met": f"{len(self.compliance_status['gdpr']['principles_met'])}/{len(self.GDPR_PRINCIPLES)}",
                    "dpo_appointed": self.compliance_status["gdpr"]["dpo_appointed"],
                    "last_assessment": self.compliance_status["gdpr"]["last_assessment"] or "Never"
                }
            },
            "data_breach_summary": {
                "total_incidents": len(self.data_breaches),
                "active_breaches": len([b for b in self.data_breaches if b.get("status") == "active"]),
                "resolved_breaches": len([b for b in self.data_breaches if b.get("status") == "resolved"]),
                "breaches_by_type": self._count_breaches_by_type(),
                "avg_response_time_hours": self._calculate_avg_response_time()
            },
            "audit_summary": {
                "total_audits_conducted": len(self.audit_history),
                "departments_audited": list(set(a.get("department") for a in self.audit_history)),
                "avg_compliance_score": sum(a.get("compliance_score", 0) for a in self.audit_history) / max(len(self.audit_history), 1)
            },
            "privacy_requests_summary": {
                "total": len(self.privacy_requests),
                "fulfilled": len([r for r in self.privacy_requests if r.get("status") == "fulfilled"]),
                "pending": len([r for r in self.privacy_requests if r.get("status") == "pending"]),
                "avg_fulfillment_days": 0
            },
            "overall_compliance_score": self._calculate_compliance_score(),
            "risk_indicators": [],
            "recommendations": []
        }

        # Generate executive summary using AI
        try:
            system_msg = (
                "You are Emma Privacy, Data Privacy Officer. Provide a concise executive summary "
                "of the privacy compliance status for the CEO and leadership team."
            )
            prompt = (
                f"Generate an executive summary for the privacy compliance report based on:\n"
                f"POPIA status: {report['regulatory_compliance']['popia']['status']}\n"
                f"GDPR status: {report['regulatory_compliance']['gdpr']['status']}\n"
                f"Data breaches: {report['data_breach_summary']['total_incidents']} total, "
                f"{report['data_breach_summary']['active_breaches']} active\n"
                f"Audits conducted: {report['audit_summary']['total_audits_conducted']}\n"
                f"Overall compliance score: {report['overall_compliance_score']:.1f}%\n\n"
                "Include: key achievements, compliance gaps, regulatory risks, and priority actions."
            )
            report["executive_summary"] = self.decide(prompt, system_msg)
        except Exception as e:
            self.logger.warning(f"AI executive summary unavailable, using fallback: {e}")
            report["executive_summary"] = (
                f"Privacy compliance status summary:\n"
                f"- POPIA compliance: {report['regulatory_compliance']['popia']['status']} "
                f"({report['regulatory_compliance']['popia']['conditions_met']} conditions met)\n"
                f"- GDPR compliance: {report['regulatory_compliance']['gdpr']['status']} "
                f"({report['regulatory_compliance']['gdpr']['principles_met']} principles met)\n"
                f"- Overall compliance score: {report['overall_compliance_score']:.1f}%\n"
                f"- Data breaches reported: {report['data_breach_summary']['total_incidents']}\n"
                f"- Privacy audits completed: {report['audit_summary']['total_audits_conducted']}\n"
                f"Recommend continued focus on achieving full POPIA compliance "
                f"and maintaining GDPR alignment."
            )

        # Risk indicators
        if not self.compliance_status["popia"]["compliant"]:
            report["risk_indicators"].append({
                "risk": "POPIA Non-Compliance",
                "severity": "High",
                "impact": "Regulatory fines up to R10 million and/or imprisonment"
            })
        if not self.compliance_status["gdpr"]["compliant"]:
            report["risk_indicators"].append({
                "risk": "GDPR Non-Compliance",
                "severity": "High",
                "impact": "Fines up to 4% of annual global turnover"
            })
        if len(self.data_breaches) > 0 and any(b.get("status") == "active" for b in self.data_breaches):
            report["risk_indicators"].append({
                "risk": "Active Data Breaches",
                "severity": "Critical",
                "impact": "Ongoing regulatory exposure and notification obligations"
            })

        # General recommendations
        report["recommendations"] = [
            "Achieve full POPIA compliance by addressing all 8 conditions",
            "Maintain GDPR alignment through ongoing assessments",
            "Conduct quarterly privacy audits across all departments",
            "Implement automated data breach detection and response",
            "Update privacy policies and consent mechanisms",
            "Enhance employee privacy training programs"
        ]

        # KPIs
        report["kpis"] = {
            "compliance_score": report["overall_compliance_score"],
            "audits_conducted": len(self.audit_history),
            "breaches_reported": len(self.data_breaches),
            "privacy_requests_fulfilled": len([r for r in self.privacy_requests if r.get("status") == "fulfilled"])
        }

        self.log_metric("privacy_report_generated", 1)
        self.log_metric("overall_compliance_score", report["overall_compliance_score"])

        return report

    def _calculate_compliance_score(self) -> float:
        """
        Calculate overall compliance score based on POPIA and GDPR compliance status.
        
        Returns:
            float: Compliance score as a percentage (0-100)
        """
        popia_met = len(self.compliance_status["popia"]["conditions_met"])
        popia_total = len(self.POPIA_CONDITIONS)
        gdpr_met = len(self.compliance_status["gdpr"]["principles_met"])
        gdpr_total = len(self.GDPR_PRINCIPLES)

        if popia_total == 0 and gdpr_total == 0:
            return 60.0  # Default baseline

        popia_score = (popia_met / popia_total) * 100 if popia_total > 0 else 0
        gdpr_score = (gdpr_met / gdpr_total) * 100 if gdpr_total > 0 else 0

        # Weighted: POPIA 50%, GDPR 50%
        return (popia_score * 0.5) + (gdpr_score * 0.5)

    def _get_popia_notification_requirements(self, incident: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get POPIA-specific breach notification requirements.
        
        Args:
            incident (Dict): Incident details
            
        Returns:
            Dict: POPIA notification requirements
        """
        return {
            "regulator": "Information Regulator (South Africa)",
            "notification_deadline_hours": 72,
            "requires_notification": True,
            "notification_content": [
                "Description of the breach",
                "Categories of personal data affected",
                "Number of data subjects affected",
                "Potential consequences",
                "Measures taken or proposed",
                "Identity and contact details of the DPO"
            ],
            "data_subject_notification": {
                "required": incident.get("severity", "medium") in ["high", "critical"],
                "content": [
                    "Description of the breach",
                    "Potential consequences",
                    "Measures taken to address the breach",
                    "Recommendations for data subjects"
                ],
                "method": "Direct communication where possible"
            },
            "penalties": {
                "max_fine": "R10 million",
                "imprisonment": "Up to 10 years for certain offences"
            }
        }

    def _get_gdpr_notification_requirements(self, incident: Dict[str, Any]) -> Dict[str, Any]:
        """
        Get GDPR-specific breach notification requirements.
        
        Args:
            incident (Dict): Incident details
            
        Returns:
            Dict: GDPR notification requirements
        """
        return {
            "regulator": "Lead Supervisory Authority (EU)",
            "notification_deadline_hours": 72,
            "requires_notification": True,
            "notification_content": [
                "Nature of the personal data breach",
                "Categories and approximate number of data subjects",
                "Categories and approximate number of records",
                "Contact details of the DPO",
                "Likely consequences of the breach",
                "Measures taken or proposed"
            ],
            "data_subject_notification": {
                "required": incident.get("severity", "medium") in ["high", "critical"],
                "content": [
                    "Nature of the breach",
                    "Contact details of the DPO",
                    "Likely consequences",
                    "Measures taken to address the breach"
                ],
                "method": "Direct communication"
            },
            "penalties": {
                "max_fine": "4% of annual global turnover or €20 million, whichever is higher"
            }
        }

    def _extract_findings(self, ai_text: str) -> List[str]:
        """
        Extract audit findings from AI analysis text.
        
        Args:
            ai_text (str): Raw AI analysis text
            
        Returns:
            List[str]: Extracted findings
        """
        findings = []
        keywords = ["finding", "issue", "gap", "non-compliant", "needs improvement", "concern", "deficiency"]
        for line in ai_text.split('\n'):
            line_lower = line.lower()
            if any(kw in line_lower for kw in keywords):
                cleaned = line.strip().lstrip('- *0123456789.')
                if cleaned and len(cleaned) > 15:
                    findings.append(cleaned)
        return findings[:8] if findings else [
            "Standard audit checklist completed",
            "No critical findings from automated analysis"
        ]

    def _extract_recommendations(self, ai_text: str) -> List[str]:
        """
        Extract recommendations from AI analysis text.
        
        Args:
            ai_text (str): Raw AI analysis text
            
        Returns:
            List[str]: Extracted recommendations
        """
        recommendations = []
        keywords = ["recommend", "suggest", "consider", "should", "action", "implement", "remediate"]
        for line in ai_text.split('\n'):
            line_lower = line.lower()
            if any(kw in line_lower for kw in keywords):
                cleaned = line.strip().lstrip('- *0123456789.')
                if cleaned and len(cleaned) > 15:
                    recommendations.append(cleaned)
        return recommendations[:8] if recommendations else [
            "Review and update privacy policies",
            "Enhance data protection measures",
            "Schedule follow-up assessment"
        ]

    def _estimate_score(self, ai_text: str) -> float:
        """
        Estimate compliance score from AI analysis text.
        
        Args:
            ai_text (str): Raw AI analysis text
            
        Returns:
            float: Estimated compliance score (0-100)
        """
        score_keywords = {
            "score": None,
            "compliance score": None,
            "compliance rating": None
        }

        for line in ai_text.split('\n'):
            lower = line.lower()
            for keyword in score_keywords:
                if keyword in lower:
                    # Try to extract a number from this line
                    import re
                    numbers = re.findall(r'(\d+)', line)
                    for num in numbers:
                        val = int(num)
                        if 0 <= val <= 100:
                            return float(val)

        # Fallback scoring based on language sentiment
        positive_words = ["compliant", "adequate", "good", "strong", "satisfactory"]
        negative_words = ["non-compliant", "inadequate", "poor", "weak", "critical", "deficient"]

        pos_count = sum(1 for w in positive_words if w in ai_text.lower())
        neg_count = sum(1 for w in negative_words if w in ai_text.lower())

        if pos_count > neg_count:
            return 75.0
        elif neg_count > pos_count:
            return 45.0
        return 60.0

    def _count_breaches_by_type(self) -> Dict[str, int]:
        """
        Count data breaches by type.
        
        Returns:
            Dict[str, int]: Breach counts by type
        """
        breach_types = {}
        for breach in self.data_breaches:
            btype = breach.get("incident", {}).get("type", "unknown")
            breach_types[btype] = breach_types.get(btype, 0) + 1
        return breach_types

    def _calculate_avg_response_time(self) -> float:
        """
        Calculate average breach response time in hours.
        
        Returns:
            float: Average response time in hours
        """
        if not self.data_breaches:
            return 0.0

        total_hours = 0
        count = 0
        for breach in self.data_breaches:
            response_plan = breach.get("response_plan", {})
            if "initiated_at" in response_plan and "reported_at" in breach:
                try:
                    initiated = datetime.fromisoformat(response_plan["initiated_at"])
                    reported = datetime.fromisoformat(breach["reported_at"])
                    hours = (initiated - reported).total_seconds() / 3600
                    total_hours += hours
                    count += 1
                except (ValueError, TypeError):
                    pass

        return total_hours / max(count, 1)


def test_data_privacy_officer_agent():
    """Test function for the Data Privacy Officer Agent."""
    print("\n" + "=" * 60)
    print("TESTING Data Privacy Officer Agent")
    print("=" * 60)

    # Initialize agent
    dpo = DataPrivacyOfficerAgent(ai_provider="huggingface")

    # Test ensure_privacy_compliance
    print("\n--- Testing ensure_privacy_compliance() ---")
    compliance = dpo.ensure_privacy_compliance()
    print(f"POPIA compliant: {compliance['popia_status']['compliant']}")
    print(f"GDPR compliant: {compliance['gdpr_status']['compliant']}")
    print(f"POPIA conditions met: {compliance['popia_status']['conditions_met']}/{compliance['popia_status']['total_conditions']}")
    print(f"Overall compliance score: {compliance['overall_compliance_score']:.1f}%")

    # Test conduct_privacy_audit
    print("\n--- Testing conduct_privacy_audit() ---")
    audit = dpo.conduct_privacy_audit("Marketing")
    print(f"Audit ID: {audit['audit_id']}")
    print(f"Department: {audit['department']}")
    print(f"Risk level: {audit['risk_level']}")
    print(f"Compliance score: {audit['compliance_score']:.1f}%")
    print(f"Findings: {audit['findings'][:2]}")

    # Test manage_data_breach_response
    print("\n--- Testing manage_data_breach_response() ---")
    incident = {
        "type": "unauthorized_access",
        "description": "Unauthorized access to customer database containing personal information",
        "data_affected": "customer names, email addresses, phone numbers",
        "affected_parties": 1500,
        "discovered_at": datetime.now().isoformat(),
        "severity": "high"
    }
    breach_response = dpo.manage_data_breach_response(incident)
    print(f"Incident ID: {breach_response['incident_id']}")
    print(f"Status: {breach_response['status']}")
    print(f"POPIA notification required: {breach_response['notification_requirements']['popia']['requires_notification']}")
    print(f"GDPR notification deadline: {breach_response['notification_requirements']['gdpr']['notification_deadline_hours']} hours")

    # Test generate_privacy_report
    print("\n--- Testing generate_privacy_report() ---")
    report = dpo.generate_privacy_report()
    print(f"Report generated: {report['generated_at']}")
    print(f"POPIA status: {report['regulatory_compliance']['popia']['status']}")
    print(f"GDPR status: {report['regulatory_compliance']['gdpr']['status']}")
    print(f"Compliance score: {report['kpis']['compliance_score']:.1f}%")
    print(f"Risk indicators: {len(report['risk_indicators'])}")

    # Test report
    print("\n--- Testing report() ---")
    status = dpo.report()
    print(f"Agent: {status['name']} ({status['role']})")
    print(f"Metrics logged: {status['metric_count']}")

    print("\n" + "=" * 60)
    print("Data Privacy Officer Agent tests completed successfully!")
    print("=" * 60)

    return dpo


if __name__ == "__main__":
    test_data_privacy_officer_agent()
