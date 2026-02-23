from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from src.models.schemas import AnalysisRequest, ComplianceResponse, ComplianceStatus
from src.graph.workflow import ComplianceWorkflow
from src.agents.llm_factory import LLMProvider
import os

app = FastAPI(
    title="AI Compliance Service",
    description="Multi-agent LLM-powered compliance checking service with custom rule support",
    version="2.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize workflow
workflow = ComplianceWorkflow()


@app.get("/")
async def root():
    llm_info = LLMProvider.get_provider_info()
    
    return {
        "service": "AI Compliance Service",
        "status": "running",
        "version": "2.0.0",
        "llm_provider": llm_info['provider'],
        "llm_model": llm_info['model'],
        "llm_configured": llm_info['configured'],
        "features": [
            "Default rules: Email and Phone detection",
            "Custom user-defined rules",
            "LLM-based detection",
            "Regex pattern support"
        ],
        "supported_providers": llm_info['supported_providers']
    }


@app.get("/health")
async def health():
    """Health check endpoint"""
    llm_info = LLMProvider.get_provider_info()
    
    return {
        "status": "healthy",
        "llm_provider": llm_info['provider'],
        "llm_configured": llm_info['configured']
    }


@app.post("/analyze", response_model=ComplianceResponse)
async def analyze_text(request: AnalysisRequest):
    """
    Analyze text for compliance using multi-agent workflow
    
    This endpoint orchestrates three AI agents:
    1. Text Agent - Detects emails, phones, and custom patterns
    2. Policy Agent - Evaluates violations (default + custom rules)
    3. Decision Agent - Makes final compliance decision
    
    Request body can include:
    - text: The text to analyze (required)
    - custom_rules: List of custom compliance rules (optional)
    - use_default_rules: Whether to use email/phone detection (default: true)
    
    Example with custom rules:
    {
        "text": "SSN: 123-45-6789",
        "use_default_rules": true,
        "custom_rules": [
            {
                "id": "no_ssn",
                "name": "Social Security Number",
                "description": "Detects US Social Security Numbers",
                "pattern": "\\\\d{3}-\\\\d{2}-\\\\d{4}",
                "enabled": true
            }
        ]
    }
    """
    try:
        if not request.text or len(request.text.strip()) == 0:
            raise HTTPException(status_code=400, detail="Text cannot be empty")
        
        # Convert Pydantic models to dicts for workflow
        custom_rules_dict = [
            rule.model_dump() for rule in (request.custom_rules or [])
        ]
        
        # Run the multi-agent workflow
        result = workflow.run(
            text=request.text,
            custom_rules=custom_rules_dict,
            use_default_rules=request.use_default_rules
        )
        
        # Format response
        response = ComplianceResponse(
            status=ComplianceStatus(result["status"]),
            violations=result.get("violations", []),
            confidence=result.get("confidence", 0.0),
            explanation=result.get("explanation", ""),
            rules_applied=result.get("rules_applied", [])
        )
        
        return response
        
    except Exception as e:
        print(f"Analysis error: {e}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)