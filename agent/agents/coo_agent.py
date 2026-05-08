#!/usr/bin/env python3
"""
COO Agent - Chief Operations Officer for VelocityAI
Oversees daily operations, client onboarding, video production pipeline,
quality control, and operational metrics for the UGC advertising agency.
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import sys
import os

# Add the core directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'core'))
from base_agent import BaseAgent
from ai_helper import AIHelper


class COOAgent(BaseAgent):
    """
    Chief Operations Officer Agent — oversees all daily operations
    for the VelocityAI UGC advertising agency.

    Responsibilities:
    - Client onboarding workflow management
    - Video production pipeline efficiency tracking
    - Quality control and assurance
    - Operational metrics and KPI monitoring
    - Resource allocation and optimization
    - Process improvement and automation
    - Vendor and contractor management
    - Compliance and standards enforcement

    The COO Agent ensures that client projects move smoothly from
    intake through delivery while maintaining quality standards
    and operational efficiency.
    """

    def __init__(self, ai_provider: Optional[str] = None):
        """
        Initialize the COO Agent with operational configuration.

        Args:
            ai_provider (str, optional): Preferred AI provider for
                operational intelligence. Defaults to environment setting.
        """
        super().__init__(
            name="Priya Operational",
            role="Chief Operations Officer",
            agent_id="coo_001",
            ai_provider=ai_provider
        )

        # Operational specializations
        self.specializations = [
            "client_onboarding",
            "production_pipeline_management",
            "quality_control",
            "operational_metrics",
            "resource_optimization",
            "process_automation",
            "vendor_coordination",
            "compliance_oversight"
        ]

        # Operational Key Performance Indicators
        self.operational_kpis = {
            # Onboarding metrics
            "avg_onboarding_time_hours": 24,
            "onboarding_completion_rate": 0.95,
            "client_satisfaction_score": 4.5,

            # Production pipeline metrics
            "videos_in_queue": 0,
            "videos_in_production": 0,
            "videos_completed_today": 0,
            "avg_production_time_hours": 48,
            "pipeline_utilization_pct": 0.0,

            # Quality metrics
            "quality_score_avg": 4.2,
            "rework_rate_pct": 0.05,
            "client_revision_requests": 0,
            "defect_rate_pct": 0.02,

            # Resource metrics
            "team_utilization_pct": 0.75,
            "vendor_performance_score": 4.0,
            "resource_availability_pct": 0.85
        }

        # Production queue storage
        self.production_queue = {
            "pending": [],
            "in_production": [],
            "completed": [],
            "on_hold": []
        }

        # Active onboarding sessions
        self.active_onboardings = []

        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(f"COO-{self.agent_id}")

        print(f"⚙️  COO Agent '{self.name}' initialized")
        print(f"   Role: {self.role}")
        print(f"   Agent ID: {self.agent_id}")
        print(f"   AI Provider: {self.ai.provider}")
        print(f"   Specializations: {', '.join(self.specializations[:4])}")

    # ------------------------------------------------------------------
    # Public API Methods
    # ------------------------------------------------------------------

    def optimize_operations(self) -> Dict[str, Any]:
        """
        Analyze current operations and return optimization recommendations.

        Evaluates onboarding time, production pipeline efficiency, quality
        scores, and resource utilization to generate actionable suggestions
        for operational improvement.

        Returns:
            Dict[str, Any]: Optimization analysis with format:
            {
                "onboarding_analysis": {...},
                "production_analysis": {...},
                "quality_analysis": {...},
                "bottlenecks": [...],
                "recommendations": [...],
                "expected_improvements": {...},
                "ai_generated": bool
            }
        """
        self.logger.info("Optimizing operations...")
        print(f"📊 {self.name} is analyzing operational efficiency...")

        prompt = f"""
        As the Chief Operations Officer, analyze the current operational state
        of our UGC advertising agency and provide optimization recommendations.

        CURRENT OPERATIONAL KPIs:
        {json.dumps(self.operational_kpis, indent=2)}

        PRODUCTION QUEUE STATUS:
        {json.dumps({k: len(v) for k, v in self.production_queue.items()}, indent=2)}

        AGENCY CONTEXT:
        - UGC video production agency
        - Average production time: {self.operational_kpis['avg_production_time_hours']} hours
        - Current queue: {len(self.production_queue['pending'])} pending, {len(self.production_queue['in_production'])} in production
        - Today's completions: {self.operational_kpis['videos_completed_today']}

        Provide a detailed optimization analysis including:
        1. Onboarding process bottlenecks and improvements
        2. Production pipeline efficiency gaps
        3. Quality control enhancement opportunities
        4. Resource allocation recommendations
        5. Specific, actionable recommendations (at least 5)
        6. Expected improvements in efficiency and throughput
        7. Identify top 3 bottlenecks with severity ratings

        Respond in valid JSON format with keys:
        onboarding_analysis, production_analysis, quality_analysis,
        bottlenecks (array of {{bottleneck, severity, impact}}),
        recommendations (array of strings),
        expected_improvements (object with pct values)
        """

        system_message = (
            "You are Priya Operational, Chief Operations Officer at VelocityAI — "
            "a high-performance UGC advertising agency. You are data-driven, "
            "efficiency-focused, and known for streamlining complex workflows. "
            "You provide concrete, actionable recommendations backed by metrics."
        )

        try:
            response = self.decide(prompt, system_message)
            analysis = self._parse_json_response(response)
            if analysis:
                analysis["ai_generated"] = True
                self.logger.info("Operations optimization analysis complete")
                return analysis
        except Exception as e:
            self.logger.error(f"AI optimization failed: {str(e)}")

        return self._create_fallback_optimization()

    def monitor_production_pipeline(self) -> Dict[str, Any]:
        """
        Track and report the video production pipeline status.

        Returns queue distribution (pending, in-production, completed, on-hold),
        throughput metrics, and estimated completion times.

        Returns:
            Dict[str, Any]: Pipeline status with format:
            {
                "queue_summary": {...},
                "throughput_metrics": {...},
                "estimated_completion": {...},
                "alerts": [...],
                "timestamp": str
            }
        """
        self.logger.info("Monitoring production pipeline...")

        pending_count = len(self.production_queue["pending"])
        in_production_count = len(self.production_queue["in_production"])
        completed_count = len(self.production_queue["completed"])
        on_hold_count = len(self.production_queue["on_hold"])
        total_active = pending_count + in_production_count + on_hold_count
        total_throughput = completed_count + in_production_count

        # Calculate estimated completion times
        avg_production_hours = self.operational_kpis["avg_production_time_hours"]
        estimated_completion_hours = {}
        if in_production_count > 0:
            for i, item in enumerate(self.production_queue["in_production"]):
                item_id = item.get("id", f"VID-{i+1:04d}")
                started_at = item.get("started_at", datetime.now().isoformat())
                if isinstance(started_at, str):
                    started_at = datetime.fromisoformat(started_at)
                elapsed = (datetime.now() - started_at).total_seconds() / 3600
                remaining = max(0, avg_production_hours - elapsed)
                estimated_completion_hours[item_id] = round(remaining, 1)

        # Pipeline health assessment
        alerts = []
        if total_active > 20:
            alerts.append({
                "severity": "high",
                "message": f"Queue backlog: {total_active} items in pipeline exceeds capacity"
            })
        if on_hold_count > 3:
            alerts.append({
                "severity": "medium",
                "message": f"{on_hold_count} items on hold — review blockers"
            })
        if self.operational_kpis["rework_rate_pct"] > 0.10:
            alerts.append({
                "severity": "medium",
                "message": f"Rework rate at {self.operational_kpis['rework_rate_pct']*100:.0f}% — investigate quality issues"
            })

        pipeline_status = {
            "queue_summary": {
                "pending": pending_count,
                "in_production": in_production_count,
                "completed": completed_count,
                "on_hold": on_hold_count,
                "total_active": total_active,
                "total_all_time": total_active + completed_count
            },
            "throughput_metrics": {
                "completed_today": self.operational_kpis["videos_completed_today"],
                "avg_production_time_hours": avg_production_hours,
                "pipeline_utilization_pct": self.operational_kpis["pipeline_utilization_pct"],
                "throughput_rate": round(
                    completed_count / max(1, total_throughput), 2
                ) if total_throughput > 0 else 0
            },
            "estimated_completion": {
                "estimated_completion_hours": estimated_completion_hours,
                "avg_remaining_hours": round(
                    sum(estimated_completion_hours.values()) / max(1, len(estimated_completion_hours)),
                    1
                ) if estimated_completion_hours else 0
            },
            "alerts": alerts,
            "timestamp": datetime.now().isoformat()
        }

        self.logger.info(
            f"Pipeline monitor: {pending_count} pending, "
            f"{in_production_count} in production, {completed_count} completed"
        )
        return pipeline_status

    def manage_client_onboarding(self, client_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Manage the end-to-end onboarding process for a new client.

        Creates an onboarding plan, assigns tasks, sets milestones,
        and tracks progress through the intake workflow.

        Args:
            client_info (Dict[str, Any]): Client details including:
                - company_name (str): Client company name
                - contact_name (str): Primary contact person
                - contact_email (str): Contact email
                - industry (str, optional): Client's industry
                - package_type (str): Selected service package
                - requirements (str, optional): Specific requirements

        Returns:
            Dict[str, Any]: Onboarding plan with format:
            {
                "onboarding_id": str,
                "client_info": {...},
                "plan": {...},
                "milestones": [...],
                "assigned_resources": {...},
                "estimated_timeline": str,
                "ai_generated": bool
            }
        """
        company = client_info.get("company_name", "Unknown Client")
        contact = client_info.get("contact_name", "Unknown Contact")
        self.logger.info(f"Managing onboarding for {company} ({contact})")

        print(f"📋 {self.name} is initiating onboarding for {company}...")

        prompt = f"""
        As the Chief Operations Officer, create a detailed onboarding plan
        for a new UGC advertising agency client.

        CLIENT INFORMATION:
        {json.dumps(client_info, indent=2)}

        AGENCY CAPABILITIES:
        - AI-powered UGC video creation
        - Package types: Starter (3 videos/$5K), Growth (5 videos/$8K),
          Premium (8 videos/$12K), Enterprise (custom)
        - Standard delivery: 48 hours
        - Quality assurance process includes script review, production,
          client review, final delivery

        Create a comprehensive onboarding plan including:
        1. Onboarding checklist with phases (intake, discovery, briefing,
           creative brief, production setup, kickoff)
        2. Timeline with milestones and deadlines
        3. Resource requirements (project manager, creative team, editors)
        4. Required information collection items
        5. Success criteria for each phase
        6. Risk factors and mitigation strategies

        Respond in valid JSON format with keys:
        phases (array of {{phase, tasks (array), duration_days, owner}}),
        milestones (array of {{day, milestone, deliverable}}),
        resource_requirements (object),
        required_information (array),
        success_criteria (array),
        risks (array of {{risk, mitigation, severity}})
        """

        system_message = (
            "You are Priya Operational, Chief Operations Officer at VelocityAI. "
            "You specialize in creating efficient, thorough client onboarding "
            "experiences that set the foundation for successful partnerships. "
            "You are methodical and detail-oriented."
        )

        try:
            response = self.decide(prompt, system_message)
            plan_data = self._parse_json_response(response)

            onboarding_record = {
                "onboarding_id": f"OBN-{len(self.active_onboardings) + 1:04d}",
                "client_info": client_info,
                "plan": plan_data if plan_data else self._create_fallback_onboarding_plan(),
                "status": "initiated",
                "created_at": datetime.now().isoformat(),
                "milestones_completed": 0,
                "total_milestones": len(
                    (plan_data or {}).get("milestones", [])
                ) if plan_data else 5,
                "ai_generated": plan_data is not None
            }

            self.active_onboardings.append(onboarding_record)
            self.operational_kpis["videos_in_queue"] += \
                self._estimate_videos_from_package(client_info.get("package_type", "growth"))

            self.logger.info(f"Onboarding {onboarding_record['onboarding_id']} created for {company}")
            return onboarding_record

        except Exception as e:
            self.logger.error(f"AI onboarding failed: {str(e)}")
            return self._create_fallback_onboarding(client_info)

    def generate_operations_report(self) -> Dict[str, Any]:
        """
        Generate a comprehensive operations report with metrics, analysis,
        and strategic recommendations.

        Aggregates operational KPIs, pipeline status, onboarding metrics,
        and quality data into a single executive report. Uses AI to generate
        insights and forward-looking recommendations.

        Returns:
            Dict[str, Any]: Operations report with format:
            {
                "report_metadata": {...},
                "executive_summary": str,
                "kpi_dashboard": {...},
                "pipeline_analysis": {...},
                "onboarding_metrics": {...},
                "quality_assurance": {...},
                "recommendations": [...],
                "forecast": {...},
                "ai_generated": bool
            }
        """
        self.logger.info("Generating comprehensive operations report...")
        print(f"📈 {self.name} is compiling the operations report...")

        pipeline_data = self.monitor_production_pipeline()

        prompt = f"""
        As the Chief Operations Officer, generate a comprehensive operations
        report for the VelocityAI UGC advertising agency.

        OPERATIONAL KPIs:
        {json.dumps(self.operational_kpis, indent=2)}

        PIPELINE STATUS:
        {json.dumps(pipeline_data, indent=2)}

        ACTIVE ONBOARDINGS: {len(self.active_onboardings)}

        SPECIALIZATIONS: {json.dumps(self.specializations, indent=2)}

        Provide an executive operations report including:
        1. Executive summary (2-3 sentences on overall operational health)
        2. KPI dashboard with status indicators (on_track, at_risk, critical)
        3. Pipeline analysis with throughput efficiency
        4. Onboarding metrics summary
        5. Quality assurance assessment
        6. Top 5 strategic recommendations ranked by priority
        7. 7-day forecast for queue volume and throughput

        Respond in valid JSON format with keys:
        executive_summary (string),
        kpi_dashboard (array of {{metric, value, target, status, trend}}),
        pipeline_analysis (object with efficiency_rating, throughput, bottlenecks),
        onboarding_metrics (object with active_count, avg_completion_time),
        quality_assurance (object with avg_score, rework_rate, top_issues),
        recommendations (array of {{priority, area, recommendation, expected_impact}}),
        forecast (object with queue_volume, expected_throughput, risk_level)
        """

        system_message = (
            "You are Priya Operational, Chief Operations Officer at VelocityAI. "
            "You produce clear, data-driven executive reports that highlight "
            "both achievements and areas needing attention. Your tone is "
            "professional and direct."
        )

        try:
            response = self.decide(prompt, system_message)
            report_data = self._parse_json_response(response)

            if report_data:
                report = {
                    "report_metadata": {
                        "title": "VelocityAI Operations Report",
                        "generated_by": self.name,
                        "generated_at": datetime.now().isoformat(),
                        "report_period": "Current snapshot",
                        "agent_id": self.agent_id
                    },
                    **report_data,
                    "raw_kpis": self.operational_kpis,
                    "pipeline_raw": pipeline_data,
                    "ai_generated": True
                }
                self.logger.info("Operations report generated successfully")
                return report
        except Exception as e:
            self.logger.error(f"AI report generation failed: {str(e)}")

        return self._create_fallback_report(pipeline_data)

    # ------------------------------------------------------------------
    # Helper Methods
    # ------------------------------------------------------------------

    def _parse_json_response(self, response: str) -> Optional[Dict[str, Any]]:
        """Parse an AI response string into a dictionary."""
        if not response:
            return None
        # Try direct parse first
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            pass
        # Try extracting JSON from markdown code blocks
        import re
        json_match = re.search(r'```(?:json)?\s*([\s\S]*?)```', response)
        if json_match:
            try:
                return json.loads(json_match.group(1))
            except json.JSONDecodeError:
                pass
        # Try finding { ... } block
        brace_match = re.search(r'\{[\s\S]*\}', response)
        if brace_match:
            try:
                return json.loads(brace_match.group(0))
            except json.JSONDecodeError:
                pass
        return None

    def _estimate_videos_from_package(self, package_type: str) -> int:
        """Estimate the number of videos from a package type."""
        estimates = {
            "starter": 3,
            "growth": 5,
            "premium": 8,
            "enterprise": 12
        }
        return estimates.get(package_type.lower(), 5)

    # ------------------------------------------------------------------
    # Fallback Responses (when AI is unavailable)
    # ------------------------------------------------------------------

    def _create_fallback_optimization(self) -> Dict[str, Any]:
        """Create fallback optimization analysis when AI is unavailable."""
        return {
            "onboarding_analysis": {
                "current_efficiency": "Moderate",
                "bottlenecks": ["Information gathering phase"],
                "suggestion": "Implement automated intake forms"
            },
            "production_analysis": {
                "efficiency_rating": "Good",
                "utilization": f"{self.operational_kpis['pipeline_utilization_pct']:.0%}",
                "suggestion": "Consider parallelizing review stages"
            },
            "quality_analysis": {
                "avg_score": self.operational_kpis["quality_score_avg"],
                "rework_rate": f"{self.operational_kpis['rework_rate_pct']:.0%}",
                "suggestion": "Standardize creative brief templates"
            },
            "bottlenecks": [
                {"bottleneck": "Client feedback loop", "severity": "medium", "impact": "Delays production by 6-12 hours"},
                {"bottleneck": "Resource allocation", "severity": "low", "impact": "Occasional team overutilization"}
            ],
            "recommendations": [
                "Automate client onboarding data collection",
                "Implement parallel review workflows",
                "Create standardized creative brief templates",
                "Balance team workload across production stages",
                "Set up automated quality checks presubmission"
            ],
            "expected_improvements": {
                "onboarding_time_reduction_pct": 30,
                "production_throughput_increase_pct": 20,
                "rework_rate_reduction_pct": 25
            },
            "ai_generated": False
        }

    def _create_fallback_onboarding(self, client_info: Dict[str, Any]) -> Dict[str, Any]:
        """Create fallback onboarding record when AI is unavailable."""
        company = client_info.get("company_name", "Unknown Client")
        plan = self._create_fallback_onboarding_plan()

        onboarding_id = f"OBN-{len(self.active_onboardings) + 1:04d}"
        record = {
            "onboarding_id": onboarding_id,
            "client_info": client_info,
            "plan": plan,
            "status": "initiated",
            "created_at": datetime.now().isoformat(),
            "milestones_completed": 0,
            "total_milestones": len(plan.get("milestones", [])),
            "ai_generated": False
        }
        self.active_onboardings.append(record)
        self.logger.info(f"Fallback onboarding {onboarding_id} created for {company}")
        return record

    def _create_fallback_onboarding_plan(self) -> Dict[str, Any]:
        """Create fallback onboarding plan structure."""
        return {
            "phases": [
                {
                    "phase": "Intake",
                    "tasks": ["Collect client info", "Send welcome package", "Schedule kickoff"],
                    "duration_days": 1,
                    "owner": "Operations"
                },
                {
                    "phase": "Discovery",
                    "tasks": ["Brand guidelines review", "Target audience analysis", "Competitor research"],
                    "duration_days": 2,
                    "owner": "Creative"
                },
                {
                    "phase": "Briefing",
                    "tasks": ["Create creative brief", "Review with client", "Finalize direction"],
                    "duration_days": 1,
                    "owner": "Project Manager"
                },
                {
                    "phase": "Production Setup",
                    "tasks": ["Assign production team", "Prepare assets", "Set up tracking"],
                    "duration_days": 1,
                    "owner": "Production"
                },
                {
                    "phase": "Kickoff",
                    "tasks": ["Client kickoff meeting", "Confirm timeline", "Begin production"],
                    "duration_days": 1,
                    "owner": "Operations"
                }
            ],
            "milestones": [
                {"day": 1, "milestone": "Onboarding initiated", "deliverable": "Welcome packet sent"},
                {"day": 3, "milestone": "Discovery complete", "deliverable": "Brand guidelines collected"},
                {"day": 4, "milestone": "Creative brief approved", "deliverable": "Signed creative brief"},
                {"day": 5, "milestone": "Production team assigned", "deliverable": "Team roster"},
                {"day": 6, "milestone": "Project kicked off", "deliverable": "Kickoff meeting completed"}
            ],
            "resource_requirements": {
                "project_manager": "1 (full-time)",
                "creative_director": "1 (part-time)",
                "video_editor": "1 (full-time)"
            },
            "required_information": [
                "Brand guidelines / style guide",
                "Product information and assets",
                "Target audience demographics",
                "Competitor examples (optional)",
                "Preferred content themes"
            ],
            "success_criteria": [
                "All client info collected within 24 hours",
                "Creative brief approved within 3 business days",
                "Production starts within 5 business days of signup"
            ],
            "risks": [
                {"risk": "Incomplete client information", "severity": "medium", "mitigation": "Send reminders and checklist"},
                {"risk": "Scope creep during briefing", "severity": "low", "mitigation": "Set clear boundaries upfront"}
            ]
        }

    def _create_fallback_report(self, pipeline_data: Dict[str, Any]) -> Dict[str, Any]:
        """Create fallback operations report when AI is unavailable."""
        queue = pipeline_data.get("queue_summary", {})
        return {
            "report_metadata": {
                "title": "VelocityAI Operations Report",
                "generated_by": self.name,
                "generated_at": datetime.now().isoformat(),
                "report_period": "Current snapshot",
                "agent_id": self.agent_id
            },
            "executive_summary": (
                f"Operations are running at {self.operational_kpis['pipeline_utilization_pct']:.0%} "
                f"utilization with {queue.get('pending', 0)} pending and "
                f"{queue.get('in_production', 0)} videos in production. "
                f"Quality score is {self.operational_kpis['quality_score_avg']}/5.0. "
                f"Focus on reducing rework rate from "
                f"{self.operational_kpis['rework_rate_pct']:.0%}."
            ),
            "kpi_dashboard": [
                {"metric": "Avg Onboarding Time", "value": f"{self.operational_kpis['avg_onboarding_time_hours']}h",
                 "target": "24h", "status": "on_track", "trend": "stable"},
                {"metric": "Quality Score", "value": self.operational_kpis["quality_score_avg"],
                 "target": 4.5, "status": "at_risk", "trend": "stable"},
                {"metric": "Rework Rate", "value": f"{self.operational_kpis['rework_rate_pct']:.0%}",
                 "target": "5%", "status": "on_track", "trend": "stable"},
                {"metric": "Pipeline Utilization", "value": f"{self.operational_kpis['pipeline_utilization_pct']:.0%}",
                 "target": "85%", "status": "at_risk", "trend": "stable"}
            ],
            "pipeline_analysis": {
                "efficiency_rating": "moderate",
                "throughput": f"{queue.get('completed', 0)} total completed",
                "bottlenecks": ["Client feedback loop", "Resource allocation"]
            },
            "onboarding_metrics": {
                "active_count": len(self.active_onboardings),
                "avg_completion_time": "5 days"
            },
            "quality_assurance": {
                "avg_score": self.operational_kpis["quality_score_avg"],
                "rework_rate": f"{self.operational_kpis['rework_rate_pct']:.0%}",
                "top_issues": ["Minor revisions", "Asset format mismatches"]
            },
            "recommendations": [
                {"priority": 1, "area": "Onboarding", "recommendation": "Automate intake forms",
                 "expected_impact": "30% faster onboarding"},
                {"priority": 2, "area": "Quality", "recommendation": "Pre-submission quality checklist",
                 "expected_impact": "Reduced rework"},
                {"priority": 3, "area": "Pipeline", "recommendation": "Parallel review workflows",
                 "expected_impact": "20% faster throughput"}
            ],
            "forecast": {
                "queue_volume": f"{queue.get('pending', 0) + queue.get('in_production', 0)} items",
                "expected_throughput": f"{max(1, queue.get('completed', 1) or 1)} items/day",
                "risk_level": "low"
            },
            "raw_kpis": self.operational_kpis,
            "pipeline_raw": pipeline_data,
            "ai_generated": False
        }


