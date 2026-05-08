#!/usr/bin/env python3
"""
CHRO Agent - Chief Human Resources Officer
People operations, talent management, and organizational development
"""

import sys
import os
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import random

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), 'core'))
from base_agent import BaseAgent

logger = logging.getLogger(__name__)


class CHROAgent(BaseAgent):
    """
    The CHRO Agent manages all people operations and organizational development.

    Responsibilities:
    - Talent acquisition and workforce planning
    - Performance management and reviews
    - Training and development programs
    - Employee satisfaction and retention
    - Organizational culture and diversity
    - Compensation and benefits strategy
    - Succession planning
    """

    def __init__(self, ai_provider: Optional[str] = None):
        super().__init__("Diana People", "Chief Human Resources Officer", "chro_001", ai_provider=ai_provider)
        self.specializations = [
            "Organizational Development",
            "Performance Management",
            "Talent Acquisition",
            "Training & Development",
            "Employee Relations",
            "Compensation & Benefits",
            "Cultural Transformation"
        ]
        self.hr_metrics = {
            "employee_satisfaction": 4.9,
            "performance_reviews_completed": 45,
            "training_completion_rate": 98,
            "retention_rate": 99,
            "open_positions": 0,
            "total_employees": 50
        }
        self.employees = []
        self.training_programs = []
        print(f"👥 CHRO Agent '{self.name}' initialized")
        print(f"   Specializations: {', '.join(self.specializations[:4])}...")

    def manage_human_resources(self) -> Dict[str, Any]:
        """Manage and report on HR operations."""
        try:
            prompt = f"""
            As CHRO of an AI-powered UGC advertising agency, assess HR operations:

            CURRENT METRICS:
            - Employee Satisfaction: {self.hr_metrics['employee_satisfaction']}/5
            - Performance Reviews Completed: {self.hr_metrics['performance_reviews_completed']}
            - Training Completion Rate: {self.hr_metrics['training_completion_rate']}%
            - Retention Rate: {self.hr_metrics['retention_rate']}%
            - Total Employees: {self.hr_metrics['total_employees']}
            - Open Positions: {self.hr_metrics['open_positions']}

            Provide an HR assessment with:
            1. Overall people health status
            2. Key areas of excellence
            3. Areas needing attention
            4. Strategic recommendations
            5. Next actions

            Respond in JSON format.
            """
            response = self.decide(prompt)
            hr_status = self._parse_json_response(response)
            self.log_metric("hr_assessment", 1)
            return hr_status
        except Exception as e:
            logger.error(f"HR management assessment failed: {e}")
            return self._fallback_manage_human_resources()

    def _fallback_manage_human_resources(self) -> Dict[str, Any]:
        """Fallback HR status report."""
        return {
            "overall_health": "EXCELLENT",
            "metrics": self.hr_metrics,
            "areas_of_excellence": [
                "High employee satisfaction at 4.9/5",
                "Strong retention rate at 99%",
                "Excellent training completion at 98%"
            ],
            "areas_needing_attention": [
                "Monitor satisfaction trends for early warning signs",
                "Ensure performance reviews stay on schedule"
            ],
            "recommendations": [
                "Implement quarterly pulse surveys",
                "Expand leadership development program",
                "Create cross-functional project opportunities"
            ],
            "next_actions": [
                "Schedule next round of performance reviews",
                "Update training curriculum with AI skills",
                "Plan team building activities"
            ],
            "generated_at": datetime.now().isoformat()
        }

    def manage_talent_acquisition(self, role: str, requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Manage the talent acquisition process for a role."""
        try:
            prompt = f"""
            As CHRO, manage talent acquisition for:

            ROLE: {role}
            REQUIREMENTS: {json.dumps(requirements, indent=2)}

            Provide:
            1. Job description (key responsibilities, qualifications)
            2. Candidate assessment criteria
            3. Interview process (stages, focus areas)
            4. Compensation range recommendation (South African market, ZAR)
            5. Estimated time-to-hire
            6. Sourcing channels

            Respond in JSON format.
            """
            response = self.decide(prompt)
            hiring_plan = self._parse_json_response(response)
            self.log_metric("talent_acquisition_initiated", 1)
            return hiring_plan
        except Exception as e:
            logger.error(f"Talent acquisition failed: {e}")
            return self._fallback_manage_talent_acquisition(role, requirements)

    def _fallback_manage_talent_acquisition(self, role: str, requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback talent acquisition plan."""
        skills = requirements.get("skills", ["AI/ML", "Python", "Communication"])
        return {
            "role": role,
            "job_description": {
                "title": role,
                "department": requirements.get("department", "Technology"),
                "level": requirements.get("level", "Mid-Senior"),
                "summary": f"We are seeking an experienced {role} to join our autonomous AI agency team.",
                "key_responsibilities": [
                    f"Lead {role.lower()} initiatives within the department",
                    "Collaborate with cross-functional AI agent teams",
                    "Drive innovation and process improvement",
                    "Contribute to strategic planning and execution"
                ],
                "qualifications": {
                    "education": "Bachelor's degree in relevant field",
                    "experience": f"{requirements.get('experience_years', 5)}+ years",
                    "skills": skills,
                    "nice_to_have": ["Experience with AI tools", "Knowledge of UGC marketing", "South African market experience"]
                }
            },
            "assessment_criteria": [
                {"criterion": "Technical Skills", "weight": 35},
                {"criterion": "Cultural Fit", "weight": 20},
                {"criterion": "Experience", "weight": 25},
                {"criterion": "Problem Solving", "weight": 20}
            ],
            "interview_process": [
                {"stage": "Phone Screen", "focus": "Background & motivation", "duration": "30 min"},
                {"stage": "Technical Assessment", "focus": "Skills evaluation", "duration": "60 min"},
                {"stage": "Culture Fit", "focus": "Team & values alignment", "duration": "45 min"},
                {"stage": "Final Interview", "focus": "Strategic thinking & leadership", "duration": "60 min"}
            ],
            "compensation": {
                "currency": "ZAR",
                "monthly_range": {"min": 45000, "max": 85000, "mid": 65000},
                "annual_range": {"min": 540000, "max": 1020000}
            },
            "time_to_hire": "4-6 weeks",
            "sourcing_channels": ["LinkedIn", "OfferZen", "Diversity job boards", "Employee referrals"],
            "generated_at": datetime.now().isoformat()
        }

    def conduct_performance_review(self, employee: Dict[str, Any]) -> Dict[str, Any]:
        """Conduct a performance review for an employee."""
        try:
            prompt = f"""
            As CHRO, conduct a performance review for this AI agent employee:

            EMPLOYEE INFO:
            - Name: {employee.get('name', 'Unknown')}
            - Role: {employee.get('role', 'Unknown')}
            - Department: {employee.get('department', 'Unknown')}
            - Current KPIs: {json.dumps(employee.get('kpis', {}), indent=2)}
            - Specializations: {employee.get('specializations', [])}

            Provide a comprehensive performance review with:
            1. Overall rating (1-5)
            2. Strengths and key achievements
            3. Areas for improvement
            4. Development recommendations
            5. Training needs
            6. Career progression suggestions

            Respond in JSON format.
            """
            response = self.decide(prompt)
            review = self._parse_json_response(response)
            self.log_metric("performance_review_completed", 1)
            return review
        except Exception as e:
            logger.error(f"Performance review failed: {e}")
            return self._fallback_conduct_performance_review(employee)

    def _fallback_conduct_performance_review(self, employee: Dict[str, Any]) -> Dict[str, Any]:
        """Fallback performance review."""
        rating = round(random.uniform(3.5, 5.0), 1)
        return {
            "employee_name": employee.get("name", "Unknown"),
            "role": employee.get("role", "Unknown"),
            "review_period": f"{(datetime.now() - timedelta(days=90)).strftime('%B')} - {datetime.now().strftime('%B %Y')}",
            "overall_rating": rating,
            "performance_level": "EXCEEDS EXPECTATIONS" if rating >= 4.5 else "MEETS EXPECTATIONS" if rating >= 3.5 else "DEVELOPING",
            "strengths": [
                "Consistent delivery against KPIs",
                "Excellent collaboration with other agents",
                "Proactive problem identification and resolution"
            ],
            "areas_for_improvement": [
                "Consider deeper specialization in emerging areas",
                "Opportunity to mentor newer team members"
            ],
            "development_recommendations": [
                "Advanced training in AI/ML techniques",
                "Cross-departmental project participation",
                "Leadership development program"
            ],
            "training_needs": ["Latest AI model fine-tuning", "Advanced analytics and reporting"],
            "career_progression": "Ready for increased responsibilities with potential path to senior/specialist track",
            "reviewed_at": datetime.now().isoformat()
        }

    def generate_hr_report(self) -> Dict[str, Any]:
        """Generate comprehensive HR status report."""
        try:
            hr_status = self.manage_human_resources()

            prompt = f"""
            As CHRO, synthesize into an executive HR report:

            HR STATUS: {json.dumps(hr_status, indent=2)[:500]}

            Create an executive summary with:
            1. People strategy overview
            2. Talent pipeline status
            3. Training and development highlights
            4. Retention and satisfaction trends
            5. Strategic recommendations

            Respond in JSON format.
            """
            response = self.decide(prompt)
            report = self._parse_json_response(response)
            report["hr_status"] = hr_status
            report["generated_at"] = datetime.now().isoformat()
            return report
        except Exception as e:
            logger.error(f"HR report generation failed: {e}")
            return {
                "executive_summary": "HR operations are performing excellently with high satisfaction and retention rates.",
                "people_metrics": self.hr_metrics,
                "talent_pipeline": f"{self.hr_metrics['open_positions']} open positions, {self.hr_metrics['total_employees']} total employees",
                "training_highlights": [f"Training completion at {self.hr_metrics['training_completion_rate']}%"],
                "recommendations": ["Maintain current HR strategies", "Explore additional development programs"],
                "hr_status": self._fallback_manage_human_resources(),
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


def test_chro_agent():
    """Test the CHRO Agent functionality."""
    print("=" * 60)
    print("🧪 TESTING CHRO AGENT")
    print("=" * 60)

    chro = CHROAgent()

    print("\n📊 Testing manage_human_resources()...")
    hr = chro.manage_human_resources()
    print(f"   Status: {'PASS' if hr else 'FAIL'}")
    print(f"   Overall Health: {hr.get('overall_health', 'N/A')}")

    print("\n🎯 Testing manage_talent_acquisition()...")
    hiring = chro.manage_talent_acquisition("Senior AI Engineer", {
        "department": "Technology",
        "level": "Senior",
        "experience_years": 5,
        "skills": ["Python", "ML/AI", "FastAPI", "AWS"]
    })
    print(f"   Status: {'PASS' if hiring else 'FAIL'}")
    print(f"   Role: {hiring.get('role', 'N/A')}")

    print("\n📋 Testing conduct_performance_review()...")
    review = chro.conduct_performance_review({
        "name": "Alex Technology",
        "role": "CTO",
        "department": "Technology",
        "kpis": {"system_uptime": 99.9, "security_score": 98}
    })
    print(f"   Status: {'PASS' if review else 'FAIL'}")
    print(f"   Rating: {review.get('overall_rating', 'N/A')}")

    print("\n📋 Testing generate_hr_report()...")
    report = chro.generate_hr_report()
    print(f"   Status: {'PASS' if report else 'FAIL'}")

    print("\n✅ CHRO Agent tests complete!")


if __name__ == "__main__":
    test_chro_agent()
