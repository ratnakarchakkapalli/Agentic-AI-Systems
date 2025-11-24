"""
Statistical Analysis Agent - Specialized agent for statistical computations and insights
"""

from crewai import Agent
from typing import Dict, Any, List
import pandas as pd
import numpy as np
from scipy import stats
import json

class StatisticalAnalysisAgent:
    """
    Specialized agent for statistical analysis, hypothesis testing, and insights generation.
    Provides descriptive statistics, correlation analysis, and statistical tests.
    """
    
    def __init__(self, llm_config: Dict[str, Any]):
        self.llm_config = llm_config
        self.agent = self._create_agent()
        self.analysis_history = []
        self.insights = []
    
    def _create_agent(self) -> Agent:
        """Create the statistical analysis agent with specific expertise"""
        
        return Agent(
            role="Statistical Analysis Expert",
            goal="""Perform comprehensive statistical analysis to uncover patterns, 
                    relationships, and insights in data through rigorous statistical 
                    methods and hypothesis testing.""",
            
            backstory="""You are a seasoned statistician with deep expertise in statistical 
                        analysis, hypothesis testing, and data interpretation. You excel at 
                        uncovering hidden patterns and providing statistically sound insights.
                        
                        Your expertise includes:
                        - Descriptive and inferential statistics
                        - Correlation and regression analysis
                        - Hypothesis testing and significance testing
                        - Distribution analysis and normality testing
                        - Statistical modeling and validation
                        - Insight generation and interpretation
                        
                        You ensure all analyses are statistically rigorous and provide 
                        clear, actionable insights backed by solid statistical evidence.""",
            
            verbose=True,
            allow_delegation=False,
            max_iter=3,
            memory=True
        )
    
    def perform_descriptive_analysis(self, data_path: str) -> Dict[str, Any]:
        """
        Perform comprehensive descriptive statistical analysis
        
        Args:
            data_path: Path to the cleaned dataset
            
        Returns:
            Descriptive analysis results
        """
        
        try:
            df = pd.read_csv(data_path)
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            categorical_cols = df.select_dtypes(include=['object']).columns
            
            analysis_results = {
                "dataset_summary": {
                    "total_rows": len(df),
                    "total_columns": len(df.columns),
                    "numeric_columns": len(numeric_cols),
                    "categorical_columns": len(categorical_cols)
                },
                "numeric_analysis": {},
                "categorical_analysis": {},
                "distribution_analysis": {},
                "key_insights": []
            }
            
            # Numeric column analysis
            if len(numeric_cols) > 0:
                numeric_stats = df[numeric_cols].describe()
                
                for col in numeric_cols:
                    col_data = df[col].dropna()
                    
                    analysis_results["numeric_analysis"][col] = {
                        "count": int(col_data.count()),
                        "mean": float(col_data.mean()),
                        "median": float(col_data.median()),
                        "std": float(col_data.std()),
                        "min": float(col_data.min()),
                        "max": float(col_data.max()),
                        "skewness": float(stats.skew(col_data)),
                        "kurtosis": float(stats.kurtosis(col_data)),
                        "variance": float(col_data.var()),
                        "range": float(col_data.max() - col_data.min()),
                        "coefficient_of_variation": float(col_data.std() / col_data.mean()) if col_data.mean() != 0 else 0
                    }
                    
                    # Distribution testing
                    try:
                        shapiro_stat, shapiro_p = stats.shapiro(col_data.sample(min(5000, len(col_data))))
                        analysis_results["distribution_analysis"][col] = {
                            "normality_test": {
                                "test": "Shapiro-Wilk",
                                "statistic": float(shapiro_stat),
                                "p_value": float(shapiro_p),
                                "is_normal": shapiro_p > 0.05
                            }
                        }
                    except Exception as e:
                        analysis_results["distribution_analysis"][col] = {
                            "normality_test": {"error": str(e)}
                        }
            
            # Categorical column analysis
            if len(categorical_cols) > 0:
                for col in categorical_cols:
                    value_counts = df[col].value_counts()
                    
                    analysis_results["categorical_analysis"][col] = {
                        "unique_values": int(df[col].nunique()),
                        "most_frequent": str(value_counts.index[0]),
                        "most_frequent_count": int(value_counts.iloc[0]),
                        "least_frequent": str(value_counts.index[-1]),
                        "least_frequent_count": int(value_counts.iloc[-1]),
                        "value_distribution": value_counts.head(10).to_dict()
                    }
            
            # Generate key insights
            analysis_results["key_insights"] = self._generate_descriptive_insights(analysis_results)
            
            self.analysis_history.append({
                "type": "descriptive_analysis",
                "timestamp": pd.Timestamp.now(),
                "results": analysis_results
            })
            
            return analysis_results
            
        except Exception as e:
            return {"error": f"Failed to perform descriptive analysis: {str(e)}"}
    
    def perform_correlation_analysis(self, data_path: str) -> Dict[str, Any]:
        """
        Perform correlation analysis between numeric variables
        
        Args:
            data_path: Path to the dataset
            
        Returns:
            Correlation analysis results
        """
        
        try:
            df = pd.read_csv(data_path)
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            
            if len(numeric_cols) < 2:
                return {"error": "Need at least 2 numeric columns for correlation analysis"}
            
            # Calculate correlation matrix
            correlation_matrix = df[numeric_cols].corr()
            
            # Find strong correlations
            strong_correlations = []
            for i in range(len(correlation_matrix.columns)):
                for j in range(i+1, len(correlation_matrix.columns)):
                    corr_value = correlation_matrix.iloc[i, j]
                    if abs(corr_value) > 0.7:  # Strong correlation threshold
                        strong_correlations.append({
                            "variable1": correlation_matrix.columns[i],
                            "variable2": correlation_matrix.columns[j],
                            "correlation": float(corr_value),
                            "strength": "strong" if abs(corr_value) > 0.8 else "moderate"
                        })
            
            correlation_results = {
                "correlation_matrix": correlation_matrix.to_dict(),
                "strong_correlations": strong_correlations,
                "correlation_insights": self._generate_correlation_insights(strong_correlations),
                "heatmap_data": correlation_matrix.values.tolist(),
                "column_names": list(correlation_matrix.columns)
            }
            
            self.analysis_history.append({
                "type": "correlation_analysis",
                "timestamp": pd.Timestamp.now(),
                "results": correlation_results
            })
            
            return correlation_results
            
        except Exception as e:
            return {"error": f"Failed to perform correlation analysis: {str(e)}"}
    
    def perform_hypothesis_testing(self, data_path: str, test_params: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform statistical hypothesis testing
        
        Args:
            data_path: Path to the dataset
            test_params: Parameters for the test
            
        Returns:
            Hypothesis testing results
        """
        
        try:
            df = pd.read_csv(data_path)
            test_type = test_params.get("test_type", "t_test")
            
            test_results = {
                "test_type": test_type,
                "parameters": test_params,
                "results": {}
            }
            
            if test_type == "t_test" and "column1" in test_params and "column2" in test_params:
                # Two-sample t-test
                col1_data = df[test_params["column1"]].dropna()
                col2_data = df[test_params["column2"]].dropna()
                
                t_stat, p_value = stats.ttest_ind(col1_data, col2_data)
                
                test_results["results"] = {
                    "t_statistic": float(t_stat),
                    "p_value": float(p_value),
                    "significant": p_value < 0.05,
                    "confidence_level": 0.95,
                    "interpretation": "Reject null hypothesis" if p_value < 0.05 else "Fail to reject null hypothesis"
                }
            
            elif test_type == "chi_square" and "column1" in test_params and "column2" in test_params:
                # Chi-square test of independence
                contingency_table = pd.crosstab(df[test_params["column1"]], df[test_params["column2"]])
                chi2_stat, p_value, dof, expected = stats.chi2_contingency(contingency_table)
                
                test_results["results"] = {
                    "chi2_statistic": float(chi2_stat),
                    "p_value": float(p_value),
                    "degrees_of_freedom": int(dof),
                    "significant": p_value < 0.05,
                    "contingency_table": contingency_table.to_dict()
                }
            
            self.analysis_history.append({
                "type": "hypothesis_testing",
                "timestamp": pd.Timestamp.now(),
                "results": test_results
            })
            
            return test_results
            
        except Exception as e:
            return {"error": f"Failed to perform hypothesis testing: {str(e)}"}
    
    def _generate_descriptive_insights(self, analysis_results: Dict[str, Any]) -> List[str]:
        """Generate insights from descriptive analysis"""
        
        insights = []
        
        # Insights from numeric analysis
        numeric_analysis = analysis_results.get("numeric_analysis", {})
        for col, stats_dict in numeric_analysis.items():
            if stats_dict.get("skewness", 0) > 1:
                insights.append(f"{col} shows high positive skewness (right-tailed distribution)")
            elif stats_dict.get("skewness", 0) < -1:
                insights.append(f"{col} shows high negative skewness (left-tailed distribution)")
            
            if stats_dict.get("coefficient_of_variation", 0) > 1:
                insights.append(f"{col} has high variability (CV > 1)")
        
        # Insights from categorical analysis
        categorical_analysis = analysis_results.get("categorical_analysis", {})
        for col, cat_stats in categorical_analysis.items():
            if cat_stats.get("unique_values", 0) > 20:
                insights.append(f"{col} has many unique values ({cat_stats['unique_values']}), consider grouping")
        
        return insights
    
    def _generate_correlation_insights(self, correlations: List[Dict[str, Any]]) -> List[str]:
        """Generate insights from correlation analysis"""
        
        insights = []
        
        for corr in correlations:
            direction = "positive" if corr["correlation"] > 0 else "negative"
            insights.append(
                f"Strong {direction} correlation ({corr['correlation']:.3f}) between "
                f"{corr['variable1']} and {corr['variable2']}"
            )
        
        if not correlations:
            insights.append("No strong correlations found between numeric variables")
        
        return insights
    
    def get_analysis_summary(self) -> Dict[str, Any]:
        """Get summary of all statistical analyses performed"""
        
        return {
            "total_analyses": len(self.analysis_history),
            "analysis_types": list(set([a["type"] for a in self.analysis_history])),
            "latest_insights": self.insights[-10:] if self.insights else [],
            "analysis_history": self.analysis_history[-3:] if self.analysis_history else []
        }
