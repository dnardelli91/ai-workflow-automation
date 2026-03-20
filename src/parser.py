"""
AI Workflow Automation - Core NL Parser
Converts natural language descriptions to executable workflow JSON.
"""
import json
import re
from typing import Dict, Any, List, Optional

# Integration keywords mapping
INTEGRATION_KEYWORDS = {
    "typeform": "typeform",
    "google sheets": "google_sheets",
    "google sheet": "google_sheets",
    "slack": "slack",
    "email": "email",
    "gmail": "email",
    "webhook": "webhook",
    "http": "http",
    "api": "http",
    "discord": "discord",
    "telegram": "telegram",
    "zapier": "zapier",
    "notion": "notion",
    "airtable": "airtable",
    "csv": "csv",
    "sheets": "google_sheets",
}

# Action keywords
ACTION_KEYWORDS = {
    "add": "create",
    "create": "create",
    "send": "send",
    "notify": "send",
    "post": "post",
    "get": "fetch",
    "fetch": "fetch",
    "update": "update",
    "delete": "delete",
    "remove": "delete",
}

# Trigger keywords
TRIGGER_KEYWORDS = {
    "every time": "webhook",
    "when": "webhook",
    "whenever": "webhook",
    "on": "schedule",
    "schedule": "schedule",
    "daily": "schedule",
    "hourly": "schedule",
}


class WorkflowParser:
    """Parse natural language into workflow definitions."""
    
    def __init__(self, openai_client=None):
        self.ai_client = openai_client
    
    def parse(self, description: str) -> Dict[str, Any]:
        """
        Parse a natural language description into a workflow.
        
        Example input:
        "Every time a new lead signs up in Typeform, add to Google Sheets and send Slack welcome"
        """
        description = description.strip()
        
        # Try AI-based parsing first
        if self.ai_client:
            return self._parse_ai(description)
        
        # Fallback to rule-based parsing
        return self._parse_rules(description)
    
    def _parse_ai(self, description: str) -> Dict[str, Any]:
        """Use AI to parse complex descriptions."""
        # Placeholder for OpenAI integration
        # Would use function calling to generate structured output
        return {
            "name": "AI-generated workflow",
            "description": description,
            "trigger": {"type": "webhook"},
            "steps": []
        }
    
    def _parse_rules(self, description: str) -> Dict[str, Any]:
        """Rule-based parsing for common patterns."""
        workflow = {
            "name": self._extract_name(description),
            "description": description,
            "trigger": self._extract_trigger(description),
            "steps": self._extract_steps(description),
            "version": "1.0"
        }
        
        return workflow
    
    def _extract_name(self, text: str) -> str:
        """Extract workflow name from description."""
        # Use first few words as name
        words = text.split()[:4]
        return "-".join(words).lower().replace(",", "").replace("'", "")
    
    def _extract_trigger(self, text: str) -> Dict[str, Any]:
        """Extract trigger configuration."""
        text_lower = text.lower()
        
        for keyword, trigger_type in TRIGGER_KEYWORDS.items():
            if keyword in text_lower:
                return {
                    "type": trigger_type,
                    "config": {}
                }
        
        # Default to webhook
        return {"type": "webhook", "config": {}}
    
    def _extract_steps(self, text: str) -> List[Dict[str, Any]]:
        """Extract action steps from description."""
        steps = []
        
        # Split by "and", "then", ","
        connectors = [" and ", " then ", ", ", " after that "]
        parts = [text]
        for conn in connectors:
            new_parts = []
            for part in parts:
                new_parts.extend(part.split(conn))
            parts = new_parts
        
        for part in parts:
            part = part.strip()
            if not part or part.lower().startswith("every") or part.lower().startswith("when"):
                continue
            
            step = self._parse_step(part)
            if step:
                steps.append(step)
        
        return steps
    
    def _parse_step(self, text: str) -> Optional[Dict[str, Any]]:
        """Parse a single action step."""
        text_lower = text.lower()
        
        # Detect integration
        integration = None
        for keyword, integ in INTEGRATION_KEYWORDS.items():
            if keyword in text_lower:
                integration = integ
                break
        
        if not integration:
            return None
        
        # Detect action
        action = "execute"
        for keyword, act in ACTION_KEYWORDS.items():
            if keyword in text_lower:
                action = act
                break
        
        return {
            "integration": integration,
            "action": action,
            "config": {
                "description": text
            }
        }


def parse_workflow(description: str) -> Dict[str, Any]:
    """Convenience function for parsing workflows."""
    parser = WorkflowParser()
    return parser.parse(description)


if __name__ == "__main__":
    # CLI test
    import sys
    if len(sys.argv) > 1:
        desc = " ".join(sys.argv[1:])
        result = parse_workflow(desc)
        print(json.dumps(result, indent=2))
    else:
        print("Usage: python -m src.parser <description>")
