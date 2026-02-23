import os
from src.agents.llm_factory import LLMProvider
from src.agents.json_utils import extract_json
from langchain_core.messages import HumanMessage, SystemMessage
from typing import Dict, Any
import json


class PolicyAgent:
    """Agent responsible for evaluating compliance based on detection results and custom rules"""
    
    def __init__(self):
        self.llm = LLMProvider.get_llm(temperature=0)
    
    def evaluate(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Evaluate compliance based on default and custom rule detections
        """
        email_detected = state.get("email_detected", False)
        phone_detected = state.get("phone_detected", False)
        custom_detections = state.get("custom_detections", {})
        custom_rules = state.get("custom_rules", [])
        use_default_rules = state.get("use_default_rules", True)
        
        # Build comprehensive detection summary
        detection_summary = self._build_detection_summary(
            email_detected, 
            phone_detected, 
            custom_detections, 
            custom_rules,
            use_default_rules
        )
        
        # Use LLM to evaluate
        system_prompt = """You are a compliance policy evaluation agent.

DEFAULT COMPLIANCE RULES (if enabled):
- If an EMAIL is detected → This is a violation
- If a PHONE NUMBER is detected → This is a violation

CUSTOM RULES:
- Each custom rule detection is also a violation if detected

Your job is to:
1. Identify all violations based on detections
2. Assess confidence in the violations (0.0 to 1.0)
3. Provide a brief policy explanation

Return ONLY a JSON object with this exact structure:
{
    "violations": ["list of violation descriptions"],
    "confidence": 0.0-1.0,
    "policy_explanation": "brief explanation"
}"""

        user_prompt = f"""Evaluation input:

{detection_summary}

Apply the compliance rules and return your evaluation."""

        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            
            response = self.llm.invoke(messages)
            result = extract_json(response.content, "PolicyAgent")
            
            state["violations"] = result.get("violations", [])
            state["confidence"] = result.get("confidence", 0.9)
            state["policy_explanation"] = result.get("policy_explanation", "")
            
        except Exception as e:
            print(f"PolicyAgent error: {e}")
            # Safe fallback based on simple logic
            violations = []
            
            if use_default_rules:
                if email_detected:
                    violations.append("Email address detected")
                if phone_detected:
                    violations.append("Phone number detected")
            
            # Add custom rule violations
            for rule_id, detection in custom_detections.items():
                if detection.get("detected"):
                    rule_name = self._get_rule_name(rule_id, custom_rules)
                    violations.append(f"{rule_name} detected")
            
            state["violations"] = violations
            state["confidence"] = 0.85 if violations else 0.95
            state["policy_explanation"] = f"Fallback evaluation: {len(violations)} violations found"
        
        return state
    
    def _build_detection_summary(self, email: bool, phone: bool, custom: dict, rules: list, use_default: bool) -> str:
        """Build a summary of all detections for LLM evaluation"""
        
        lines = []
        
        if use_default:
            lines.append("DEFAULT RULES:")
            lines.append(f"- Email detected: {email}")
            lines.append(f"- Phone number detected: {phone}")
        else:
            lines.append("DEFAULT RULES: Disabled")
        
        if custom:
            lines.append("\nCUSTOM RULES:")
            for rule_id, detection in custom.items():
                rule_name = self._get_rule_name(rule_id, rules)
                detected = detection.get("detected", False)
                details = detection.get("details", "")
                lines.append(f"- {rule_name} ({rule_id}): {detected}")
                if details:
                    lines.append(f"  Details: {details}")
        
        return "\n".join(lines)
    
    def _get_rule_name(self, rule_id: str, rules: list) -> str:
        """Get rule name from rule ID"""
        for rule in rules:
            if rule.get("id") == rule_id:
                return rule.get("name", rule_id)
        return rule_id