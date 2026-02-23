import os
import re
from src.agents.llm_factory import LLMProvider
from src.agents.json_utils import extract_json
from langchain_core.messages import HumanMessage, SystemMessage
from typing import Dict, Any
import json


class TextAgent:
    """Agent responsible for detecting emails, phone numbers, and custom patterns in text using LLM"""
    
    def __init__(self):
        self.llm = LLMProvider.get_llm(temperature=0)
    
    def analyze(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze text to detect email addresses, phone numbers, and custom patterns
        """
        text = state.get("text", "")
        use_default_rules = state.get("use_default_rules", True)
        custom_rules = state.get("custom_rules", [])
        
        rules_applied = []
        
        # Default detection using LLM
        if use_default_rules:
            state = self._detect_default_patterns(state, text)
            rules_applied.extend(["default_email", "default_phone"])
        
        # Custom rule detection
        if custom_rules:
            state = self._detect_custom_patterns(state, text, custom_rules)
            rules_applied.extend([rule.get("id") for rule in custom_rules if rule.get("enabled", True)])
        
        state["rules_applied"] = rules_applied
        return state
    
    def _detect_default_patterns(self, state: Dict[str, Any], text: str) -> Dict[str, Any]:
        """Detect default patterns (email and phone) using LLM"""
        
        system_prompt = """You are a precise data detection agent.
Your job is to analyze text and detect:
1. Email addresses (any format)
2. Phone numbers (any format, including international)

Return ONLY a JSON object with this exact structure:
{
    "email_detected": true/false,
    "phone_detected": true/false,
    "details": "brief explanation of what was found"
}

Be thorough and accurate. Even partial or obfuscated emails/phones should be detected."""

        user_prompt = f"Analyze this text:\n\n{text}"
        
        try:
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=user_prompt)
            ]
            
            response = self.llm.invoke(messages)
            result = extract_json(response.content, "TextAgent")
            
            state["email_detected"] = result.get("email_detected", False)
            state["phone_detected"] = result.get("phone_detected", False)
            state["detection_details"] = result.get("details", "")
            
        except Exception as e:
            print(f"TextAgent default detection error: {e}")
            state["email_detected"] = False
            state["phone_detected"] = False
            state["detection_details"] = f"Error during detection: {str(e)}"
        
        return state
    
    def _detect_custom_patterns(self, state: Dict[str, Any], text: str, custom_rules: list) -> Dict[str, Any]:
        """Detect custom patterns using both regex and LLM"""
        
        custom_detections = {}
        
        for rule in custom_rules:
            if not rule.get("enabled", True):
                continue
            
            rule_id = rule.get("id")
            pattern = rule.get("pattern")
            
            # If regex pattern provided, try regex first
            if pattern:
                try:
                    match = re.search(pattern, text, re.IGNORECASE)
                    custom_detections[rule_id] = {
                        "detected": bool(match),
                        "method": "regex",
                        "details": f"Pattern match: {match.group(0) if match else 'none'}"
                    }
                    continue
                except Exception as e:
                    print(f"Regex error for rule {rule_id}: {e}")
            
            # Use LLM for detection if no pattern or regex failed
            try:
                detection = self._llm_detect_custom(text, rule)
                custom_detections[rule_id] = detection
            except Exception as e:
                print(f"LLM detection error for rule {rule_id}: {e}")
                custom_detections[rule_id] = {
                    "detected": False,
                    "method": "error",
                    "details": str(e)
                }
        
        state["custom_detections"] = custom_detections
        return state
    
    def _llm_detect_custom(self, text: str, rule: dict) -> dict:
        """Use LLM to detect custom pattern"""
        
        system_prompt = f"""You are a specialized detection agent.

Your task: Detect instances of "{rule.get('name')}" in text.

Rule description: {rule.get('description')}

Return ONLY a JSON object:
{{
    "detected": true/false,
    "details": "what you found or why nothing was found"
}}

Be precise and thorough."""

        user_prompt = f"Analyze this text for the specified pattern:\n\n{text}"
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ]
        
        response = self.llm.invoke(messages)
        result = extract_json(response.content, "TextAgent-custom")
        
        return {
            "detected": result.get("detected", False),
            "method": "llm",
            "details": result.get("details", "")
        }