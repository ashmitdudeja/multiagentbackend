from langgraph.graph import StateGraph, END
from typing import Dict, Any, TypedDict
from src.agents.text_agent import TextAgent
from src.agents.policy_agent import PolicyAgent
from src.agents.decision_agent import DecisionAgent


class ComplianceState(TypedDict):
    """State structure for the compliance checking workflow"""
    text: str
    email_detected: bool
    phone_detected: bool
    custom_detections: dict
    violations: list
    confidence: float
    explanation: str
    status: str
    detection_details: str
    policy_explanation: str
    custom_rules: list
    use_default_rules: bool
    rules_applied: list


class ComplianceWorkflow:
    """LangGraph-based multi-agent compliance checking workflow"""
    
    def __init__(self):
        self.text_agent = TextAgent()
        self.policy_agent = PolicyAgent()
        self.decision_agent = DecisionAgent()
        self.graph = self._build_graph()
    
    def _build_graph(self) -> StateGraph:
        """
        Build the agent workflow graph
        
        Flow: Text Detection → Policy Evaluation → Decision Making
        """
        workflow = StateGraph(ComplianceState)
        
        # Add nodes (agents)
        workflow.add_node("detect_text", self._detect_node)
        workflow.add_node("evaluate_policy", self._evaluate_node)
        workflow.add_node("make_decision", self._decide_node)
        
        # Define edges (flow)
        workflow.set_entry_point("detect_text")
        workflow.add_edge("detect_text", "evaluate_policy")
        workflow.add_edge("evaluate_policy", "make_decision")
        workflow.add_edge("make_decision", END)
        
        return workflow.compile()
    
    def _detect_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Text detection node"""
        print("→ Executing Text Agent")
        return self.text_agent.analyze(state)
    
    def _evaluate_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Policy evaluation node"""
        print("→ Executing Policy Agent")
        return self.policy_agent.evaluate(state)
    
    def _decide_node(self, state: Dict[str, Any]) -> Dict[str, Any]:
        """Decision making node"""
        print("→ Executing Decision Agent")
        return self.decision_agent.decide(state)
    
    def run(self, text: str, custom_rules: list = None, use_default_rules: bool = True) -> Dict[str, Any]:
        """
        Execute the complete compliance checking workflow
        
        Args:
            text: Input text to analyze
            custom_rules: Optional list of custom compliance rules
            use_default_rules: Whether to apply default email/phone rules
            
        Returns:
            Final state with compliance decision
        """
        initial_state = {
            "text": text,
            "email_detected": False,
            "phone_detected": False,
            "custom_detections": {},
            "violations": [],
            "confidence": 0.0,
            "explanation": "",
            "status": "",
            "detection_details": "",
            "policy_explanation": "",
            "custom_rules": custom_rules or [],
            "use_default_rules": use_default_rules,
            "rules_applied": []
        }
        
        print(f"\n{'='*60}")
        print("Starting Compliance Analysis Workflow")
        if custom_rules:
            print(f"Custom Rules: {len(custom_rules)} rules provided")
        print(f"Default Rules: {'Enabled' if use_default_rules else 'Disabled'}")
        print(f"{'='*60}")
        
        result = self.graph.invoke(initial_state)
        
        print(f"{'='*60}")
        print(f"Workflow Complete: {result.get('status')}")
        print(f"Rules Applied: {', '.join(result.get('rules_applied', []))}")
        print(f"{'='*60}\n")
        
        return result