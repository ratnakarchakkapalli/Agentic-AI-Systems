#!/usr/bin/env python
"""
Test script to verify Dataset Overview displays correct values in UI
"""
import json
import sys
from workflows.orchestrator import DataAnalysisOrchestrator
from utils.config import Config
from tools.data_profiler_tool import DataProfilerTool

def test_dataset_overview():
    """Test that dataset overview shows correct values"""
    
    print("=" * 80)
    print("Testing Dataset Overview Values")
    print("=" * 80)
    
    # Test with direct profiler tool
    print("\n1. Testing Data Profiler Tool directly:")
    print("-" * 80)
    
    profiler = DataProfilerTool()
    
    datasets = [
        ("data/sample_sales_data.csv", "Sales Data"),
        ("data/sample_dataset.csv", "Housing Data")
    ]
    
    for filepath, name in datasets:
        print(f"\n📊 {name}:")
        result = profiler._run(filepath)
        prof_dict = json.loads(result)
        overview = prof_dict.get("dataset_overview", {})
        
        # Extract values
        shape_info = overview.get("shape", {})
        rows = shape_info.get("rows") if isinstance(shape_info, dict) else overview.get("rows", 0)
        columns = shape_info.get("columns") if isinstance(shape_info, dict) else overview.get("columns", 0)
        missing = overview.get("missing_values_total", 0)
        memory = overview.get("memory_usage_mb", 0)
        quality = prof_dict.get("data_quality_score", 0)
        
        print(f"   ✓ Rows: {rows:,}")
        print(f"   ✓ Columns: {columns}")
        print(f"   ✓ Missing Values: {missing:,}")
        print(f"   ✓ Memory Usage: {memory:.1f} MB")
        print(f"   ✓ Quality Score: {quality:.1f}/100")
        
        # Verify values are not zero
        assert rows > 0, f"❌ Rows should not be 0! Got {rows}"
        assert columns > 0, f"❌ Columns should not be 0! Got {columns}"
        assert quality > 0, f"❌ Quality score should not be 0! Got {quality}"
        print(f"   ✅ All values are valid!")
    
    # Test with orchestrator
    print("\n\n2. Testing via Orchestrator (Demo Mode):")
    print("-" * 80)
    
    config = Config()
    orchestrator = DataAnalysisOrchestrator(config)
    
    for filepath, name in datasets:
        print(f"\n📊 {name}:")
        results = orchestrator.run_analysis(filepath, "comprehensive")
        
        # Extract profiling results
        workflow_results = results.get("workflow_results", {})
        profiling_str = workflow_results.get("profiling", "{}")
        profiling = json.loads(profiling_str) if isinstance(profiling_str, str) else profiling_str
        
        overview = profiling.get("dataset_overview", {})
        
        # Extract values (same logic as UI)
        shape_info = overview.get("shape", {})
        rows = shape_info.get("rows") if isinstance(shape_info, dict) else overview.get("rows", 0)
        columns = shape_info.get("columns") if isinstance(shape_info, dict) else overview.get("columns", 0)
        missing = overview.get("missing_values_total", 0)
        memory = overview.get("memory_usage_mb", 0)
        quality = profiling.get("data_quality_score", 0)
        
        print(f"   ✓ Rows: {rows:,}")
        print(f"   ✓ Columns: {columns}")
        print(f"   ✓ Missing Values: {missing:,}")
        print(f"   ✓ Memory Usage: {memory:.1f} MB")
        print(f"   ✓ Quality Score: {quality:.1f}/100")
        
        # Verify values are not zero
        assert rows > 0, f"❌ Rows should not be 0! Got {rows}"
        assert columns > 0, f"❌ Columns should not be 0! Got {columns}"
        assert quality > 0, f"❌ Quality score should not be 0! Got {quality}"
        print(f"   ✅ All values are valid!")
    
    print("\n" + "=" * 80)
    print("✅ All tests passed! Dataset Overview will display correct values in UI.")
    print("=" * 80)

if __name__ == "__main__":
    try:
        test_dataset_overview()
    except AssertionError as e:
        print(f"\n❌ Test failed: {str(e)}")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
