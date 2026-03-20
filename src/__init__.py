"""AI Workflow Automation - Natural language → executable workflows."""

__version__ = "0.1.0"

from .parser import parse_workflow
from .executor import execute_workflow

__all__ = ["parse_workflow", "execute_workflow", "__version__"]
