"""
Visualization Agent - Specialized agent for creating charts and visual representations
"""

from crewai import Agent
from typing import Dict, Any, List
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os

class VisualizationAgent:
    """
    Specialized agent for data visualization and chart creation.
    Creates interactive and static visualizations to communicate insights effectively.
    """
    
    def __init__(self, llm_config: Dict[str, Any]):
        self.llm_config = llm_config
        self.agent = self._create_agent()
        self.visualization_history = []
        self.chart_recommendations = []
    
    def _create_agent(self) -> Agent:
        """Create the visualization agent with specific expertise"""
        
        return Agent(
            role="Data Visualization Expert",
            goal="""Create compelling, clear, and informative visualizations that 
                    effectively communicate data insights and patterns to stakeholders 
                    through appropriate chart types and design principles.""",
            
            backstory="""You are a skilled data visualization specialist with expertise 
                        in creating both static and interactive visualizations. You understand 
                        the principles of effective visual communication and data storytelling.
                        
                        Your expertise includes:
                        - Selecting appropriate chart types for different data types
                        - Creating clear, aesthetically pleasing visualizations
                        - Interactive dashboard development
                        - Statistical plot creation and interpretation
                        - Color theory and accessibility considerations
                        - Multi-dimensional data representation
                        
                        You ensure that every visualization serves a clear purpose and 
                        enhances understanding of the underlying data patterns.""",
            
            verbose=True,
            allow_delegation=False,
            max_iter=3,
            memory=True
        )
    
    def create_exploratory_visualizations(self, data_path: str, output_dir: str = "outputs") -> Dict[str, Any]:
        """
        Create a comprehensive set of exploratory visualizations
        
        Args:
            data_path: Path to the dataset
            output_dir: Directory to save visualizations
            
        Returns:
            Visualization results and file paths
        """
        
        try:
            df = pd.read_csv(data_path)
            numeric_cols = df.select_dtypes(include=['number']).columns
            categorical_cols = df.select_dtypes(include=['object']).columns
            
            os.makedirs(output_dir, exist_ok=True)
            
            visualization_results = {
                "charts_created": [],
                "chart_files": [],
                "insights": [],
                "interactive_charts": []
            }
            
            # 1. Distribution plots for numeric variables
            if len(numeric_cols) > 0:
                self._create_distribution_plots(df, numeric_cols, output_dir, visualization_results)
            
            # 2. Categorical variable plots
            if len(categorical_cols) > 0:
                self._create_categorical_plots(df, categorical_cols, output_dir, visualization_results)
            
            # 3. Correlation heatmap
            if len(numeric_cols) > 1:
                self._create_correlation_heatmap(df, numeric_cols, output_dir, visualization_results)
            
            # 4. Interactive dashboard components
            self._create_interactive_charts(df, output_dir, visualization_results)
            
            # 5. Summary statistics visualization
            self._create_summary_visualization(df, output_dir, visualization_results)
            
            self.visualization_history.append({
                "timestamp": pd.Timestamp.now(),
                "data_path": data_path,
                "results": visualization_results
            })
            
            return visualization_results
            
        except Exception as e:
            return {"error": f"Failed to create visualizations: {str(e)}"}
    
    def _create_distribution_plots(self, df: pd.DataFrame, numeric_cols: List[str], 
                                 output_dir: str, results: Dict[str, Any]):
        """Create distribution plots for numeric variables"""
        
        # Set style
        plt.style.use('seaborn-v0_8')
        
        # Create subplots for distributions
        n_cols = min(3, len(numeric_cols))
        n_rows = (len(numeric_cols) + n_cols - 1) // n_cols
        
        fig, axes = plt.subplots(n_rows, n_cols, figsize=(15, 5*n_rows))
        if n_rows == 1:
            axes = [axes] if n_cols == 1 else axes
        else:
            axes = axes.flatten()
        
        for i, col in enumerate(numeric_cols):
            if i < len(axes):
                # Histogram with KDE
                sns.histplot(data=df, x=col, kde=True, ax=axes[i])
                axes[i].set_title(f'Distribution of {col}')
                axes[i].tick_params(axis='x', rotation=45)
        
        # Hide unused subplots
        for i in range(len(numeric_cols), len(axes)):
            axes[i].set_visible(False)
        
        plt.tight_layout()
        dist_file = os.path.join(output_dir, 'distributions.png')
        plt.savefig(dist_file, dpi=300, bbox_inches='tight')
        plt.close()
        
        results["charts_created"].append("Distribution plots")
        results["chart_files"].append(dist_file)
    
    def _create_categorical_plots(self, df: pd.DataFrame, categorical_cols: List[str], 
                                output_dir: str, results: Dict[str, Any]):
        """Create plots for categorical variables"""
        
        for col in categorical_cols[:4]:  # Limit to first 4 categorical columns
            plt.figure(figsize=(12, 6))
            
            # Value counts plot
            value_counts = df[col].value_counts().head(10)
            
            plt.subplot(1, 2, 1)
            value_counts.plot(kind='bar')
            plt.title(f'Top 10 Values in {col}')
            plt.xticks(rotation=45)
            
            # Pie chart for top categories
            plt.subplot(1, 2, 2)
            value_counts.head(5).plot(kind='pie', autopct='%1.1f%%')
            plt.title(f'Top 5 Categories in {col}')
            
            plt.tight_layout()
            cat_file = os.path.join(output_dir, f'categorical_{col.replace(" ", "_")}.png')
            plt.savefig(cat_file, dpi=300, bbox_inches='tight')
            plt.close()
            
            results["charts_created"].append(f"Categorical analysis - {col}")
            results["chart_files"].append(cat_file)
    
    def _create_correlation_heatmap(self, df: pd.DataFrame, numeric_cols: List[str], 
                                  output_dir: str, results: Dict[str, Any]):
        """Create correlation heatmap"""
        
        plt.figure(figsize=(10, 8))
        correlation_matrix = df[numeric_cols].corr()
        
        mask = correlation_matrix.isnull()
        sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0,
                   square=True, fmt='.2f', mask=mask)
        plt.title('Correlation Matrix')
        plt.tight_layout()
        
        corr_file = os.path.join(output_dir, 'correlation_heatmap.png')
        plt.savefig(corr_file, dpi=300, bbox_inches='tight')
        plt.close()
        
        results["charts_created"].append("Correlation heatmap")
        results["chart_files"].append(corr_file)
    
    def _create_interactive_charts(self, df: pd.DataFrame, output_dir: str, results: Dict[str, Any]):
        """Create interactive visualizations using Plotly"""
        
        numeric_cols = df.select_dtypes(include=['number']).columns
        
        if len(numeric_cols) >= 2:
            # Interactive scatter plot
            fig = px.scatter_matrix(df[numeric_cols.tolist()[:4]], 
                                  title="Interactive Scatter Plot Matrix")
            fig.update_layout(height=600)
            
            scatter_file = os.path.join(output_dir, 'interactive_scatter.html')
            fig.write_html(scatter_file)
            
            results["interactive_charts"].append({
                "type": "scatter_matrix",
                "file": scatter_file,
                "description": "Interactive scatter plot matrix"
            })
        
        # Box plots for numeric variables
        if len(numeric_cols) > 0:
            fig = go.Figure()
            
            for col in numeric_cols[:6]:  # Limit to 6 columns
                fig.add_trace(go.Box(y=df[col], name=col))
            
            fig.update_layout(title="Interactive Box Plots", height=500)
            
            box_file = os.path.join(output_dir, 'interactive_boxplots.html')
            fig.write_html(box_file)
            
            results["interactive_charts"].append({
                "type": "box_plots",
                "file": box_file,
                "description": "Interactive box plots for outlier detection"
            })
    
    def _create_summary_visualization(self, df: pd.DataFrame, output_dir: str, results: Dict[str, Any]):
        """Create summary statistics visualization"""
        
        # Dataset overview
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        
        # 1. Data types distribution
        type_counts = df.dtypes.value_counts()
        axes[0, 0].pie(type_counts.values, labels=type_counts.index, autopct='%1.1f%%')
        axes[0, 0].set_title('Data Types Distribution')
        
        # 2. Missing values heatmap
        missing_data = df.isnull().sum().sort_values(ascending=False)
        if missing_data.sum() > 0:
            missing_data[missing_data > 0].plot(kind='bar', ax=axes[0, 1])
            axes[0, 1].set_title('Missing Values by Column')
            axes[0, 1].tick_params(axis='x', rotation=45)
        else:
            axes[0, 1].text(0.5, 0.5, 'No Missing Values', ha='center', va='center')
            axes[0, 1].set_title('Missing Values by Column')
        
        # 3. Dataset shape info
        shape_info = f"Rows: {df.shape[0]:,}\nColumns: {df.shape[1]:,}\nCells: {df.shape[0] * df.shape[1]:,}"
        axes[1, 0].text(0.5, 0.5, shape_info, ha='center', va='center', fontsize=14)
        axes[1, 0].set_title('Dataset Dimensions')
        axes[1, 0].axis('off')
        
        # 4. Memory usage
        memory_usage = df.memory_usage(deep=True)
        memory_usage[memory_usage > 0].plot(kind='bar', ax=axes[1, 1])
        axes[1, 1].set_title('Memory Usage by Column (bytes)')
        axes[1, 1].tick_params(axis='x', rotation=45)
        
        plt.tight_layout()
        summary_file = os.path.join(output_dir, 'dataset_summary.png')
        plt.savefig(summary_file, dpi=300, bbox_inches='tight')
        plt.close()
        
        results["charts_created"].append("Dataset summary")
        results["chart_files"].append(summary_file)
    
    def create_custom_visualization(self, data_path: str, chart_config: Dict[str, Any], 
                                  output_dir: str = "outputs") -> Dict[str, Any]:
        """
        Create custom visualization based on specific requirements
        
        Args:
            data_path: Path to the dataset
            chart_config: Configuration for the chart
            output_dir: Directory to save the chart
            
        Returns:
            Custom visualization results
        """
        
        try:
            df = pd.read_csv(data_path)
            chart_type = chart_config.get("type", "scatter")
            
            os.makedirs(output_dir, exist_ok=True)
            
            if chart_type == "scatter":
                fig = px.scatter(df, 
                               x=chart_config.get("x_column"),
                               y=chart_config.get("y_column"),
                               color=chart_config.get("color_column"),
                               title=chart_config.get("title", "Custom Scatter Plot"))
            
            elif chart_type == "line":
                fig = px.line(df,
                            x=chart_config.get("x_column"),
                            y=chart_config.get("y_column"),
                            title=chart_config.get("title", "Custom Line Plot"))
            
            elif chart_type == "bar":
                fig = px.bar(df,
                           x=chart_config.get("x_column"),
                           y=chart_config.get("y_column"),
                           title=chart_config.get("title", "Custom Bar Chart"))
            
            else:
                return {"error": f"Unsupported chart type: {chart_type}"}
            
            # Save chart
            chart_file = os.path.join(output_dir, f"custom_{chart_type}.html")
            fig.write_html(chart_file)
            
            return {
                "status": "success",
                "chart_type": chart_type,
                "file_path": chart_file,
                "config_used": chart_config
            }
            
        except Exception as e:
            return {"error": f"Failed to create custom visualization: {str(e)}"}
    
    def get_visualization_summary(self) -> Dict[str, Any]:
        """Get summary of all visualizations created"""
        
        return {
            "total_visualizations": len(self.visualization_history),
            "chart_types_created": list(set([
                chart for history in self.visualization_history 
                for chart in history["results"]["charts_created"]
            ])),
            "latest_session": self.visualization_history[-1] if self.visualization_history else None
        }
