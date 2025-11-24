# Data Analysis Agentic System

A multi-agent system built with CrewAI for comprehensive data analysis tasks including data cleaning, statistical analysis, and visualization with intelligent orchestration.

## Features

- **Controller Agent**: Orchestrates the entire data analysis workflow
- **Data Cleaning Agent**: Handles data preprocessing and quality assessment
- **Statistical Analysis Agent**: Performs statistical computations and insights
- **Visualization Agent**: Creates charts and visual representations
- **Custom Data Profiler Tool**: Advanced data profiling and quality metrics
- **Web UI**: Interactive interface for system demonstration

## Architecture

```
Controller Agent
├── Data Cleaning Agent
├── Statistical Analysis Agent
├── Visualization Agent
└── Tools
    ├── Web Search Tool
    ├── File Processing Tool
    ├── Report Generator Tool
    └── Custom Data Profiler Tool
```

## Setup Instructions

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Environment Setup**
   ```bash
   cp .env.example .env
   # Add your API keys (OpenAI, etc.)
   ```

3. **Run the System**
   ```bash
   python main.py
   ```

4. **Run Web UI**
   ```bash
   streamlit run ui/app.py
   ```

## Usage

1. Upload your dataset through the web interface
2. Select analysis type (descriptive, predictive, exploratory)
3. The controller agent will orchestrate the workflow
4. View results in the interactive dashboard

## Project Structure

```
data-analysis-crew/
├── agents/                 # Agent definitions
├── tools/                  # Built-in and custom tools
├── workflows/              # Orchestration logic
├── ui/                     # Web interface
├── data/                   # Sample datasets
├── outputs/                # Generated reports and visualizations
├── tests/                  # Test cases
├── docs/                   # Documentation
└── main.py                 # Entry point
```

## Requirements

- Python 3.9+
- CrewAI
- Pandas, NumPy, Matplotlib, Seaborn
- Streamlit (for UI)
- OpenAI API key

## Evaluation Metrics

The system tracks:
- Task completion accuracy
- Processing efficiency
- Error handling effectiveness
- User experience quality
