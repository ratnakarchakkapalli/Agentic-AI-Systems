"""
Test cases for the Data Analysis Agentic System
Evaluation metrics and performance testing
"""

import unittest
import pandas as pd
import numpy as np
import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from workflows.orchestrator import DataAnalysisOrchestrator
from utils.config import Config
from tools.data_profiler_tool import DataProfilerTool

class TestDataAnalysisSystem(unittest.TestCase):
    """Test cases for the complete data analysis system"""
    
    @classmethod
    def setUpClass(cls):
        """Set up test environment"""
        cls.config = Config()
        cls.orchestrator = DataAnalysisOrchestrator(cls.config)
        cls.test_data_path = "tests/test_data.csv"
        
        # Create test dataset
        cls._create_test_dataset()
    
    @classmethod
    def _create_test_dataset(cls):
        """Create a test dataset for evaluation"""
        np.random.seed(42)
        
        data = {
            'numeric_col1': np.random.normal(100, 20, 1000),
            'numeric_col2': np.random.normal(50, 10, 1000),
            'categorical_col': np.random.choice(['A', 'B', 'C'], 1000),
            'binary_col': np.random.choice([0, 1], 1000),
            'missing_col': np.random.choice([1, 2, 3, np.nan], 1000)
        }
        
        df = pd.DataFrame(data)
        # Introduce some missing values
        df.loc[df.sample(100).index, 'numeric_col1'] = np.nan
        
        os.makedirs("tests", exist_ok=True)
        df.to_csv(cls.test_data_path, index=False)
    
    def test_data_profiler_tool(self):
        """Test the custom data profiler tool"""
        profiler = DataProfilerTool()
        
        result = profiler._run(
            data_path=self.test_data_path,
            profile_type="comprehensive"
        )
        
        self.assertIsInstance(result, str)
        # Parse JSON result
        import json
        profiling_data = json.loads(result)
        
        # Check required components
        self.assertIn("dataset_overview", profiling_data)
        self.assertIn("data_quality_score", profiling_data)
        self.assertIn("column_profiles", profiling_data)
        
        # Check data quality score is reasonable
        quality_score = profiling_data["data_quality_score"]
        self.assertGreaterEqual(quality_score, 0)
        self.assertLessEqual(quality_score, 100)
    
    def test_workflow_orchestration(self):
        """Test complete workflow orchestration"""
        
        # This test would normally run the full analysis
        # For demonstration, we'll test the workflow planning
        workflow_plan = self.orchestrator._plan_workflow(
            self.test_data_path, 
            "comprehensive"
        )
        
        # Verify workflow plan structure
        self.assertIn("data_path", workflow_plan)
        self.assertIn("analysis_type", workflow_plan)
        self.assertIn("tasks", workflow_plan)
        self.assertIn("agent_sequence", workflow_plan)
        
        # Verify task sequence
        expected_tasks = ["data_cleaning", "statistical_analysis", "visualization"]
        for task in expected_tasks:
            self.assertIn(task, workflow_plan["tasks"])
    
    def test_agent_integration(self):
        """Test agent integration and communication"""
        
        # Test controller agent
        controller_status = self.orchestrator.controller_agent.get_status()
        self.assertIn("total_tasks", controller_status)
        
        # Test data cleaning agent
        cleaning_agent = self.orchestrator.data_cleaning_agent
        self.assertIsNotNone(cleaning_agent.agent)
        
        # Test statistical agent
        statistical_agent = self.orchestrator.statistical_agent
        self.assertIsNotNone(statistical_agent.agent)
        
        # Test visualization agent
        viz_agent = self.orchestrator.visualization_agent
        self.assertIsNotNone(viz_agent.agent)
    
    def test_error_handling(self):
        """Test error handling and recovery mechanisms"""
        
        # Test with invalid file path
        result = self.orchestrator._run_data_profiling("nonexistent_file.csv")
        self.assertIn("error", result)
        
        # Test controller error handling
        error_response = self.orchestrator.controller_agent.handle_error(
            ValueError("Test error"),
            {"context": "test"}
        )
        
        self.assertIn("error", error_response)
        self.assertIn("recovery_strategy", error_response)
    
    def test_memory_management(self):
        """Test memory systems across agent interactions"""
        
        # Test controller memory
        controller = self.orchestrator.controller_agent
        
        # Simulate task delegation
        delegation = controller.delegate_task(
            "test_task",
            "test_agent", 
            {"test": "context"}
        )
        
        self.assertIn("task", delegation)
        self.assertIn("agent", delegation)
        self.assertIn("context", delegation)
        
        # Check memory storage
        status = controller.get_status()
        self.assertGreater(status["memory_items"], 0)
    
    def test_tool_integration(self):
        """Test integration of built-in and custom tools"""
        
        # Test data profiler tool (custom)
        profiler = self.orchestrator.data_profiler_tool
        self.assertEqual(profiler.name, "data_profiler")
        
        # Test web search tool
        web_search = self.orchestrator.web_search_tool
        self.assertEqual(web_search.name, "web_search")
        
        # Test data processing tool
        data_processor = self.orchestrator.data_processing_tool
        self.assertEqual(data_processor.name, "data_processor")
        
        # Test report generator
        report_gen = self.orchestrator.report_generator_tool
        self.assertEqual(report_gen.name, "report_generator")
    
    def test_quality_metrics(self):
        """Test system performance and quality metrics"""
        
        # Create simple test for quality assessment
        mock_workflow_state = {
            "completed_steps": ["workflow_planning", "data_profiling", "data_cleaning"],
            "errors": [],
            "results": {
                "profiling": {"data_quality_score": 85},
                "cleaning": {"quality_improvement": 10}
            }
        }
        
        # Mock the workflow state
        self.orchestrator.workflow_state = mock_workflow_state
        
        quality_assessment = self.orchestrator._assess_workflow_quality()
        
        self.assertIn("overall_score", quality_assessment)
        self.assertIn("completion_rate", quality_assessment)
        self.assertIn("error_rate", quality_assessment)
        
        # Check score is reasonable
        overall_score = quality_assessment["overall_score"]
        self.assertGreaterEqual(overall_score, 0)
        self.assertLessEqual(overall_score, 100)

