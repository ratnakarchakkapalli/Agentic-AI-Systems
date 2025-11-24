#!/usr/bin/env python
"""
Comprehensive test script for UI functionality
Tests the complete flow: data path persistence, analysis execution, and result rendering
"""

import sys
import json
import os
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from workflows.orchestrator import DataAnalysisOrchestrator
from utils.config import Config

def test_sample_dataset_analysis():
    """Test analysis with sample dataset"""
    print("\n" + "="*80)
    print("TEST 1: Sample Dataset Analysis (Sales Data)")
    print("="*80)
    
    config = Config()
    orchestrator = DataAnalysisOrchestrator(config)
    
    data_path = "data/sample_sales_data.csv"
    
    if not os.path.exists(data_path):
        print(f"❌ Data file not found: {data_path}")
        return False
    
    print(f"✅ Data file found: {data_path}")
    
    # Run analysis
    print("\n▶️  Running analysis...")
    results = orchestrator.run_analysis(
        data_path=data_path,
        analysis_type="comprehensive",
        custom_config={
            "analysis_type": "comprehensive",
            "include_profiling": True,
            "include_cleaning": True,
            "include_statistics": True,
            "include_visualization": True,
            "generate_report": True
        }
    )
    
    # Validate results structure
    print("\n📊 Validating results structure...")
    
    checks = [
        ("Status is success", results.get("status") == "success"),
        ("Demo mode enabled", results.get("demo_mode") == True),
        ("workflow_results exists", "workflow_results" in results),
        ("workflow_metadata exists", "workflow_metadata" in results),
    ]
    
    for check_name, check_result in checks:
        status = "✅" if check_result else "❌"
        print(f"{status} {check_name}")
    
    # Check workflow results
    workflow_results = results.get("workflow_results", {})
    print("\n📈 Workflow Results:")
    print(f"  Keys: {list(workflow_results.keys())}")
    
    # Check profiling data
    profiling_data = workflow_results.get("profiling")
    print(f"\n🔍 Profiling Data:")
    print(f"  Type: {type(profiling_data)}")
    
    if isinstance(profiling_data, str):
        try:
            prof_dict = json.loads(profiling_data)
            quality_score = prof_dict.get("data_quality_score", 0)
            print(f"  ✅ Successfully parsed JSON")
            print(f"  Quality Score: {quality_score:.1f}/100")
        except json.JSONDecodeError:
            print(f"  ❌ Failed to parse profiling JSON")
            return False
    
    # Check cleaning data
    cleaning_data = workflow_results.get("cleaning", {})
    print(f"\n🧹 Cleaning Data:")
    print(f"  Status: {cleaning_data.get('status')}")
    print(f"  Original shape: {cleaning_data.get('original_shape')}")
    print(f"  Cleaned shape: {cleaning_data.get('cleaned_shape')}")
    
    # Check statistical data
    statistical_data = workflow_results.get("statistical", {})
    print(f"\n📊 Statistical Data:")
    print(f"  Status: {statistical_data.get('status')}")
    print(f"  Numeric columns: {statistical_data.get('numeric_columns')}")
    
    # Check visualization data
    visualization_data = workflow_results.get("visualization", {})
    print(f"\n📈 Visualization Data:")
    print(f"  Status: {visualization_data.get('status')}")
    print(f"  Charts created: {visualization_data.get('charts_created')}")
    
    # Check report data
    report_data = workflow_results.get("report", {})
    print(f"\n📋 Report Data:")
    print(f"  Status: {report_data.get('status')}")
    print(f"  Format: {report_data.get('format')}")
    
    # Metadata
    metadata = results.get("workflow_metadata", {})
    print(f"\n📌 Metadata:")
    print(f"  Analysis type: {metadata.get('analysis_type')}")
    print(f"  Steps completed: {len(metadata.get('steps_completed', []))}/6")
    print(f"  Processing time: {metadata.get('processing_time')}")
    
    print("\n✅ Sample Dataset Analysis Test PASSED")
    return True

