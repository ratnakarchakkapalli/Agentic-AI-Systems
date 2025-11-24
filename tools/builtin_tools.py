"""
Built-in Tools for the Data Analysis Agentic System
"""

from crewai_tools import SerperDevTool, FileReadTool, DirectoryReadTool
from typing import Dict, Any, List
import requests
import pandas as pd
import json
import os

class WebSearchTool:
    """Web search tool for data-related research and context gathering"""
    
    def __init__(self, api_key: str = None):
        self.serper_tool = SerperDevTool(api_key=api_key) if api_key else None
        self.name = "web_search"
        self.description = "Search the web for data analysis insights, best practices, and domain-specific information"
    
    def search(self, query: str, max_results: int = 5) -> Dict[str, Any]:
        """
        Search for information related to data analysis
        
        Args:
            query: Search query
            max_results: Maximum number of results to return
            
        Returns:
            Search results with titles, URLs, and snippets
        """
        
        try:
            if self.serper_tool:
                results = self.serper_tool.run(query)
                return {
                    "status": "success",
                    "query": query,
                    "results": results,
                    "source": "serper"
                }
            else:
                # Fallback to mock results for demonstration
                return {
                    "status": "success",
                    "query": query,
                    "results": [
                        {
                            "title": f"Data Analysis Best Practices for {query}",
                            "url": "https://example.com/data-analysis-guide",
                            "snippet": f"Comprehensive guide on {query} in data analysis..."
                        }
                    ],
                    "source": "mock"
                }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "query": query
            }

