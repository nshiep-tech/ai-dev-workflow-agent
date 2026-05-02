"""
Planning Agent - Decomposes high-level requirements into structured dev tasks
Uses long-chain reasoning to handle complex multi-module dependencies
"""

import json
from typing import Any
from utils.llm_client import call_llm
from utils.logger import setup_logger

logger = setup_logger(__name__)

PLANNING_PROMPT = """You are a senior software architect. 
Analyze the following development task and decompose it into specific, actionable subtasks.

Task: {task}

Return a JSON object with this structure:
{{
  "summary": "brief summary of the overall goal",
  "tasks": [
    {{
      "id": "task_1",
      "title": "task title",
      "description": "detailed description",
      "files_to_create": ["list of files"],
      "dependencies": ["task_ids this depends on"]
    }}
  ],
  "estimated_complexity": "low|medium|high"
}}

Think step by step. Consider edge cases, error handling, and testability.
"""


class PlanningAgent:
    def __init__(self, model: str = "claude-sonnet-4-20250514"):
        self.model = model

    def decompose(self, task: str) -> dict[str, Any]:
        """
        Decompose a development task into structured subtasks.
        
        Args:
            task: Natural language task description
            
        Returns:
            Structured plan with subtasks and dependencies
        """
        logger.info(f"Planning agent decomposing: {task[:80]}...")
        
        prompt = PLANNING_PROMPT.format(task=task)
        response = call_llm(prompt, model=self.model)
        
        try:
            plan = json.loads(response)
        except json.JSONDecodeError:
            # Fallback: extract JSON from response
            import re
            match = re.search(r'\{.*\}', response, re.DOTALL)
            plan = json.loads(match.group()) if match else {"tasks": [], "summary": task}
        
        logger.info(f"Plan generated: {plan.get('summary', 'N/A')}")
        return plan
