#!/usr/bin/env python3
"""
Marketing Director Agent — Lisa Brand
Senior marketing strategist for UGC advertising agency VelocityAI.
Responsible for campaign strategy, content planning, paid ads, and performance reporting.
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import sys
import os

# Add core to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'core'))
from base_agent import BaseAgent
from ai_helper import AIHelper

logger = logging.getLogger(__name__)


class MarketingDirectorAgent(BaseAgent):
    """
    The Marketing Director Agent oversees all marketing operations for VelocityAI's
    UGC advertising agency.

    Responsibilities:
    - Multi-channel marketing campaign planning and execution
    - Content strategy development for UGC client campaigns
    - Paid ad campaign management across Google, LinkedIn, Facebook
    - Budget allocation and ROI tracking
    - Marketing performance reporting and KPI analysis
    - Brand positioning and market trend analysis
    - Channel mix optimization and audience targeting

    The Marketing Director ensures all marketing efforts drive measurable business
    growth and align with client brand objectives.
    """

    def __init__(self, ai_provider: Optional[str] = None, config: Optional[Dict[str, Any]] = None):
        """
        Initialize the Marketing Director Agent.

        Args:
            ai_provider (str, optional): Preferred AI provider for marketing strategy generation
            config (dict, optional): Additional configuration options
        """
        super().__init__(
            name="Lisa Brand",
            role="Marketing Director",
            agent_id="mkt_dir_001",
            ai_provider=ai_provider,
            config=config
        )

        # Marketing specializations and capabilities
        self.specializations = [
            "ugc_campaign_strategy",
            "content_marketing",
            "paid_advertising",
            "social_media_marketing",
            "brand_positioning",
            "conversion_optimization",
            "audience_research",
            "marketing_analytics"
        ]

        # Default marketing channels
        self.marketing_channels = [
            "content_marketing",
            "paid_ads_google",
            "paid_ads_linkedin",
            "paid_ads_facebook",
            "social_media_organic",
            "email_marketing",
            "influencer_partnerships"
        ]

        # Campaign tracking
        self.campaigns = []
        self.content_calendar = []
        self.ad_performance = []

        # Log initialization metric
        self.log_metric("agent_initialized", datetime.now().isoformat())
        self.log_metric("specializations_count", len(self.specializations))

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def execute_marketing_campaigns(self) -> Dict[str, Any]:
        """
        Plan and execute marketing campaigns across all channels.
        Uses AI for campaign strategy generation when available.

        Returns:
            dict: Campaign execution plan with strategies for each channel,
                  including timelines, budgets, and success metrics
        """
        system_message = (
            "You are Lisa Brand, Marketing Director at VelocityAI — a UGC advertising agency. "
            "Generate a comprehensive multi-channel marketing campaign plan. "
            "Return your response as a valid JSON object with NO markdown formatting, "
            "NO code fences, and NO extra text."
        )
        prompt = (
            "Create a multi-channel marketing campaign plan for VelocityAI's UGC services. "
            f"Include strategies for these channels: {', '.join(self.marketing_channels)}. "
            "For each channel, provide: channel_name, strategy, key_actions (list of 3-5 actions), "
            "timeline (in weeks), estimated_budget_allocation (percentage), kpis (list of 3 KPIs). "
            "Also include: overall_campaign_goal, target_audience, total_duration_weeks, "
            "and expected_metrics (impressions, conversions, roi_percentage)."
        )

        try:
            response = self.ai.generate_response(prompt, system_message)
            campaign_plan = self._parse_json_response(response)

            # Ensure required structure
            if "channels" not in campaign_plan and "channel" not in campaign_plan:
                # Try to find any channel-level data and wrap it
                campaign_plan = self._ensure_campaign_structure(campaign_plan)

            campaign_plan["generated_at"] = datetime.now().isoformat()
            campaign_plan["agent_id"] = self.agent_id

            # Store in tracking
            self.campaigns.append(campaign_plan)
            self.log_metric("campaigns_executed", len(self.campaigns))
            self.log_metric("last_campaign_generated", datetime.now().isoformat())

            return campaign_plan

        except Exception as e:
            logger.warning(f"AI campaign generation failed, using fallback: {e}")
            return self._create_fallback_campaign_plan()

    def plan_content_strategy(self) -> Dict[str, Any]:
        """
        Develop a content strategy for UGC client campaigns.
        Generates content calendar recommendations including blog posts,
        social media content, videos, and webinars.

        Returns:
            dict: Content strategy with calendar recommendations,
                  content types, publishing schedule, and performance targets
        """
        system_message = (
            "You are Lisa Brand, Marketing Director at VelocityAI — a UGC advertising agency. "
            "Develop a data-driven content strategy for UGC client campaigns. "
            "Return your response as a valid JSON object with NO markdown formatting, "
            "NO code fences, and NO extra text."
        )
        prompt = (
            "Create a 4-week content strategy for VelocityAI's UGC client campaigns. "
            "Include the following content types: blog_posts, social_media_posts, "
            "ugc_videos, webinars, email_newsletters. "
            "For each content type, provide: content_type, count_per_week, topics (list of 3), "
            "target_platforms (list), estimated_reach, estimated_engagement_rate. "
            "Also include: overall_strategy_theme, target_audience_segments (list of 3), "
            "publishing_schedule (days of week for each type), and success_metrics "
            "(impressions, clicks, conversions, shares)."
        )

        try:
            response = self.ai.generate_response(prompt, system_message)
            content_strategy = self._parse_json_response(response)

            content_strategy["generated_at"] = datetime.now().isoformat()
            content_strategy["agent_id"] = self.agent_id

            # Store in tracking
            self.content_calendar.append(content_strategy)
            self.log_metric("content_strategies_planned", len(self.content_calendar))

            return content_strategy

        except Exception as e:
            logger.warning(f"AI content strategy generation failed, using fallback: {e}")
            return self._create_fallback_content_strategy()

    def manage_ad_campaigns(self, budget: float, platforms: List[str]) -> Dict[str, Any]:
        """
        Manage paid advertising campaigns across specified platforms.
        Allocates budget proportionally and tracks expected ROI.

        Args:
            budget (float): Total campaign budget in dollars
            platforms (list): List of platforms to run ads on
                             (e.g., ['google_ads', 'linkedin_ads', 'facebook_ads'])

        Returns:
            dict: Ad campaign management plan with budget allocation,
                  platform-specific strategies, performance projections
        """
        system_message = (
            "You are Lisa Brand, Marketing Director at VelocityAI — a UGC advertising agency. "
            "You are an expert at managing paid advertising campaigns. "
            "Return your response as a valid JSON object with NO markdown formatting, "
            "NO code fences, and NO extra text."
        )
        prompt = (
            f"Create a paid advertising campaign plan with a total budget of ${budget:,.2f} "
            f"across these platforms: {', '.join(platforms)}. "
            "For each platform, provide: platform_name, budget_allocation_percentage, "
            "budget_amount (calculated from total), target_cpa, expected_impressions, "
            "expected_clicks, expected_conversions, audience_targeting (dict with: "
            "industries list, job_titles list, age_range string, locations list), "
            "ad_formats (list of 2-3 formats), and optimization_strategy. "
            "Also include: overall_budget_allocation_summary, total_expected_impressions, "
            "total_expected_conversions, projected_roi_percentage, and risk_factors (list of 3)."
        )

        try:
            response = self.ai.generate_response(prompt, system_message)
            ad_plan = self._parse_json_response(response)

            # Ensure budget field exists
            ad_plan["total_budget"] = budget
            ad_plan["platforms"] = platforms
            ad_plan["generated_at"] = datetime.now().isoformat()
            ad_plan["agent_id"] = self.agent_id

            # Store in tracking
            self.ad_performance.append(ad_plan)
            self.log_metric("ad_campaigns_managed", len(self.ad_performance))
            self.log_metric("total_ad_budget_allocated", budget)

            return ad_plan

        except Exception as e:
            logger.warning(f"AI ad campaign management failed, using fallback: {e}")
            return self._create_fallback_ad_campaign(budget, platforms)

    def generate_marketing_report(self) -> Dict[str, Any]:
        """
        Generate a comprehensive marketing performance report.
        Aggregates data from all marketing activities and presents
        key metrics, KPIs, and strategic recommendations.

        Returns:
            dict: Full marketing report with performance metrics,
                  channel analysis, budget utilization, and recommendations
        """
        system_message = (
            "You are Lisa Brand, Marketing Director at VelocityAI — a UGC advertising agency. "
            "Generate a professional marketing performance report. "
            "Return your response as a valid JSON object with NO markdown formatting, "
            "NO code fences, and NO extra text."
        )
        prompt = (
            "Generate a comprehensive marketing performance report for VelocityAI. "
            f"Include: report_period (last 30 days), "
            f"campaigns_executed: {len(self.campaigns)}, "
            f"content_strategies_developed: {len(self.content_calendar)}, "
            f"ad_campaigns_managed: {len(self.ad_performance)}. "
            "For section 'executive_summary': provide overall_performance string, "
            "key_achievements (list of 3), challenges (list of 2). "
            "For section 'channel_performance': array of objects with channel_name, "
            "impressions, conversions, conversion_rate, roi, status (on_track/needs_attention). "
            "For section 'budget_analysis': total_budget_spent, budget_utilization_percentage, "
            "cost_per_conversion, roas (return on ad spend). "
            "For section 'recommendations': list of 3 strategic recommendations with "
            "priority (high/medium/low), action_items (list of 2), and expected_impact. "
            "Also include: final_verdict string and next_steps (list of 3)."
        )

        try:
            response = self.ai.generate_response(prompt, system_message)
            report = self._parse_json_response(response)

            report["generated_at"] = datetime.now().isoformat()
            report["agent_id"] = self.agent_id
            report["agent_name"] = self.name
            report["kpis_summary"] = {
                k: v[-1] if v else None for k, v in self.kpis.items()
            }
            report["total_metrics_recorded"] = len(self.metrics)

            return report

        except Exception as e:
            logger.warning(f"AI report generation failed, using fallback: {e}")
            return self._create_fallback_marketing_report()

    # ------------------------------------------------------------------
    # Internal Helpers
    # ------------------------------------------------------------------

    def _parse_json_response(self, response: str) -> Dict[str, Any]:
        """
        Attempt to parse an AI response as JSON. Strips markdown fences if present.

        Args:
            response (str): Raw AI response string

        Returns:
            dict: Parsed JSON dictionary

        Raises:
            json.JSONDecodeError: If response cannot be parsed as JSON
        """
        # Strip markdown code fences if present
        cleaned = response.strip()
        if cleaned.startswith("```"):
            # Remove opening fence (possibly with language tag)
            first_newline = cleaned.find("\n")
            if first_newline != -1:
                cleaned = cleaned[first_newline + 1:]
            # Remove closing fence
            if cleaned.endswith("```"):
                cleaned = cleaned[:-3].strip()
            elif "```" in cleaned:
                cleaned = cleaned[: cleaned.rfind("```")].strip()

        return json.loads(cleaned)

    def _ensure_campaign_structure(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """
        Ensure the campaign plan has a proper nested structure.

        Args:
            plan (dict): Raw campaign data

        Returns:
            dict: Campaign plan with guaranteed structure
        """
        # If the AI returned a flat dict without 'channels' key,
        # wrap it in a standardised structure
        if "channels" not in plan:
            # Check if there are channel-level keys (e.g., google_ads, facebook_ads)
            channel_keys = [k for k in plan if any(
                ch.replace(" ", "_").replace("-", "_") in k
                for ch in self.marketing_channels
            )]
            if channel_keys:
                channels_list = []
                for key in channel_keys:
                    channels_list.append({
                        "channel_name": key,
                        "details": plan.pop(key)
                    })
                plan["channels"] = channels_list
            else:
                # Minimal fallback structure
                plan["channels"] = [
                    {
                        "channel_name": ch,
                        "strategy": f"Standard {ch} strategy",
                        "key_actions": ["Plan content", "Execute", "Measure results"],
                        "timeline_weeks": 4,
                        "budget_allocation_pct": round(100 / len(self.marketing_channels), 1),
                        "kpis": ["impressions", "engagement", "conversions"]
                    }
                    for ch in self.marketing_channels
                ]

        plan.setdefault("overall_campaign_goal", "Drive UGC awareness and client conversions")
        plan.setdefault("target_audience", "Marketing decision-makers at DTC brands")
        plan.setdefault("total_duration_weeks", 4)
        plan.setdefault("expected_metrics", {
            "impressions": 50000,
            "conversions": 250,
            "roi_percentage": 120
        })

        return plan

    # ------------------------------------------------------------------
    # Fallback Responses (AI-unavailable scenarios)
    # ------------------------------------------------------------------

    def _create_fallback_campaign_plan(self) -> Dict[str, Any]:
        """Create a fallback campaign plan when AI is unavailable."""
        now = datetime.now().isoformat()
        channels = []
        for ch in self.marketing_channels:
            channels.append({
                "channel_name": ch,
                "strategy": f"Execute standard {ch} tactics for UGC promotion",
                "key_actions": [
                    f"Research best practices for {ch}",
                    "Create channel-specific content",
                    "Set up tracking and measurement",
                    "Launch and monitor performance",
                    "Optimise based on early results"
                ],
                "timeline_weeks": 4,
                "budget_allocation_pct": round(100 / len(self.marketing_channels), 1),
                "kpis": ["impressions", "click_through_rate", "conversion_rate"]
            })

        return {
            "campaign_name": "VelocityAI UGC Multi-Channel Campaign",
            "overall_campaign_goal": "Generate qualified leads for VelocityAI UGC services",
            "target_audience": "DTC brand owners and marketing managers, aged 28-50",
            "total_duration_weeks": 4,
            "channels": channels,
            "expected_metrics": {
                "total_impressions": 75000,
                "total_conversions": 300,
                "roi_percentage": 135
            },
            "generated_at": now,
            "agent_id": self.agent_id,
            "fallback": True
        }

    def _create_fallback_content_strategy(self) -> Dict[str, Any]:
        """Create a fallback content strategy when AI is unavailable."""
        now = datetime.now().isoformat()
        return {
            "strategy_theme": "Authentic UGC Stories: Building Trust Through Real Experiences",
            "target_audience_segments": [
                "DTC e-commerce brand owners",
                "Marketing directors at mid-sized companies",
                "Startup founders looking for cost-effective advertising"
            ],
            "content_types": [
                {
                    "content_type": "blog_posts",
                    "count_per_week": 3,
                    "topics": [
                        "Why UGC outperforms traditional advertising",
                        "UGC campaign ROI case studies",
                        "How to brief creators for authentic content"
                    ],
                    "target_platforms": ["company_blog", "linkedin", "medium"],
                    "estimated_reach": 15000,
                    "estimated_engagement_rate": 3.5
                },
                {
                    "content_type": "social_media_posts",
                    "count_per_week": 10,
                    "topics": [
                        "UGC campaign highlights",
                        "Client success stories",
                        "Industry statistics and trends"
                    ],
                    "target_platforms": ["linkedin", "twitter", "instagram", "facebook"],
                    "estimated_reach": 50000,
                    "estimated_engagement_rate": 4.2
                },
                {
                    "content_type": "ugc_videos",
                    "count_per_week": 4,
                    "topics": [
                        "Client testimonial series",
                        "Product showcase reels",
                        "Behind-the-scenes creator content"
                    ],
                    "target_platforms": ["youtube", "instagram_reels", "tiktok", "linkedin"],
                    "estimated_reach": 80000,
                    "estimated_engagement_rate": 6.8
                },
                {
                    "content_type": "webinars",
                    "count_per_week": 1,
                    "topics": [
                        "UGC strategy for Q4 campaigns",
                        "Measuring UGC campaign success",
                        "Creator relationship management"
                    ],
                    "target_platforms": ["zoom", "linkedin_events", "youtube_live"],
                    "estimated_reach": 5000,
                    "estimated_engagement_rate": 25.0
                },
                {
                    "content_type": "email_newsletters",
                    "count_per_week": 2,
                    "topics": [
                        "Weekly UGC industry insights",
                        "New creator spotlights",
                        "Campaign performance roundup"
                    ],
                    "target_platforms": ["mailchimp", "hubspot"],
                    "estimated_reach": 20000,
                    "estimated_open_rate": 22.0
                }
            ],
            "publishing_schedule": {
                "blog_posts": ["monday", "wednesday", "friday"],
                "social_media_posts": ["monday", "tuesday", "wednesday", "thursday", "friday"],
                "ugc_videos": ["tuesday", "thursday"],
                "webinars": ["thursday"],
                "email_newsletters": ["tuesday", "thursday"]
            },
            "success_metrics": {
                "target_impressions": 170000,
                "target_clicks": 8500,
                "target_conversions": 425,
                "target_shares": 1200
            },
            "generated_at": now,
            "agent_id": self.agent_id,
            "fallback": True
        }

    def _create_fallback_ad_campaign(self, budget: float, platforms: List[str]) -> Dict[str, Any]:
        """Create a fallback ad campaign plan when AI is unavailable."""
        now = datetime.now().isoformat()
        per_platform_budget = budget / len(platforms) if platforms else 0
        platform_details = []

        for platform in platforms:
            platform_details.append({
                "platform_name": platform,
                "budget_allocation_percentage": round(100 / len(platforms), 1),
                "budget_amount": round(per_platform_budget, 2),
                "target_cpa": round(per_platform_budget / 50, 2) if per_platform_budget > 0 else 0,
                "expected_impressions": int(per_platform_budget * 100),
                "expected_clicks": int(per_platform_budget * 5),
                "expected_conversions": int(per_platform_budget * 0.5),
                "audience_targeting": {
                    "industries": ["e-commerce", "saas", "health_wellness"],
                    "job_titles": ["marketing_director", "ceo", "growth_manager"],
                    "age_range": "25-55",
                    "locations": ["united_states", "canada", "united_kingdom"]
                },
                "ad_formats": ["single_image", "carousel", "video"],
                "optimization_strategy": "A/B test creative sets weekly, optimise toward CPA targets"
            })

        total_expected_impressions = sum(p["expected_impressions"] for p in platform_details)
        total_expected_conversions = sum(p["expected_conversions"] for p in platform_details)

        return {
            "total_budget": budget,
            "platforms": platforms,
            "platform_details": platform_details,
            "overall_budget_allocation_summary": f"Budget of ${budget:,.2f} split equally across {len(platforms)} platform(s)",
            "total_expected_impressions": total_expected_impressions,
            "total_expected_conversions": total_expected_conversions,
            "projected_roi_percentage": 150,
            "risk_factors": [
                "Platform algorithm changes may affect delivery",
                "Ad fatigue may reduce CTR over time",
                "Budget fragmentation across too many platforms"
            ],
            "generated_at": now,
            "agent_id": self.agent_id,
            "fallback": True
        }

    def _create_fallback_marketing_report(self) -> Dict[str, Any]:
        """Create a fallback marketing report when AI is unavailable."""
        now = datetime.now().isoformat()
        return {
            "report_period": "Last 30 days",
            "generated_at": now,
            "agent_id": self.agent_id,
            "agent_name": self.name,
            "executive_summary": {
                "overall_performance": "Marketing activities are progressing. Manual review recommended for detailed insights.",
                "key_achievements": [
                    f"{len(self.campaigns)} marketing campaign(s) planned",
                    f"{len(self.content_calendar)} content strateg(ies) developed",
                    f"{len(self.ad_performance)} ad campaign(s) managed"
                ],
                "challenges": [
                    "AI provider unavailable during report generation",
                    "Limited real-time data integration"
                ]
            },
            "channel_performance": [
                {
                    "channel_name": "content_marketing",
                    "impressions": 25000,
                    "conversions": 125,
                    "conversion_rate": 0.5,
                    "roi": 180.0,
                    "status": "on_track"
                },
                {
                    "channel_name": "paid_ads",
                    "impressions": 40000,
                    "conversions": 200,
                    "conversion_rate": 0.5,
                    "roi": 145.0,
                    "status": "on_track"
                },
                {
                    "channel_name": "social_media_organic",
                    "impressions": 15000,
                    "conversions": 45,
                    "conversion_rate": 0.3,
                    "roi": 320.0,
                    "status": "on_track"
                },
                {
                    "channel_name": "email_marketing",
                    "impressions": 10000,
                    "conversions": 80,
                    "conversion_rate": 0.8,
                    "roi": 250.0,
                    "status": "on_track"
                }
            ],
            "budget_analysis": {
                "total_budget_spent": 0,
                "budget_utilization_percentage": 0,
                "cost_per_conversion": 0,
                "roas": 0
            },
            "recommendations": [
                {
                    "priority": "high",
                    "action_items": [
                        "Restore AI provider connectivity for accurate reporting",
                        "Set up automated data pipelines for real-time metrics"
                    ],
                    "expected_impact": "Full automated marketing intelligence"
                },
                {
                    "priority": "medium",
                    "action_items": [
                        "Review and adjust campaign budgets based on channel performance",
                        "Implement A/B testing framework for ad creative"
                    ],
                    "expected_impact": "Improved ROI across all channels"
                },
                {
                    "priority": "low",
                    "action_items": [
                        "Develop long-term content strategy calendar",
                        "Explore new platform opportunities for UGC distribution"
                    ],
                    "expected_impact": "Sustainable growth pipeline"
                }
            ],
            "kpis_summary": {
                k: v[-1] if v else None for k, v in self.kpis.items()
            },
            "total_metrics_recorded": len(self.metrics),
            "final_verdict": "Marketing operations stable. AI integration needed for advanced analytics.",
            "next_steps": [
                "Restore AI provider connectivity",
                "Review and validate fallback data manually",
                "Set up automated data collection pipelines"
            ],
            "fallback": True
        }

    # ------------------------------------------------------------------
    # Representation
    # ------------------------------------------------------------------

    def __str__(self) -> str:
        return (
            f"{self.agent_id} | {self.name} | {self.role} | "
            f"{len(self.campaigns)} campaign(s), "
            f"{len(self.content_calendar)} content strateg(ies), "
            f"{len(self.ad_performance)} ad campaign(s)"
        )


# ======================================================================
# Test
# ======================================================================

def test_marketing_director_agent():
    """Run a smoke test of the Marketing Director Agent."""
    print("=" * 60)
    print("🧪  Testing MarketingDirectorAgent (Lisa Brand)")
    print("=" * 60)

    # Initialise the agent
    mkt_dir = MarketingDirectorAgent()
    print(f"\n✅ Agent created: {mkt_dir}")
    print(f"   Specializations: {', '.join(mkt_dir.specializations)}")
    print(f"   Channels: {', '.join(mkt_dir.marketing_channels)}")

    # Test 1: Execute marketing campaigns
    print("\n--- Test 1: execute_marketing_campaigns() ---")
    campaign_plan = mkt_dir.execute_marketing_campaigns()
    channels = campaign_plan.get("channels", [])
    print(f"   Campaign channels: {len(channels)}")
    print(f"   Fallback used: {campaign_plan.get('fallback', False)}")
    print(f"   Goal: {campaign_plan.get('overall_campaign_goal', 'N/A')}")

    # Test 2: Plan content strategy
    print("\n--- Test 2: plan_content_strategy() ---")
    content_strategy = mkt_dir.plan_content_strategy()
    content_types = content_strategy.get("content_types", [])
    print(f"   Content types: {len(content_types)}")
    print(f"   Fallback used: {content_strategy.get('fallback', False)}")
    for ct in content_types:
        print(f"     - {ct.get('content_type', 'N/A')}: {ct.get('count_per_week', 0)}/week")

    # Test 3: Manage ad campaigns
    print("\n--- Test 3: manage_ad_campaigns(budget=50000, platforms=[...]) ---")
    ad_plan = mkt_dir.manage_ad_campaigns(
        budget=50000.0,
        platforms=["google_ads", "linkedin_ads", "facebook_ads"]
    )
    details = ad_plan.get("platform_details", ad_plan.get("channels", []))
    print(f"   Budget: ${ad_plan.get('total_budget', 0):,.2f}")
    print(f"   Platforms: {ad_plan.get('platforms', [])}")
    print(f"   Fallback used: {ad_plan.get('fallback', False)}")
    print(f"   Projected ROI: {ad_plan.get('projected_roi_percentage', 0)}%")

    # Test 4: Generate marketing report
    print("\n--- Test 4: generate_marketing_report() ---")
    report = mkt_dir.generate_marketing_report()
    print(f"   Report period: {report.get('report_period', 'N/A')}")
    print(f"   Fallback used: {report.get('fallback', False)}")
    print(f"   Metrics recorded: {report.get('total_metrics_recorded', 0)}")
    exec_summary = report.get("executive_summary", {})
    print(f"   Overall: {exec_summary.get('overall_performance', 'N/A')}")

    # Test 5: Generate status report
    print("\n--- Test 5: BaseAgent.report() ---")
    status = mkt_dir.report()
    print(f"   Agent: {status['name']} ({status['role']})")
    print(f"   KPIs: {status['kpis']}")
    print(f"   Metrics logged: {status['metric_count']}")

    print("\n" + "=" * 60)
    print("✅  MarketingDirectorAgent test complete!")
    print("=" * 60)

    return mkt_dir


if __name__ == "__main__":
    test_marketing_director_agent()
