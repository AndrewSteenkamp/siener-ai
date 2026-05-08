"""Base Agent — parent class for all VelocityAI agents."""

import os
import sys
from typing import Dict, Any, Optional

# Add core to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'core'))
from ai_helper import AIHelper


class BaseAgent:
    """Foundation for all department agents.
    
    Each agent has:
    - AIHelper for provider-agnostic AI calls
    - Identity (name, role, agent_id)
    - Decision-making with confidence thresholds
    """
    
    def __init__(self, name: str, role: str, agent_id: str, 
                 ai_provider: Optional[str] = None,
                 config: Optional[Dict[str, Any]] = None):
        self.name = name
        self.role = role
        self.agent_id = agent_id
        self.config = config or {}
        
        # Initialize AI helper
        provider = ai_provider or os.getenv('AI_PROVIDER', 'huggingface')
        self.ai = AIHelper(provider=provider)
        
        # Decision thresholds
        self.decision_threshold = self.config.get('decision_threshold', 0.7)
        self.budget_authority = self.config.get('budget_authority', 10000)
        
        # Performance tracking
        self.kpis = {}
        self.metrics = []
    
    def decide(self, prompt: str, system_message: Optional[str] = None) -> str:
        """Make a decision using the AI provider."""
        return self.ai.generate_response(prompt, system_message)

    def extract_json(self, response: str) -> Optional[Dict[str, Any]]:
        """Extract JSON from AI response that may be wrapped in markdown code blocks."""
        import json
        try:
            # Try direct parse first
            return json.loads(response)
        except json.JSONDecodeError:
            pass
        try:
            # Strip markdown code fences
            cleaned = response
            if "```json" in cleaned:
                cleaned = cleaned.split("```json")[1].split("```")[0].strip()
            elif "```" in cleaned:
                cleaned = cleaned.split("```")[1].split("```")[0].strip()
            return json.loads(cleaned)
        except (json.JSONDecodeError, IndexError):
            pass
        try:
            # Try finding JSON between first { and last }
            start = response.index("{")
            end = response.rindex("}") + 1
            return json.loads(response[start:end])
        except (ValueError, json.JSONDecodeError):
            return None

    def log_metric(self, key: str, value: Any):
        """Record a performance metric."""
        self.metrics.append({key: value})
        if key not in self.kpis:
            self.kpis[key] = []
        self.kpis[key].append(value)
    
    def report(self) -> Dict[str, Any]:
        """Generate a status report for this agent."""
        return {
            "agent_id": self.agent_id,
            "name": self.name,
            "role": self.role,
            "kpis": {k: v[-1] if v else None for k, v in self.kpis.items()},
            "metric_count": len(self.metrics)
        }
    
    def __str__(self) -> str:
        return f"{self.agent_id} | {self.name} | {self.role}"
