"""CLI entry point for AI Workflow Automation."""
import sys
import json
import asyncio

from src.parser import parse_workflow
from src.executor import execute_workflow


def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("  ai-workflow parse <description>")
        print("  ai-workflow execute <workflow.json>")
        print("  ai-workflow run <description>")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "parse":
        desc = " ".join(sys.argv[2:])
        result = parse_workflow(desc)
        print(json.dumps(result, indent=2))
    
    elif command == "execute":
        if len(sys.argv) < 3:
            print("Usage: ai-workflow execute <workflow.json>")
            sys.exit(1)
        
        with open(sys.argv[2]) as f:
            workflow = json.load(f)
        
        result = asyncio.run(execute_workflow(workflow))
        print(json.dumps(result, indent=2))
    
    elif command == "run":
        desc = " ".join(sys.argv[2:])
        
        # Parse and execute
        workflow = parse_workflow(desc)
        print(f"Parsed workflow: {workflow['name']}")
        print(json.dumps(workflow, indent=2))
        
        print("\nExecuting...")
        result = asyncio.run(execute_workflow(workflow))
        print(json.dumps(result, indent=2))
    
    else:
        print(f"Unknown command: {command}")
        sys.exit(1)


if __name__ == "__main__":
    main()
