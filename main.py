"""
AI Dev Workflow Agent - Main Entry Point
Multi-agent pipeline for automated software development
"""

import argparse
import json
from agents.planning_agent import PlanningAgent
from agents.coding_agent import CodingAgent
from agents.review_agent import ReviewAgent
from agents.testing_agent import TestingAgent
from utils.logger import setup_logger

logger = setup_logger(__name__)


def run_pipeline(task: str, output_dir: str = "./output") -> dict:
    """
    Run the full multi-agent development pipeline.
    
    Args:
        task: Natural language description of the development task
        output_dir: Directory to write generated files
    
    Returns:
        Pipeline result with generated files and test results
    """
    logger.info(f"🚀 Starting AI Dev Pipeline for task: {task}")
    
    # Stage 1: Planning Agent
    logger.info("📋 Stage 1: Planning Agent analyzing requirements...")
    planner = PlanningAgent()
    plan = planner.decompose(task)
    logger.info(f"   ✅ Generated {len(plan['tasks'])} subtasks")

    # Stage 2: Coding Agent
    logger.info("💻 Stage 2: Coding Agent generating implementation...")
    coder = CodingAgent()
    code_output = coder.implement(plan)
    logger.info(f"   ✅ Generated {len(code_output['files'])} files")

    # Stage 3: Review Agent
    logger.info("🔍 Stage 3: Review Agent checking code quality...")
    reviewer = ReviewAgent()
    review_result = reviewer.review(code_output)
    if review_result["issues"]:
        logger.warning(f"   ⚠️  Found {len(review_result['issues'])} issues, auto-fixing...")
        code_output = coder.fix(code_output, review_result["issues"])
    else:
        logger.info("   ✅ Code review passed with no issues")

    # Stage 4: Testing Agent
    logger.info("🧪 Stage 4: Testing Agent generating and running tests...")
    tester = TestingAgent()
    test_result = tester.run(code_output)
    logger.info(f"   ✅ {test_result['passed']}/{test_result['total']} tests passed")

    # Write output files
    _write_output(code_output, output_dir)

    result = {
        "task": task,
        "plan": plan,
        "files_generated": len(code_output["files"]),
        "tests_passed": test_result["passed"],
        "tests_total": test_result["total"],
        "success": test_result["passed"] == test_result["total"],
    }

    logger.info("🎉 Pipeline complete!")
    logger.info(json.dumps(result, indent=2))
    return result


def _write_output(code_output: dict, output_dir: str):
    import os
    os.makedirs(output_dir, exist_ok=True)
    for file in code_output["files"]:
        path = os.path.join(output_dir, file["path"])
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w") as f:
            f.write(file["content"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AI Dev Workflow Agent")
    parser.add_argument("--task", type=str, required=True, help="Development task description")
    parser.add_argument("--output", type=str, default="./output", help="Output directory")
    args = parser.parse_args()

    run_pipeline(task=args.task, output_dir=args.output)