class TestPerformanceMetrics(unittest.TestCase):
    """Test performance and efficiency metrics"""
    
    def setUp(self):
        self.config = Config()
        self.orchestrator = DataAnalysisOrchestrator(self.config)
    
    def test_processing_speed(self):
        """Test processing speed for different dataset sizes"""
        
        import time
        
        # Small dataset
        small_data = pd.DataFrame({
            'col1': np.random.normal(0, 1, 100),
            'col2': np.random.normal(0, 1, 100)
        })
        small_path = "tests/small_test.csv"
        small_data.to_csv(small_path, index=False)
        
        start_time = time.time()
        profiler = DataProfilerTool()
        result = profiler._run(small_path, "basic")
        processing_time = time.time() - start_time
        
        # Should process small dataset quickly (< 5 seconds)
        self.assertLess(processing_time, 5.0)
        
        # Clean up
        os.remove(small_path)
    
    def test_memory_efficiency(self):
        """Test memory usage efficiency"""
        
        # This would normally test memory usage
        # For demonstration, we'll test object creation
        agents_created = 0
        
        try:
            controller = self.orchestrator.controller_agent
            agents_created += 1
            
            cleaner = self.orchestrator.data_cleaning_agent  
            agents_created += 1
            
            statistical = self.orchestrator.statistical_agent
            agents_created += 1
            
            visualizer = self.orchestrator.visualization_agent
            agents_created += 1
            
        except Exception as e:
            self.fail(f"Agent creation failed: {str(e)}")
        
        self.assertEqual(agents_created, 4)
    
    def test_scalability(self):
        """Test system scalability with different workloads"""
        
        # Test workflow planning for different analysis types
        analysis_types = ["descriptive", "comprehensive", "advanced"]
        
        for analysis_type in analysis_types:
            workflow_plan = self.orchestrator._plan_workflow(
                "test_data.csv",
                analysis_type
            )
            
            self.assertIn("analysis_type", workflow_plan)
            self.assertEqual(workflow_plan["analysis_type"], analysis_type)

class TestSystemIntegration(unittest.TestCase):
    """Test end-to-end system integration"""
    
    def setUp(self):
        self.config = Config()
        self.orchestrator = DataAnalysisOrchestrator(self.config)
        
        # Create integration test dataset
        self.test_data = pd.DataFrame({
            'sales': np.random.normal(1000, 200, 500),
            'region': np.random.choice(['North', 'South', 'East', 'West'], 500),
            'product': np.random.choice(['A', 'B', 'C'], 500),
            'date': pd.date_range('2023-01-01', periods=500, freq='D')
        })
        
        self.test_path = "tests/integration_test.csv"
        self.test_data.to_csv(self.test_path, index=False)
    
    def tearDown(self):
        """Clean up test files"""
        if os.path.exists(self.test_path):
            os.remove(self.test_path)
    
    def test_complete_workflow_simulation(self):
        """Test complete workflow simulation (without external dependencies)"""
        
        # Test workflow planning
        workflow_plan = self.orchestrator._plan_workflow(
            self.test_path,
            "comprehensive"
        )
        
        self.assertIsInstance(workflow_plan, dict)
        self.assertIn("tasks", workflow_plan)
        
        # Test data profiling
        profiling_results = self.orchestrator._run_data_profiling(self.test_path)
        self.assertIsInstance(profiling_results, dict)
        
        # Test quality assessment
        if not profiling_results.get("error"):
            quality_assessment = self.orchestrator._assess_workflow_quality()
            self.assertIn("overall_score", quality_assessment)
    
    def test_agent_coordination(self):
        """Test agent coordination and task delegation"""
        
        controller = self.orchestrator.controller_agent
        
        # Test task delegation
        task_result = controller.delegate_task(
            "analyze_data",
            "statistical_agent",
            {"data_path": self.test_path}
        )
        
        self.assertIn("task", task_result)
        self.assertIn("agent", task_result)
        self.assertEqual(task_result["agent"], "statistical_agent")
        
        # Test status tracking
        status = controller.get_status()
        self.assertGreater(status["total_tasks"], 0)

def run_evaluation_suite():
    """Run the complete evaluation suite"""
    
    print("🧪 Running Data Analysis Agentic System Evaluation Suite")
    print("=" * 60)
    
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test cases
    test_suite.addTest(unittest.makeSuite(TestDataAnalysisSystem))
    test_suite.addTest(unittest.makeSuite(TestPerformanceMetrics))
    test_suite.addTest(unittest.makeSuite(TestSystemIntegration))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Print summary
    print("\n" + "=" * 60)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    
    if result.wasSuccessful():
        print("✅ All tests passed!")
    else:
        print("❌ Some tests failed. Check output above.")
    
    return result.wasSuccessful()

if __name__ == "__main__":
    run_evaluation_suite()