# ------------------------------------------------------------------
# Test Function
# ------------------------------------------------------------------

def test_coo_agent():
    """
    Test the COO Agent functionality.

    Initializes the agent and exercises all major methods:
    - optimize_operations()
    - monitor_production_pipeline()
    - manage_client_onboarding()
    - generate_operations_report()

    Returns:
        COOAgent: The initialized and tested agent instance.
    """
    print("=" * 60)
    print("🧪 TESTING COO AGENT")
    print("=" * 60)

    # Initialize COO Agent
    coo = COOAgent()

    # 1. Test monitor_production_pipeline (baseline)
    print("\n--- Test: monitor_production_pipeline() ---")
    pipeline = coo.monitor_production_pipeline()
    print(f"   Queue: {pipeline['queue_summary']['pending']} pending, "
          f"{pipeline['queue_summary']['in_production']} in production")
    assert "queue_summary" in pipeline
    assert "throughput_metrics" in pipeline
    assert "alerts" in pipeline
    print("   ✅ Pipeline monitoring works")

    # 2. Test manage_client_onboarding
    print("\n--- Test: manage_client_onboarding() ---")
    test_client = {
        "company_name": "GlowUp Cosmetics",
        "contact_name": "Maria Santos",
        "contact_email": "maria@glowup.com",
        "industry": "Beauty & Cosmetics",
        "package_type": "Growth",
        "requirements": "Need 5 product showcase videos for Instagram"
    }
    onboarding = coo.manage_client_onboarding(test_client)
    print(f"   Onboarding ID: {onboarding.get('onboarding_id', 'N/A')}")
    print(f"   Client: {onboarding['client_info']['company_name']}")
    print(f"   AI Generated: {onboarding.get('ai_generated', False)}")
    assert "onboarding_id" in onboarding
    assert "plan" in onboarding
    assert "client_info" in onboarding
    print("   ✅ Client onboarding works")

    # 3. Test optimize_operations
    print("\n--- Test: optimize_operations() ---")
    optimization = coo.optimize_operations()
    print(f"   Recommendations count: {len(optimization.get('recommendations', []))}")
    print(f"   Bottlenecks identified: {len(optimization.get('bottlenecks', []))}")
    assert "recommendations" in optimization
    assert "bottlenecks" in optimization
    print("   ✅ Operations optimization works")

    # 4. Test generate_operations_report
    print("\n--- Test: generate_operations_report() ---")
    report = coo.generate_operations_report()
    print(f"   Report generated: {report.get('executive_summary', 'N/A')[:80]}...")
    assert "report_metadata" in report
    assert "executive_summary" in report
    assert "recommendations" in report
    print("   ✅ Operations report generation works")

    # 5. Test BaseAgent inheritance
    print("\n--- Test: BaseAgent inheritance ---")
    agent_report = coo.report()
    assert agent_report["agent_id"] == "coo_001"
    assert agent_report["name"] == "Priya Operational"
    assert agent_report["role"] == "Chief Operations Officer"
    print(f"   ✅ Agent report: {agent_report['agent_id']} | {agent_report['name']}")
    print(f"   ✅ Agent count: {agent_report['metric_count']} metrics logged")
    print(f"   ✅ String representation: {str(coo)}")

    print("\n" + "=" * 60)
    print("🎯 COO AGENT TEST COMPLETE — ALL CHECKS PASSED")
    print("=" * 60)

    return coo


if __name__ == "__main__":
    test_coo_agent()