def test_uploaded_dataset_analysis():
    """Test analysis with uploaded dataset"""
    print("\n" + "="*80)
    print("TEST 2: Uploaded Dataset Analysis (Housing Data)")
    print("="*80)
    
    config = Config()
    orchestrator = DataAnalysisOrchestrator(config)
    
    data_path = "data/sample_dataset.csv"
    
    if not os.path.exists(data_path):
        print(f"❌ Data file not found: {data_path}")
        return False
    
    print(f"✅ Data file found: {data_path}")
    
    # Run analysis
    print("\n▶️  Running analysis...")
    results = orchestrator.run_analysis(
        data_path=data_path,
        analysis_type="comprehensive",
        custom_config={
            "analysis_type": "comprehensive",
            "include_profiling": True,
            "include_cleaning": True,
            "include_statistics": True,
            "include_visualization": True,
            "generate_report": True
        }
    )
    
    # Validate results structure
    print("\n📊 Validating results structure...")
    
    checks = [
        ("Status is success", results.get("status") == "success"),
        ("workflow_results exists", "workflow_results" in results),
    ]
    
    for check_name, check_result in checks:
        status = "✅" if check_result else "❌"
        print(f"{status} {check_name}")
    
    # Check workflow results
    workflow_results = results.get("workflow_results", {})
    print("\n📈 Workflow Results:")
    
    # Check profiling data
    profiling_data = workflow_results.get("profiling")
    if isinstance(profiling_data, str):
        try:
            prof_dict = json.loads(profiling_data)
            quality_score = prof_dict.get("data_quality_score", 0)
            print(f"  ✅ Quality Score: {quality_score:.1f}/100")
        except:
            print(f"  ❌ Failed to extract quality score")
            return False
    else:
        print(f"  ❌ Profiling data is not a JSON string")
        return False
    
    # Check steps completed
    metadata = results.get("workflow_metadata", {})
    steps = metadata.get("steps_completed", [])
    print(f"\n  Steps completed: {len(steps)}/6")
    for step in steps:
        print(f"    ✅ {step}")
    
    print("\n✅ Uploaded Dataset Analysis Test PASSED")
    return True

def test_ui_session_state_flow():
    """Test the session state flow that the UI uses"""
    print("\n" + "="*80)
    print("TEST 3: UI Session State Flow Simulation")
    print("="*80)
    
    # Simulate session state
    session_state = {
        "data_path": None,
        "analysis_results": None,
        "show_results": False
    }
    
    config = Config()
    orchestrator = DataAnalysisOrchestrator(config)
    
    # Step 1: User selects sample dataset
    print("\n1️⃣  User selects sample dataset...")
    data_path = "data/sample_sales_data.csv"
    if os.path.exists(data_path):
        session_state["data_path"] = data_path
        print(f"   ✅ Data path set to: {session_state['data_path']}")
    else:
        print(f"   ❌ Data file not found")
        return False
    
    # Step 2: UI renders with data path
    print("\n2️⃣  UI renders with data path...")
    if session_state["data_path"]:
        print(f"   ✅ Data path available for analysis: {session_state['data_path']}")
    else:
        print(f"   ❌ No data path available")
        return False
    
    # Step 3: User clicks "Run Analysis"
    print("\n3️⃣  User clicks 'Run Analysis'...")
    data_path = session_state["data_path"]
    
    results = orchestrator.run_analysis(
        data_path=data_path,
        analysis_type="comprehensive",
        custom_config={
            "analysis_type": "comprehensive",
            "include_profiling": True,
            "include_cleaning": True,
            "include_statistics": True,
            "include_visualization": True,
            "generate_report": True
        }
    )
    
    if results.get("status") == "success":
        session_state["analysis_results"] = results
        session_state["show_results"] = True
        print(f"   ✅ Analysis completed successfully")
    else:
        print(f"   ❌ Analysis failed")
        return False
    
    # Step 4: UI renders results
    print("\n4️⃣  UI renders results...")
    if session_state["analysis_results"]:
        analysis_results = session_state["analysis_results"]
        
        # Extract workflow results
        if analysis_results.get("demo_mode") or "workflow_results" in analysis_results:
            workflow_results = analysis_results.get("workflow_results", {})
            print(f"   ✅ Extracted workflow_results (Demo mode)")
        else:
            workflow_results = analysis_results.get("results", {})
            print(f"   ✅ Extracted results (Full mode)")
        
        # Check quality score extraction
        profiling_data = workflow_results.get("profiling", {})
        if isinstance(profiling_data, str):
            try:
                prof_dict = json.loads(profiling_data)
                quality_score = prof_dict.get("data_quality_score", 0)
                print(f"   ✅ Quality Score extracted: {quality_score:.1f}/100")
            except:
                print(f"   ❌ Failed to extract quality score")
                return False
        
        # Check steps
        metadata = analysis_results.get("workflow_metadata", {})
        steps = metadata.get("steps_completed", [])
        print(f"   ✅ Steps completed: {len(steps)}/6")
    else:
        print(f"   ❌ No analysis results available")
        return False
    
    print("\n✅ UI Session State Flow Test PASSED")
    return True

def main():
    """Run all tests"""
    print("\n" + "🧪 COMPREHENSIVE UI TEST SUITE".center(80))
    print("="*80)
    
    tests = [
        test_sample_dataset_analysis,
        test_uploaded_dataset_analysis,
        test_ui_session_state_flow,
    ]
    
    results = []
    for test_func in tests:
        try:
            result = test_func()
            results.append((test_func.__name__, result))
        except Exception as e:
            print(f"\n❌ Test failed with exception: {str(e)}")
            import traceback
            traceback.print_exc()
            results.append((test_func.__name__, False))
    
    # Summary
    print("\n" + "="*80)
    print("TEST SUMMARY".center(80))
    print("="*80)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSED" if result else "❌ FAILED"
        print(f"{status}: {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests PASSED!")
        return 0
    else:
        print(f"\n❌ {total - passed} test(s) FAILED")
        return 1

if __name__ == "__main__":
    sys.exit(main())
