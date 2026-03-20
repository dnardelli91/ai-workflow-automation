"""
Workflow executor - runs workflow definitions.
"""
import asyncio
import json
from typing import Dict, Any, List, Optional
from datetime import datetime

from .integrations import get_integration


class WorkflowExecutor:
    """Execute workflow definitions."""
    
    def __init__(self):
        self.results = []
    
    async def execute(self, workflow: Dict[str, Any], context: Optional[Dict] = None) -> Dict[str, Any]:
        """Execute a workflow with given context."""
        context = context or {}
        workflow_name = workflow.get("name", "unnamed")
        
        results = {
            "workflow": workflow_name,
            "started_at": datetime.utcnow().isoformat(),
            "steps": [],
            "success": True,
            "error": None
        }
        
        steps = workflow.get("steps", [])
        
        for i, step in enumerate(steps):
            step_result = await self._execute_step(step, context, i)
            results["steps"].append(step_result)
            
            if not step_result["success"]:
                results["success"] = False
                results["error"] = f"Step {i+1} failed: {step_result.get('error')}"
                break
            
            # Pass output to next step context
            if step_result.get("output"):
                context.update(step_result["output"])
        
        results["completed_at"] = datetime.utcnow().isoformat()
        
        return results
    
    async def _execute_step(self, step: Dict, context: Dict, index: int) -> Dict[str, Any]:
        """Execute a single workflow step."""
        integration_name = step.get("integration")
        action = step.get("action", "execute")
        config = step.get("config", {})
        
        result = {
            "step": index + 1,
            "integration": integration_name,
            "action": action,
            "success": False,
            "output": None,
            "error": None
        }
        
        try:
            # Get integration handler
            handler = get_integration(integration_name)
            if not handler:
                result["error"] = f"Unknown integration: {integration_name}"
                return result
            
            # Execute action
            if asyncio.iscoroutinefunction(handler):
                output = await handler(action, config, context)
            else:
                output = handler(action, config, context)
            
            result["success"] = True
            result["output"] = output
            
        except Exception as e:
            result["error"] = str(e)
        
        return result


async def execute_workflow(workflow: Dict[str, Any], context: Optional[Dict] = None) -> Dict[str, Any]:
    """Convenience function for executing workflows."""
    executor = WorkflowExecutor()
    return await executor.execute(workflow, context)


if __name__ == "__main__":
    # Test
    test_workflow = {
        "name": "test-workflow",
        "steps": [
            {"integration": "http", "action": "fetch", "config": {"url": "https://httpbin.org/json"}}
        ]
    }
    
    import asyncio
    result = asyncio.run(execute_workflow(test_workflow))
    print(json.dumps(result, indent=2))
