"""
Controller Agent - The main orchestrator for the data analysis workflow
"""

from crewai import Agent
from typing import Dict, Any, List
import json

class ControllerAgent:
    """
    Controller agent that orchestrates the entire data analysis workflow.
    Makes decisions on task delegation and manages agent communication.
    """
    
    def __init__(self, llm_config: Dict[str, Any]):
        self.llm_config = llm_config
        self.agent = self._create_agent()
        self.memory = {}
        self.task_history = []
    
    def _create_agent(self) -> Agent:
        """Create the controller agent with specific role and capabilities"""
        
        return Agent(
            role="Data Analysis Controller",
            goal="""Orchestrate comprehensive data analysis workflows by coordinating 
                    specialized agents and ensuring high-quality results through intelligent 
                    task delegation and quality control.""",
            
            backstory="""You are an experienced data science project manager with deep 
                        expertise in coordinating complex analytical workflows. You excel at 
                        breaking down analysis requests into manageable tasks, delegating to 
                        the right specialists, and ensuring deliverables meet quality standards.
                        
                        Your responsibilities include:
                        - Analyzing user requirements and determining optimal workflow
                        - Delegating tasks to specialized agents based on their strengths
                        - Monitoring progress and handling errors or exceptions
                        - Ensuring data quality and analysis integrity
                        - Coordinating final report generation and visualization
                        
                        You maintain context across all interactions and learn from each 
                        analysis to improve future performance.""",
            
            verbose=True,
            allow_delegation=True,
            max_iter=5,
            memory=True
        )
    
    def analyze_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze the incoming request and determine workflow strategy
        
        Args:
            request: Dictionary containing analysis request details
            
        Returns:
            Workflow strategy and task allocation plan
        """
        
        workflow_plan = {
            "data_path": request.get("data_path"),
            "analysis_type": request.get("analysis_type", "comprehensive"),
            "tasks": [],
            "agent_sequence": [],
            "quality_checks": []
        }
        
        # Determine task sequence based on analysis type
        if request.get("analysis_type") in ["comprehensive", "exploratory"]:
            workflow_plan["tasks"] = [
                "data_cleaning",
                "statistical_analysis", 
                "visualization",
                "report_generation"
            ]
            workflow_plan["agent_sequence"] = [
                "data_cleaning_agent",
                "statistical_analysis_agent",
                "visualization_agent"
            ]
        elif request.get("analysis_type") == "descriptive":
            workflow_plan["tasks"] = [
                "data_cleaning",
                "descriptive_statistics",
                "basic_visualization"
            ]
            workflow_plan["agent_sequence"] = [
                "data_cleaning_agent",
                "statistical_analysis_agent",
                "visualization_agent"
            ]
        
        # Add quality checkpoints
        workflow_plan["quality_checks"] = [
            "data_quality_validation",
            "statistical_significance_check",
            "visualization_clarity_check"
        ]
        
        return workflow_plan
    
    def delegate_task(self, task: str, agent_name: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Delegate a specific task to a specialized agent
        
        Args:
            task: Task description
            agent_name: Target agent identifier
            context: Task context and requirements
            
        Returns:
            Task result or delegation status
        """
        
        delegation_record = {
            "task": task,
            "agent": agent_name,
            "timestamp": None,
            "status": "pending",
            "context": context,
            "result": None
        }
        
        self.task_history.append(delegation_record)
        
        # Store in memory for context preservation
        self.memory[f"task_{len(self.task_history)}"] = delegation_record
        
        return delegation_record
    
    def handle_error(self, error: Exception, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Handle errors with fallback strategies
        
        Args:
            error: Exception that occurred
            context: Error context
            
        Returns:
            Recovery strategy or alternative approach
        """
        
        error_response = {
            "error": str(error),
            "context": context,
            "recovery_strategy": None,
            "fallback_plan": None
        }
        
        # Implement error-specific recovery logic
        if "data" in str(error).lower():
            error_response["recovery_strategy"] = "data_validation_retry"
            error_response["fallback_plan"] = "use_sample_data"
        elif "analysis" in str(error).lower():
            error_response["recovery_strategy"] = "simplified_analysis"
            error_response["fallback_plan"] = "basic_statistics_only"
        else:
            error_response["recovery_strategy"] = "human_intervention"
            error_response["fallback_plan"] = "manual_review_required"
        
        return error_response
    
    def get_status(self) -> Dict[str, Any]:
        """Get current workflow status and progress"""
        
        completed_tasks = [t for t in self.task_history if t.get("status") == "completed"]
        pending_tasks = [t for t in self.task_history if t.get("status") == "pending"]
        failed_tasks = [t for t in self.task_history if t.get("status") == "failed"]
        
        return {
            "total_tasks": len(self.task_history),
            "completed": len(completed_tasks),
            "pending": len(pending_tasks),
            "failed": len(failed_tasks),
            "progress_percentage": (len(completed_tasks) / len(self.task_history) * 100) if self.task_history else 0,
            "memory_items": len(self.memory)
        }
