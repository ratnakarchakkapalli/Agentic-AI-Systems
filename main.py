#!/usr/bin/env python3
"""
Data Analysis Agentic System - Main Entry Point
A multi-agent system for comprehensive data analysis using CrewAI
"""

import os
import sys
import logging
from pathlib import Path
from dotenv import load_dotenv

# Add project root to path
project_root = Path(__file__).parent
sys.path.append(str(project_root))

from workflows.orchestrator import DataAnalysisOrchestrator
from utils.config import Config
from utils.logger import setup_logger

def main():
    """Main function to run the data analysis system"""
    
    # Load environment variables
    load_dotenv()
    
    # Setup logging
    logger = setup_logger(__name__)
    logger.info("Starting Data Analysis Agentic System")
    
    try:
        # Initialize configuration
        config = Config()
        
        # Create orchestrator
        orchestrator = DataAnalysisOrchestrator(config)
        
        # Example usage
        sample_data_path = "data/sample_dataset.csv"
        analysis_type = "comprehensive"  # Options: descriptive, predictive, exploratory, comprehensive
        
        if os.path.exists(sample_data_path):
            logger.info(f"Analyzing dataset: {sample_data_path}")
            results = orchestrator.run_analysis(
                data_path=sample_data_path,
                analysis_type=analysis_type
            )
            
            logger.info("Analysis completed successfully!")
            logger.info(f"Results saved to: {results.get('output_path', 'outputs/')}")
            
        else:
            logger.warning(f"Sample dataset not found at {sample_data_path}")
            logger.info("Please place your dataset in the data/ directory or use the web UI")
            logger.info("To start the web UI, run: streamlit run ui/app.py")
            
    except Exception as e:
        logger.error(f"Error running analysis: {str(e)}")
        raise

if __name__ == "__main__":
    main()
