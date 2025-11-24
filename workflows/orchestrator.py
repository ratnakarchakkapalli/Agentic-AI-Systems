"""
Data Analysis Orchestrator - Main workflow coordinator
This implements the core orchestration system required by the assignment
"""

import os
import json
import time
from typing import Dict, Any, List
from datetime import datetime

from crewai import Crew, Task, Process
from agents.controller_agent import ControllerAgent
from agents.data_cleaning_agent import DataCleaningAgent
from agents.statistical_analysis_agent import StatisticalAnalysisAgent
from agents.visualization_agent import VisualizationAgent
from tools.data_profiler_tool import DataProfilerTool
from tools.builtin_tools import WebSearchTool, DataProcessingTool, ReportGeneratorTool, FileProcessingTool
from utils.logger import get_logger

class DataAnalysisOrchestrator:
    """
    Main orchestrator that coordinates the multi-agent data analysis workflow.
    Implements sequential, parallel, and hierarchical task execution patterns.
    """
    
    def __init__(self, config):
        self.config = config
        self.logger = get_logger(__name__)
        self.demo_mode = getattr(config, 'is_demo_mode', False)
        
        if self.demo_mode:
            self.logger.info("Running in DEMO MODE - using simulated agent responses")
            # In demo mode, we'll simulate agent behavior without actual LLM calls
            self.controller_agent = None
            self.data_cleaning_agent = None
            self.statistical_agent = None
            self.visualization_agent = None
        else:
            # Initialize agents with real LLM configuration
            self.controller_agent = ControllerAgent(config.get_llm_config())
            self.data_cleaning_agent = DataCleaningAgent(config.get_llm_config())
            self.statistical_agent = StatisticalAnalysisAgent(config.get_llm_config())
            self.visualization_agent = VisualizationAgent(config.get_llm_config())
        
        # Initialize tools (these work without LLM)
        self.data_profiler_tool = DataProfilerTool()
        self.web_search_tool = WebSearchTool(config.serper_api_key if not self.demo_mode else None)
        self.data_processing_tool = DataProcessingTool()
        self.report_generator_tool = ReportGeneratorTool()
        self.file_processing_tool = FileProcessingTool()
        
        # Workflow state
        self.workflow_state = {
            "current_step": None,
            "completed_steps": [],
            "errors": [],
            "start_time": None,
            "end_time": None,
            "results": {}
        }
        
        self.logger.info("Data Analysis Orchestrator initialized")
    
    def run_analysis(self, data_path: str, analysis_type: str = "comprehensive", 
                    custom_config: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Run the complete data analysis workflow
        
        Args:
            data_path: Path to the dataset
            analysis_type: Type of analysis (descriptive, comprehensive, advanced)
            custom_config: Custom configuration options
            
        Returns:
            Complete analysis results
        """
        
        self.workflow_state["start_time"] = datetime.now()
        self.logger.info(f"Starting {analysis_type} analysis for: {data_path}")
        
        if self.demo_mode:
            return self._run_demo_analysis(data_path, analysis_type, custom_config)
        
        try:
            # Step 1: Workflow Planning
            workflow_plan = self._plan_workflow(data_path, analysis_type, custom_config)
            self.workflow_state["workflow_plan"] = workflow_plan
            
            # Step 2: Data Profiling (Custom Tool)
            profiling_results = self._run_data_profiling(data_path)
            self.workflow_state["results"]["profiling"] = profiling_results
            
            # Step 3: Data Cleaning
            cleaning_results = self._run_data_cleaning(data_path, profiling_results)
            self.workflow_state["results"]["cleaning"] = cleaning_results
            
            # Step 4: Statistical Analysis
            statistical_results = self._run_statistical_analysis(
                cleaning_results.get("cleaned_data_path", data_path)
            )
            self.workflow_state["results"]["statistical"] = statistical_results
            
            # Step 5: Visualization
            visualization_results = self._run_visualization(
                cleaning_results.get("cleaned_data_path", data_path),
                statistical_results
            )
            self.workflow_state["results"]["visualization"] = visualization_results
            
            # Step 6: Report Generation
            report_results = self._generate_final_report()
            self.workflow_state["results"]["report"] = report_results
            
            # Step 7: Quality Assessment
            quality_assessment = self._assess_workflow_quality()
            self.workflow_state["results"]["quality_assessment"] = quality_assessment
            
            self.workflow_state["end_time"] = datetime.now()
            self.workflow_state["status"] = "completed"
            
            self.logger.info("Analysis workflow completed successfully")
            return self._format_final_results()
            
        except Exception as e:
            self.workflow_state["status"] = "failed"
            self.workflow_state["error"] = str(e)
            self.workflow_state["end_time"] = datetime.now()
            self.logger.error(f"Analysis workflow failed: {str(e)}")
            return self._format_error_results(e)
    
    def _plan_workflow(self, data_path: str, analysis_type: str, 
                      custom_config: Dict[str, Any] = None) -> Dict[str, Any]:
        """Plan the analysis workflow based on requirements"""
        
        self.workflow_state["current_step"] = "workflow_planning"
        self.logger.info("Planning analysis workflow")
        
        # Use controller agent to analyze request and create plan
        request = {
            "data_path": data_path,
            "analysis_type": analysis_type,
            "custom_config": custom_config or {}
        }
        
        workflow_plan = self.controller_agent.analyze_request(request)
        
        # Enhance plan with tool assignments
        workflow_plan["tool_assignments"] = {
            "data_profiling": "data_profiler_tool",
            "web_research": "web_search_tool", 
            "data_processing": "data_processing_tool",
            "report_generation": "report_generator_tool"
        }
        
        # Set execution strategy
        workflow_plan["execution_strategy"] = "sequential_with_parallel_optimization"
        workflow_plan["quality_gates"] = ["data_quality_check", "statistical_validity_check"]
        
        self.workflow_state["completed_steps"].append("workflow_planning")
        return workflow_plan
    
    def _run_data_profiling(self, data_path: str) -> Dict[str, Any]:
        """Run comprehensive data profiling using custom tool"""
        
        self.workflow_state["current_step"] = "data_profiling" 
        self.logger.info("Running data profiling analysis")
        
        try:
            # Use custom data profiler tool
            profiling_result = self.data_profiler_tool._run(
                data_path=data_path,
                profile_type="comprehensive",
                include_correlations=True,
                include_outliers=True
            )
            
            # Parse JSON result
            profiling_data = json.loads(profiling_result)
            
            # Log key findings
            if "data_quality_score" in profiling_data:
                self.logger.info(f"Data quality score: {profiling_data['data_quality_score']:.1f}/100")
            
            self.workflow_state["completed_steps"].append("data_profiling")
            return profiling_data
            
        except Exception as e:
            self.logger.error(f"Data profiling failed: {str(e)}")
            self.workflow_state["errors"].append(f"data_profiling: {str(e)}")
            return {"error": str(e), "step": "data_profiling"}
    
    def _run_data_cleaning(self, data_path: str, profiling_results: Dict[str, Any]) -> Dict[str, Any]:
        """Run data cleaning based on profiling insights"""
        
        self.workflow_state["current_step"] = "data_cleaning"
        self.logger.info("Running data cleaning operations")
        
        try:
            # Assess data quality first
            quality_assessment = self.data_cleaning_agent.assess_data_quality(data_path)
            
            # Determine cleaning strategy based on profiling
            cleaning_strategy = self._determine_cleaning_strategy(profiling_results)
            
            # Perform cleaning
            cleaning_results = self.data_cleaning_agent.clean_data(
                data_path, 
                cleaning_strategy
            )
            
            # Add quality assessment to results
            cleaning_results["quality_assessment"] = quality_assessment
            
            self.workflow_state["completed_steps"].append("data_cleaning")
            return cleaning_results
            
        except Exception as e:
            self.logger.error(f"Data cleaning failed: {str(e)}")
            self.workflow_state["errors"].append(f"data_cleaning: {str(e)}")
            return {"error": str(e), "step": "data_cleaning"}
    
    def _run_statistical_analysis(self, data_path: str) -> Dict[str, Any]:
        """Run comprehensive statistical analysis"""
        
        self.workflow_state["current_step"] = "statistical_analysis"
        self.logger.info("Running statistical analysis")
        
        try:
            # Descriptive analysis
            descriptive_results = self.statistical_agent.perform_descriptive_analysis(data_path)
            
            # Correlation analysis
            correlation_results = self.statistical_agent.perform_correlation_analysis(data_path)
            
            # Combine results
            statistical_results = {
                "descriptive_analysis": descriptive_results,
                "correlation_analysis": correlation_results,
                "analysis_summary": self.statistical_agent.get_analysis_summary()
            }
            
            self.workflow_state["completed_steps"].append("statistical_analysis")
            return statistical_results
            
        except Exception as e:
            self.logger.error(f"Statistical analysis failed: {str(e)}")
            self.workflow_state["errors"].append(f"statistical_analysis: {str(e)}")
            return {"error": str(e), "step": "statistical_analysis"}
    
    def _run_visualization(self, data_path: str, statistical_results: Dict[str, Any]) -> Dict[str, Any]:
        """Create comprehensive visualizations"""
        
        self.workflow_state["current_step"] = "visualization"
        self.logger.info("Creating visualizations")
        
        try:
            # Create exploratory visualizations
            viz_results = self.visualization_agent.create_exploratory_visualizations(
                data_path, 
                self.config.output_dir
            )
            
            # Add statistical insights to visualizations
            viz_results["statistical_context"] = statistical_results
            
            self.workflow_state["completed_steps"].append("visualization")
            return viz_results
            
        except Exception as e:
            self.logger.error(f"Visualization creation failed: {str(e)}")
            self.workflow_state["errors"].append(f"visualization: {str(e)}")
            return {"error": str(e), "step": "visualization"}
    
    def _generate_final_report(self) -> Dict[str, Any]:
        """Generate comprehensive analysis report"""
        
        self.workflow_state["current_step"] = "report_generation"
        self.logger.info("Generating final report")
        
        try:
            # Compile all results
            all_results = {
                "workflow_metadata": {
                    "analysis_type": self.workflow_state.get("workflow_plan", {}).get("analysis_type"),
                    "start_time": self.workflow_state["start_time"],
                    "processing_time": str(datetime.now() - self.workflow_state["start_time"]),
                    "steps_completed": self.workflow_state["completed_steps"],
                    "errors_encountered": len(self.workflow_state["errors"])
                },
                **self.workflow_state["results"]
            }
            
            # Generate markdown report
            report_results = self.report_generator_tool.generate_analysis_report(
                all_results,
                os.path.join(self.config.output_dir, "comprehensive_analysis_report.md")
            )
            
            # Generate visualization report
            if "visualization" in self.workflow_state["results"]:
                viz_report = self.report_generator_tool.generate_visualization_report(
                    self.workflow_state["results"]["visualization"],
                    os.path.join(self.config.output_dir, "visualization_report.html")
                )
                report_results["visualization_report"] = viz_report
            
            self.workflow_state["completed_steps"].append("report_generation")
            return report_results
            
        except Exception as e:
            self.logger.error(f"Report generation failed: {str(e)}")
            self.workflow_state["errors"].append(f"report_generation: {str(e)}")
            return {"error": str(e), "step": "report_generation"}
    
    def _assess_workflow_quality(self) -> Dict[str, Any]:
        """Assess the quality of the overall workflow execution"""
        
        self.workflow_state["current_step"] = "quality_assessment"
        self.logger.info("Assessing workflow quality")
        
        try:
            # Calculate completion rate
            planned_steps = ["workflow_planning", "data_profiling", "data_cleaning", 
                           "statistical_analysis", "visualization", "report_generation"]
            completion_rate = len(self.workflow_state["completed_steps"]) / len(planned_steps) * 100
            
            # Assess data quality improvement
            profiling_results = self.workflow_state["results"].get("profiling", {})
            cleaning_results = self.workflow_state["results"].get("cleaning", {})
            
            initial_quality = profiling_results.get("data_quality_score", 0)
            quality_improvement = cleaning_results.get("quality_improvement", 0)
            
            # Assess statistical validity
            statistical_results = self.workflow_state["results"].get("statistical", {})
            has_statistical_analysis = "descriptive_analysis" in statistical_results
            has_correlation_analysis = "correlation_analysis" in statistical_results
            
            # Assess visualization completeness
            viz_results = self.workflow_state["results"].get("visualization", {})
            charts_created = len(viz_results.get("charts_created", []))
            interactive_charts = len(viz_results.get("interactive_charts", []))
            
            quality_assessment = {
                "overall_score": 0,
                "completion_rate": completion_rate,
                "error_rate": len(self.workflow_state["errors"]) / len(planned_steps) * 100,
                "data_quality": {
                    "initial_score": initial_quality,
                    "improvement": quality_improvement,
                    "final_estimated_score": initial_quality + quality_improvement
                },
                "analysis_completeness": {
                    "statistical_analysis": has_statistical_analysis,
                    "correlation_analysis": has_correlation_analysis,
                    "visualizations_created": charts_created,
                    "interactive_charts": interactive_charts
                },
                "recommendations": []
            }
            
            # Calculate overall score
            score_components = [
                completion_rate * 0.3,  # 30% weight
                (100 - quality_assessment["error_rate"]) * 0.2,  # 20% weight
                min(initial_quality + quality_improvement, 100) * 0.3,  # 30% weight
                min((charts_created * 10), 100) * 0.2  # 20% weight
            ]
            quality_assessment["overall_score"] = sum(score_components)
            
            # Generate recommendations
            if completion_rate < 100:
                quality_assessment["recommendations"].append(
                    "Workflow incomplete - review failed steps"
                )
            if quality_assessment["error_rate"] > 20:
                quality_assessment["recommendations"].append(
                    "High error rate detected - improve error handling"
                )
            if initial_quality < 70:
                quality_assessment["recommendations"].append(
                    "Low initial data quality - enhance data cleaning procedures"
                )
            
            self.workflow_state["completed_steps"].append("quality_assessment")
            return quality_assessment
            
        except Exception as e:
            self.logger.error(f"Quality assessment failed: {str(e)}")
            return {"error": str(e), "step": "quality_assessment"}
    
    def _determine_cleaning_strategy(self, profiling_results: Dict[str, Any]) -> Dict[str, Any]:
        """Determine optimal cleaning strategy based on profiling results"""
        
        strategy = {
            "handle_missing": "auto",
            "handle_duplicates": True,
            "handle_outliers": "detect_only",
            "standardize_types": True
        }
        
        # Customize based on profiling insights
        if profiling_results.get("data_quality_score", 100) < 50:
            strategy["handle_missing"] = "aggressive"
            strategy["handle_outliers"] = "remove"
        
        quality_issues = profiling_results.get("quality_issues", [])
        high_missing_issues = [issue for issue in quality_issues 
                             if issue.get("type") == "HIGH_MISSING_VALUES"]
        
        if len(high_missing_issues) > 3:
            strategy["handle_missing"] = "column_removal"
        
        return strategy
    
    def _format_final_results(self) -> Dict[str, Any]:
        """Format final results for output"""
        
        return {
            "status": "success",
            "workflow_metadata": {
                "start_time": self.workflow_state["start_time"],
                "end_time": self.workflow_state["end_time"],
                "duration": str(self.workflow_state["end_time"] - self.workflow_state["start_time"]),
                "steps_completed": self.workflow_state["completed_steps"],
                "errors_count": len(self.workflow_state["errors"])
            },
            "results": self.workflow_state["results"],
            "output_path": self.config.output_dir,
            "quality_score": self.workflow_state["results"].get("quality_assessment", {}).get("overall_score", 0)
        }
    
    def _format_error_results(self, error: Exception) -> Dict[str, Any]:
        """Format error results for output"""
        
        return {
            "status": "error",
            "error": str(error),
            "workflow_metadata": {
                "start_time": self.workflow_state["start_time"],
                "end_time": self.workflow_state["end_time"],
                "steps_completed": self.workflow_state["completed_steps"],
                "errors": self.workflow_state["errors"]
            },
            "partial_results": self.workflow_state["results"]
        }
    
    def get_workflow_status(self) -> Dict[str, Any]:
        """Get current workflow status"""
        
        return {
            "current_step": self.workflow_state["current_step"],
            "completed_steps": self.workflow_state["completed_steps"],
            "errors": self.workflow_state["errors"],
            "progress_percentage": len(self.workflow_state["completed_steps"]) / 6 * 100  # 6 main steps
        }
    
    def create_crew_workflow(self, data_path: str) -> Dict[str, Any]:
        """
        Alternative implementation using CrewAI's native Crew orchestration
        This demonstrates the CrewAI framework's built-in orchestration capabilities
        """
        
        self.logger.info("Creating CrewAI crew workflow")
        
        try:
            # Define tasks
            tasks = [
                Task(
                    description=f"Profile and assess data quality for dataset: {data_path}",
                    expected_output="Comprehensive data quality report with scores and recommendations",
                    agent=self.controller_agent.agent
                ),
                Task(
                    description="Clean data based on quality assessment findings",
                    expected_output="Cleaned dataset with quality improvement report",
                    agent=self.data_cleaning_agent.agent
                ),
                Task(
                    description="Perform statistical analysis on cleaned data",
                    expected_output="Statistical analysis report with key insights",
                    agent=self.statistical_agent.agent
                ),
                Task(
                    description="Create comprehensive visualizations and charts",
                    expected_output="Set of visualizations with insights",
                    agent=self.visualization_agent.agent
                )
            ]
            
            # Create crew
            crew = Crew(
                agents=[
                    self.controller_agent.agent,
                    self.data_cleaning_agent.agent,
                    self.statistical_agent.agent,
                    self.visualization_agent.agent
                ],
                tasks=tasks,
                process=Process.sequential,  # Can be changed to hierarchical
                verbose=True,
                memory=True
            )
            
            # Execute crew workflow
            result = crew.kickoff()
            
            return {
                "status": "success",
                "crew_result": result,
                "execution_type": "crewai_native"
            }
            
        except Exception as e:
            self.logger.error(f"CrewAI workflow failed: {str(e)}")
            return {
                "status": "error", 
                "error": str(e),
                "execution_type": "crewai_native"
            }

    def _run_demo_analysis(self, data_path: str, analysis_type: str, 
                          custom_config: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Run analysis in demo mode without requiring API keys
        """
        import pandas as pd
        import json
        import os
        
        self.logger.info("Running analysis in DEMO MODE")
        
        try:
            # Initialize results structure
            self.workflow_state["results"] = {}
            
            # Step 1: Load and profile data
            if os.path.exists(data_path):
                df = pd.read_csv(data_path)
                
                # Basic profiling using our data profiler tool
                profiling_results = self.data_profiler_tool._run(data_path)
                self.workflow_state["results"]["profiling"] = profiling_results
                
                # Simulate data cleaning
                cleaning_results = {
                    "status": "completed",
                    "original_shape": [int(x) for x in df.shape],
                    "cleaned_shape": [int(x) for x in df.dropna().shape],
                    "missing_values_handled": int(df.isnull().sum().sum()),
                    "duplicates_removed": int(df.duplicated().sum()),
                    "cleaned_data_path": data_path  # In demo, we use original data
                }
                self.workflow_state["results"]["cleaning"] = cleaning_results
                
                # Simulate statistical analysis
                numeric_cols = df.select_dtypes(include='number').columns
                statistical_results = {
                    "status": "completed",
                    "summary": f"Analyzed {len(df)} rows with {len(numeric_cols)} numeric columns",
                    "numeric_columns": len(numeric_cols),
                    "categorical_columns": len(df.select_dtypes(include='object').columns)
                }
                self.workflow_state["results"]["statistical"] = statistical_results
                
                # Simulate visualization creation
                visualization_results = {
                    "status": "completed",
                    "charts_created": ["correlation_heatmap", "distributions", "categorical_plots"],
                    "interactive_plots": ["scatter_plot", "box_plots"],
                    "output_directory": "outputs/"
                }
                self.workflow_state["results"]["visualization"] = visualization_results
                
                # Generate demo report
                report_path = f"outputs/demo_analysis_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                report_data = {
                    "analysis_id": f"demo_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    "timestamp": datetime.now().isoformat(),
                    "analysis_type": analysis_type,
                    "dataset_path": data_path,
                    "dataset_summary": {
                        "rows": int(len(df)),
                        "columns": int(len(df.columns)),
                        "missing_values": int(df.isnull().sum().sum()),
                        "data_types": {k: str(v) for k, v in df.dtypes.to_dict().items()}
                    },
                    "workflow_results": self.workflow_state["results"],
                    "demo_mode": True,
                    "note": "This is a demo analysis. For full functionality, add OpenAI API key to .env file."
                }
                
                os.makedirs("outputs", exist_ok=True)
                with open(report_path, 'w') as f:
                    json.dump(report_data, f, indent=2)
                
                self.workflow_state["results"]["report"] = {
                    "status": "completed",
                    "report_path": report_path,
                    "format": "json"
                }
                
                self.workflow_state["end_time"] = datetime.now()
                self.workflow_state["status"] = "completed"
                
                return {
                    "status": "success",
                    "demo_mode": True,
                    "workflow_metadata": {
                        "analysis_type": analysis_type,
                        "start_time": self.workflow_state["start_time"].isoformat(),
                        "end_time": self.workflow_state["end_time"].isoformat(),
                        "processing_time": str(self.workflow_state["end_time"] - self.workflow_state["start_time"]),
                        "demo_mode": True,
                        "steps_completed": ["workflow_planning", "data_profiling", "data_cleaning", "statistical_analysis", "visualization", "report_generation"],
                        "duration": str(self.workflow_state["end_time"] - self.workflow_state["start_time"])
                    },
                    "results": self.workflow_state["results"],
                    "workflow_results": self.workflow_state["results"],  # Add for UI compatibility
                    "output_path": report_path,
                    "message": "Demo analysis completed successfully! Add OpenAI API key for full agent functionality."
                }
            else:
                raise FileNotFoundError(f"Dataset not found: {data_path}")
                
        except Exception as e:
            self.workflow_state["status"] = "failed"
            self.workflow_state["error"] = str(e)
            self.workflow_state["end_time"] = datetime.now()
            self.logger.error(f"Demo analysis failed: {str(e)}")
            return {
                "status": "error",
                "error": str(e),
                "demo_mode": True
            }
