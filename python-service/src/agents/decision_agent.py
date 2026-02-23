import os
from src.agents.llm_factory import LLMProvider
from src.agents.json_utils import extract_json
from langchain_core.messages import HumanMessage, SystemMessage
from typing import Dict, Any
import json


class DecisionAgent:
    """Agent responsible for making final compliance decision with explanation"""
    
    def __init__(self):
        self.llm = LLMProvider.get_llm(temperature=0)
    
    def decide(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Make final compliance decision and generate human-readable explanation
        """
        violations = state.get("violations", [])
        confidence = state.get("confidence", 0.0)
        detection_details = state.get("detection_details", "")
        policy_explanation = state.get("policy_explanation", "")
        
        system_prompt = """You are a compliance decision agent.

Your job is to:
1. Determine final status: COMPLIANT or NON_COMPLIANT
2. Generate a clear, human-readable explanation for business users

Rules:
- If there are ANY violations → Status is NON_COMPLIANT
- If there are NO violations → Status is COMPLIANT

Return ONLY a JSON object with this exact structure:
{
    "status": "COMPLIANT" or "NON_COMPLIANT",
    "explanation": "Clear explanation for business users including what was found and why it matters"
}

The explanation should be professional, clear, and actionable."""

        user_prompt = f"""Make final decision:

Violations found: {violations}
Confidence: {confidence}
Detection details: {detection_details}
Policy context: {policy_explanation}

Generate final status and explanation."""

        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            
            response = self.llm.invoke(messages)
            result = extract_json(response.content, "DecisionAgent")
            
            state["status"] = result.get("status", "NON_COMPLIANT" if violations else "COMPLIANT")
            state["explanation"] = result.get("explanation", "")
            
        except Exception as e:
            print(f"DecisionAgent error: {e}")
            # Safe fallback
            if violations:
                state["status"] = "NON_COMPLIANT"
                state["explanation"] = f"Non-compliant: {', '.join(violations)}. Personal identifiable information detected in content."
            else:
                state["status"] = "COMPLIANT"
                state["explanation"] = "Compliant: No personal identifiable information (email or phone) detected in content."
        
        return state