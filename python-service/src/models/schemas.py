from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum


class ComplianceStatus(str, Enum):
    COMPLIANT = "COMPLIANT"
    NON_COMPLIANT = "NON_COMPLIANT"


class CustomRule(BaseModel):
    """Custom user-defined compliance rule"""
    id: str = Field(..., description="Unique rule identifier (e.g., 'no_ssn', 'no_credit_cards')")
    name: str = Field(..., description="Human-readable rule name")
    description: str = Field(..., description="What this rule detects")
    pattern: Optional[str] = Field(None, description="Optional regex pattern for detection")
    enabled: bool = Field(True, description="Whether this rule is active")


class AnalysisRequest(BaseModel):
    text: str
    custom_rules: Optional[List[CustomRule]] = Field(
        None, 
        description="Optional custom compliance rules to apply in addition to default rules"
    )
    use_default_rules: bool = Field(
        True,
        description="Whether to use default rules (email/phone detection). Set to False to use only custom rules."
    )


class ComplianceResponse(BaseModel):
    status: ComplianceStatus
    violations: List[str]
    confidence: float
    explanation: str
    rules_applied: List[str] = Field(
        default_factory=list,
        description="List of rule IDs that were checked"
    )


class AgentState(BaseModel):
    text: str
    email_detected: bool = False
    phone_detected: bool = False
    custom_detections: Dict[str, Any] = {}
    violations: List[str] = []
    confidence: float = 0.0
    explanation: str = ""
    status: Optional[ComplianceStatus] = None
    custom_rules: List[CustomRule] = []
    use_default_rules: bool = True
    rules_applied: List[str] = []
    
    class Config:
        arbitrary_types_allowed = True