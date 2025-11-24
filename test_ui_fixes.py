#!/usr/bin/env python3
"""
Test script to verify UI functionality
"""

import os
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

from workflows.orchestrator import DataAnalysisOrchestrator
from utils.config import Config
import json

def test_sample_files():
    """Test if sample files exist and are readable"""
    print("🧪 Testing Sample Files...")
    
    files_to_test = [
        "data/sample_dataset.csv",
        "data/sample_sales_data.csv"
    ]
    
    for file_path in files_to_test:
        if os.path.exists(file_path):
            try:
                import pandas as pd
                df = pd.read_csv(file_path)
                print(f"✅ {file_path}: {len(df)} rows, {len(df.columns)} columns")
            except Exception as e:
                print(f"❌ {file_path}: Error reading - {str(e)}")
        else:
            print(f"❌ {file_path}: File not found")

def test_analysis_functionality():
    """Test if the analysis works correctly"""
    print("\n🧪 Testing Analysis Functionality...")
    
    try:
        config = Config()
        orchestrator = DataAnalysisOrchestrator(config)
        
        print(f"Demo mode: {config.is_demo_mode}")
        
        # Test with sales data
        results = orchestrator.run_analysis('data/sample_sales_data.csv', 'comprehensive')
        
        print(f"Status: {results.get('status')}")
        print(f"Demo mode in results: {results.get('demo_mode')}")
        
        # Check if profiling results contain quality score
        if 'workflow_results' in results:
            profiling = results['workflow_results'].get('profiling', {})
            if isinstance(profiling, str):
                profiling_data = json.loads(profiling)
                quality_score = profiling_data.get('data_quality_score', 0)
                print(f"Quality Score: {quality_score:.1f}/100")
            else:
                print("Profiling data format issue")
        
        print("✅ Analysis test completed successfully")
        
    except Exception as e:
        print(f"❌ Analysis test failed: {str(e)}")

def test_ui_functions():
    """Test UI helper functions"""
    print("\n🧪 Testing UI Functions...")
    
    try:
        sys.path.append('ui')
        
        # Test sample dataset creation (now loading)
        from ui.app import create_sample_dataset
        
        sales_path = create_sample_dataset("sales")
        if sales_path and os.path.exists(sales_path):
            print(f"✅ Sample sales dataset: {sales_path}")
        else:
            print("❌ Sample sales dataset function failed")
            
        housing_path = create_sample_dataset("housing")
        if housing_path and os.path.exists(housing_path):
            print(f"✅ Sample housing dataset: {housing_path}")
        else:
            print("❌ Sample housing dataset function failed")
            
    except Exception as e:
        print(f"❌ UI functions test failed: {str(e)}")

if __name__ == "__main__":
    print("🔧 Running UI Functionality Tests")
    print("=" * 50)
    
    test_sample_files()
    test_analysis_functionality()
    test_ui_functions()
    
    print("\n" + "=" * 50)
    print("🎯 Test Results Summary:")
    print("- Sample files should be readable")
    print("- Analysis should return success status")
    print("- Quality score should be > 90")
    print("- UI functions should load existing files")
    print("\n✨ If all tests pass, the UI issues should be resolved!")
