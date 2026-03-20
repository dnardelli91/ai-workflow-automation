"""
Main FastAPI application for AI Workflow Automation.
"""
import os
import asyncio
from typing import Dict, Any, Optional
from pydantic import BaseModel

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from .parser import parse_workflow
from .executor import execute_workflow

app = FastAPI(
    title="AI Workflow Automation",
    description="Natural language → executable workflows",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Request/Response models
class CreateWorkflowRequest(BaseModel):
    description: str
    name: Optional[str] = None


class ExecuteWorkflowRequest(BaseModel):
    workflow: Dict[str, Any]
    context: Optional[Dict[str, Any]] = None


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "AI Workflow Automation",
        "version": "0.1.0",
        "status": "running"
    }


@app.get("/health")
async def health():
    """Health check."""
    return {"status": "healthy"}


@app.get("/integrations")
async def list_integrations():
    """List available integrations."""
    from .integrations import list_integrations as _list
    return {"integrations": _list()}


@app.post("/parse")
async def parse_description(request: CreateWorkflowRequest):
    """
    Parse a natural language description into a workflow.
    
    Example:
    {
      "description": "Every time a new lead signs up in Typeform, add to Google Sheets and send Slack welcome"
    }
    """
    try:
        workflow = parse_workflow(request.description)
        if request.name:
            workflow["name"] = request.name
        return {"workflow": workflow}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/execute")
async def run_workflow(request: ExecuteWorkflowRequest):
    """
    Execute a workflow with optional context.
    
    Example:
    {
      "workflow": {
        "name": "test",
        "steps": [{"integration": "http", "action": "fetch", "config": {"url": "https://example.com"}}]
      },
      "context": {}
    }
    """
    try:
        result = await execute_workflow(request.workflow, request.context)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/create-and-execute")
async def create_and_execute(request: CreateWorkflowRequest):
    """
    Parse description and execute in one call.
    """
    try:
        # Parse
        workflow = parse_workflow(request.description)
        if request.name:
            workflow["name"] = request.name
        
        # Execute
        result = await execute_workflow(workflow)
        
        return {
            "workflow": workflow,
            "execution": result
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
