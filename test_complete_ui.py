#!/usr/bin/env python
"""
Final comprehensive test to verify all UI fixes
"""
import json
import sys
from workflows.orchestrator import DataAnalysisOrchestrator
from utils.config import Config

def test_complete_ui_flow():
    """Test the complete UI flow with both sample datasets"""
    
    print("\n" + "=" * 90)
    print("COMPREHENSIVE UI FIX VERIFICATION")
    print("=" * 90)
    
    config = Config()
    orchestrator = DataAnalysisOrchestrator(config)
    
    test_cases = [
        {
            "name": "Sales Data",
            "path": "data/sample_sales_data.csv",
            "expected_rows": 1000,
            "expected_cols": 6,
        },
        {
            "name": "Housing Data",
            "path": "data/sample_dataset.csv",
            "expected_rows": 1000,
            "expected_cols": 9,
        }
    ]
    
    all_passed = True
    
    for test in test_cases:
        print(f"\n📊 Testing: {test['name']}")
        print("-" * 90)
        
        try:
            # Run analysis
            results = orchestrator.run_analysis(test['path'], "comprehensive")
            
            # Check status
            status = results.get("status")
            print(f"  Status: {status}")
            assert status == "success", f"Analysis failed with status: {status}"
            
            # Extract results
            workflow_results = results.get("workflow_results", {})
            
            # Get profiling data
            profiling_str = workflow_results.get("profiling", "{}")
            profiling = json.loads(profiling_str) if isinstance(profiling_str, str) else profiling_str
            
            overview = profiling.get("dataset_overview", {})
            quality = profiling.get("data_quality_score", 0)
            
            # Extract nested values (UI logic)
            shape_info = overview.get("shape", {})
            rows = shape_info.get("rows") if isinstance(shape_info, dict) else overview.get('rows', 0)
            columns = shape_info.get("columns") if isinstance(shape_info, dict) else overview.get('columns', 0)
            missing = overview.get("missing_values_total", 0)
            memory = overview.get("memory_usage_mb", 0)
            
            # Cleaning results
            cleaning = workflow_results.get("cleaning", {})
            cleaning_status = cleaning.get("status", "unknown")
            
            # Statistical results
            stats = workflow_results.get("statistical", {})
            stats_status = stats.get("status", "unknown")
            
            # Visualization results
            viz = workflow_results.get("visualization", {})
            viz_status = viz.get("status", "unknown")
            
            # Report results
            report = workflow_results.get("report", {})
            report_status = report.get("status", "unknown")
            
            # Print results
            print(f"\n  ✅ Analysis Workflow:")
            print(f"     - Profiling: Completed")
            print(f"     - Cleaning: {cleaning_status}")
            print(f"     - Statistical: {stats_status}")
            print(f"     - Visualization: {viz_status}")
            print(f"     - Report: {report_status}")
            
            print(f"\n  ✅ Dataset Overview:")
            print(f"     - Rows: {rows:,}")
            print(f"     - Columns: {columns}")
            print(f"     - Missing Values: {missing:,}")
            print(f"     - Memory: {memory:.1f} MB")
            print(f"     - Quality Score: {quality:.1f}/100")
            
            # Verify values
            print(f"\n  ✅ Validation:")
            
            errors = []
            
            if rows != test['expected_rows']:
                errors.append(f"Rows mismatch: expected {test['expected_rows']}, got {rows}")
            else:
                print(f"     ✓ Rows correct: {rows}")
            
            if columns != test['expected_cols']:
                errors.append(f"Columns mismatch: expected {test['expected_cols']}, got {columns}")
            else:
                print(f"     ✓ Columns correct: {columns}")
            
            if quality == 0:
                errors.append(f"Quality score is 0 (should be > 0)")
            else:
                print(f"     ✓ Quality score valid: {quality:.1f}/100")
            
            if cleaning_status != "completed":
                errors.append(f"Cleaning not completed: {cleaning_status}")
            else:
                print(f"     ✓ Cleaning completed")
            
            if stats_status != "completed":
                errors.append(f"Statistics not completed: {stats_status}")
            else:
                print(f"     ✓ Statistical analysis completed")
            
            if viz_status != "completed":
                errors.append(f"Visualization not completed: {viz_status}")
            else:
                print(f"     ✓ Visualization completed")
            
            if report_status != "completed":
                errors.append(f"Report not completed: {report_status}")
            else:
                print(f"     ✓ Report generated")
            
            if errors:
                print(f"\n  ❌ ERRORS:")
                for error in errors:
                    print(f"     - {error}")
                all_passed = False
            else:
                print(f"\n  ✅ ALL CHECKS PASSED!")
        
        except Exception as e:
            print(f"  ❌ ERROR: {str(e)}")
            import traceback
            traceback.print_exc()
            all_passed = False
    
    # Summary
    print("\n" + "=" * 90)
    if all_passed:
        print("✅ ALL TESTS PASSED - UI IS FULLY FUNCTIONAL")
        print("\nYou can now:")
        print("  1. Click on sample dataset buttons or upload a CSV file")
        print("  2. Click 'Run Analysis'")
        print("  3. See the Results tab with correct Dataset Overview values")
        print("  4. Verify Quality Score displays (e.g., 96.2/100)")
        print("  5. Check workflow steps show as Completed")
    else:
        print("❌ SOME TESTS FAILED - See errors above")
        sys.exit(1)
    print("=" * 90 + "\n")

if __name__ == "__main__":
    test_complete_ui_flow()