class DataProcessingTool:
    """Tool for data transformation and processing operations"""
    
    def __init__(self):
        self.name = "data_processor"
        self.description = "Process and transform data for analysis"
        self.processing_history = []
    
    def process_data(self, data_path: str, operations: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Apply processing operations to dataset
        
        Args:
            data_path: Path to the dataset
            operations: List of processing operations to apply
            
        Returns:
            Processing results and output path
        """
        
        try:
            df = pd.read_csv(data_path)
            original_shape = df.shape
            applied_operations = []
            
            for operation in operations:
                op_type = operation.get("type")
                
                if op_type == "filter":
                    # Filter rows based on condition
                    column = operation.get("column")
                    condition = operation.get("condition")
                    value = operation.get("value")
                    
                    if condition == "greater_than":
                        df = df[df[column] > value]
                    elif condition == "less_than":
                        df = df[df[column] < value]
                    elif condition == "equals":
                        df = df[df[column] == value]
                    
                    applied_operations.append(f"Filtered {column} {condition} {value}")
                
                elif op_type == "aggregate":
                    # Group by and aggregate
                    group_by = operation.get("group_by")
                    agg_column = operation.get("column")
                    agg_function = operation.get("function", "mean")
                    
                    df = df.groupby(group_by)[agg_column].agg(agg_function).reset_index()
                    applied_operations.append(f"Aggregated {agg_column} by {group_by} using {agg_function}")
                
                elif op_type == "sort":
                    # Sort data
                    column = operation.get("column")
                    ascending = operation.get("ascending", True)
                    
                    df = df.sort_values(column, ascending=ascending)
                    applied_operations.append(f"Sorted by {column} ({'ascending' if ascending else 'descending'})")
                
                elif op_type == "select_columns":
                    # Select specific columns
                    columns = operation.get("columns")
                    df = df[columns]
                    applied_operations.append(f"Selected columns: {', '.join(columns)}")
            
            # Save processed data
            output_path = data_path.replace('.csv', '_processed.csv')
            df.to_csv(output_path, index=False)
            
            result = {
                "status": "success",
                "original_shape": original_shape,
                "processed_shape": df.shape,
                "operations_applied": applied_operations,
                "output_path": output_path,
                "records_processed": len(df)
            }
            
            self.processing_history.append(result)
            return result
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "data_path": data_path
            }
    
    def get_processing_summary(self) -> Dict[str, Any]:
        """Get summary of all processing operations"""
        return {
            "total_operations": len(self.processing_history),
            "latest_operations": self.processing_history[-3:] if self.processing_history else []
        }

class ReportGeneratorTool:
    """Tool for generating formatted reports and documentation"""
    
    def __init__(self):
        self.name = "report_generator"
        self.description = "Generate formatted analysis reports and documentation"
        self.reports_generated = []
    
    def generate_analysis_report(self, analysis_results: Dict[str, Any], 
                               output_path: str = "outputs/analysis_report.md") -> Dict[str, Any]:
        """
        Generate comprehensive analysis report
        
        Args:
            analysis_results: Results from various analysis steps
            output_path: Path to save the report
            
        Returns:
            Report generation results
        """
        
        try:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            report_content = self._format_report(analysis_results)
            
            with open(output_path, 'w') as f:
                f.write(report_content)
            
            # Also generate JSON summary
            json_path = output_path.replace('.md', '_summary.json')
            with open(json_path, 'w') as f:
                json.dump(analysis_results, f, indent=2, default=str)
            
            result = {
                "status": "success",
                "report_path": output_path,
                "json_summary_path": json_path,
                "sections_included": self._get_report_sections(analysis_results),
                "report_length": len(report_content)
            }
            
            self.reports_generated.append(result)
            return result
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "output_path": output_path
            }
    
    def _format_report(self, results: Dict[str, Any]) -> str:
        """Format analysis results into markdown report"""
        
        report = "# Data Analysis Report\n\n"
        report += f"**Generated on:** {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        # Executive Summary
        report += "## Executive Summary\n\n"
        if "data_quality_score" in results:
            report += f"- **Data Quality Score:** {results['data_quality_score']:.1f}/100\n"
        if "dataset_overview" in results:
            overview = results["dataset_overview"]
            report += f"- **Dataset Shape:** {overview.get('rows', 'N/A')} rows × {overview.get('columns', 'N/A')} columns\n"
            report += f"- **Missing Values:** {overview.get('missing_values_total', 'N/A')} total\n"
        report += "\n"
        
        # Data Quality Assessment
        if "quality_issues" in results:
            report += "## Data Quality Issues\n\n"
            issues = results["quality_issues"]
            if not issues:
                report += "No significant quality issues detected.\n\n"
            else:
                for issue in issues:
                    report += f"- **{issue.get('type', 'Unknown')}:** {issue.get('description', 'No description')}\n"
                report += "\n"
        
        # Statistical Summary
        if "statistical_summary" in results:
            report += "## Statistical Summary\n\n"
            report += "Key statistical findings from the analysis.\n\n"
        
        # Key Insights
        if "insights" in results:
            report += "## Key Insights\n\n"
            insights = results["insights"]
            if isinstance(insights, list):
                for insight in insights:
                    report += f"- {insight}\n"
            else:
                report += str(insights)
            report += "\n"
        
        # Recommendations
        if "recommendations" in results:
            report += "## Recommendations\n\n"
            recommendations = results["recommendations"]
            if isinstance(recommendations, list):
                for rec in recommendations:
                    report += f"- {rec}\n"
            else:
                report += str(recommendations)
            report += "\n"
        
        # Technical Details
        report += "## Technical Details\n\n"
        report += "### Analysis Parameters\n"
        report += f"- Analysis Type: {results.get('analysis_type', 'Comprehensive')}\n"
        report += f"- Tools Used: Data Profiler, Statistical Analysis, Visualization\n"
        report += f"- Processing Time: {results.get('processing_time', 'N/A')}\n\n"
        
        return report
    
    def _get_report_sections(self, results: Dict[str, Any]) -> List[str]:
        """Get list of sections included in the report"""
        sections = ["Executive Summary", "Technical Details"]
        
        if "quality_issues" in results:
            sections.append("Data Quality Issues")
        if "statistical_summary" in results:
            sections.append("Statistical Summary")
        if "insights" in results:
            sections.append("Key Insights")
        if "recommendations" in results:
            sections.append("Recommendations")
        
        return sections
    
    def generate_visualization_report(self, viz_results: Dict[str, Any], 
                                    output_path: str = "outputs/visualization_report.html") -> Dict[str, Any]:
        """Generate HTML report with embedded visualizations"""
        
        try:
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            html_content = self._format_html_report(viz_results)
            
            with open(output_path, 'w') as f:
                f.write(html_content)
            
            return {
                "status": "success",
                "report_path": output_path,
                "charts_included": len(viz_results.get("chart_files", [])),
                "interactive_charts": len(viz_results.get("interactive_charts", []))
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    def _format_html_report(self, viz_results: Dict[str, Any]) -> str:
        """Format visualization results into HTML report"""
        
        html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Data Visualization Report</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; }
                h1, h2 { color: #333; }
                .chart-container { margin: 20px 0; text-align: center; }
                .chart-description { font-style: italic; margin-bottom: 10px; }
                img { max-width: 100%; height: auto; }
            </style>
        </head>
        <body>
            <h1>Data Visualization Report</h1>
        """
        
        # Add chart sections
        for chart_file in viz_results.get("chart_files", []):
            chart_name = os.path.basename(chart_file).replace('.png', '').replace('_', ' ').title()
            html += f"""
            <div class="chart-container">
                <h2>{chart_name}</h2>
                <img src="{chart_file}" alt="{chart_name}">
            </div>
            """
        
        # Add interactive charts
        for interactive_chart in viz_results.get("interactive_charts", []):
            chart_name = interactive_chart.get("description", "Interactive Chart")
            chart_file = interactive_chart.get("file", "")
            html += f"""
            <div class="chart-container">
                <h2>{chart_name}</h2>
                <iframe src="{chart_file}" width="100%" height="500px"></iframe>
            </div>
            """
        
        html += """
        </body>
        </html>
        """
        
        return html

class FileProcessingTool:
    """Tool for file operations and data loading"""
    
    def __init__(self):
        self.name = "file_processor"
        self.description = "Handle file operations and data loading from various formats"
        self.file_read_tool = FileReadTool()
        self.directory_read_tool = DirectoryReadTool()
    
    def load_dataset(self, file_path: str) -> Dict[str, Any]:
        """Load dataset from various file formats"""
        
        try:
            if not os.path.exists(file_path):
                return {"status": "error", "error": f"File not found: {file_path}"}
            
            file_extension = os.path.splitext(file_path)[1].lower()
            
            if file_extension == '.csv':
                df = pd.read_csv(file_path)
            elif file_extension == '.json':
                df = pd.read_json(file_path)
            elif file_extension in ['.xlsx', '.xls']:
                df = pd.read_excel(file_path)
            else:
                return {"status": "error", "error": f"Unsupported file format: {file_extension}"}
            
            return {
                "status": "success",
                "file_path": file_path,
                "shape": df.shape,
                "columns": list(df.columns),
                "dtypes": df.dtypes.to_dict(),
                "preview": df.head().to_dict()
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "file_path": file_path
            }
    
    def list_data_files(self, directory: str = "data") -> Dict[str, Any]:
        """List all data files in a directory"""
        
        try:
            if not os.path.exists(directory):
                return {"status": "error", "error": f"Directory not found: {directory}"}
            
            data_extensions = ['.csv', '.json', '.xlsx', '.xls']
            data_files = []
            
            for file in os.listdir(directory):
                if any(file.lower().endswith(ext) for ext in data_extensions):
                    file_path = os.path.join(directory, file)
                    file_info = {
                        "name": file,
                        "path": file_path,
                        "size": os.path.getsize(file_path),
                        "extension": os.path.splitext(file)[1]
                    }
                    data_files.append(file_info)
            
            return {
                "status": "success",
                "directory": directory,
                "files_found": len(data_files),
                "files": data_files
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "directory": directory
            }
