"""
Data Cleaning Agent - Specialized agent for data preprocessing and quality assessment
"""

from crewai import Agent
from typing import Dict, Any, List
import pandas as pd
import numpy as np

class DataCleaningAgent:
    """
    Specialized agent for data cleaning, preprocessing, and quality assessment.
    Handles missing values, outliers, data type conversions, and validation.
    """
    
    def __init__(self, llm_config: Dict[str, Any]):
        self.llm_config = llm_config
        self.agent = self._create_agent()
        self.cleaning_history = []
        self.quality_metrics = {}
    
    def _create_agent(self) -> Agent:
        """Create the data cleaning agent with specific expertise"""
        
        return Agent(
            role="Data Cleaning Specialist",
            goal="""Ensure data quality and integrity by performing comprehensive data 
                    cleaning, preprocessing, and validation to prepare datasets for 
                    accurate analysis.""",
            
            backstory="""You are a meticulous data quality expert with extensive experience 
                        in data preprocessing and cleaning. You have a keen eye for detecting 
                        data inconsistencies, missing values, outliers, and quality issues.
                        
                        Your expertise includes:
                        - Identifying and handling missing data patterns
                        - Detecting and treating outliers appropriately
                        - Standardizing data formats and types
                        - Validating data integrity and consistency
                        - Creating data quality reports and recommendations
                        
                        You understand that clean, high-quality data is the foundation of 
                        reliable analysis and take pride in delivering pristine datasets.""",
            
            verbose=True,
            allow_delegation=False,
            max_iter=3,
            memory=True
        )
    
    def assess_data_quality(self, data_path: str) -> Dict[str, Any]:
        """
        Perform comprehensive data quality assessment
        
        Args:
            data_path: Path to the dataset
            
        Returns:
            Data quality assessment report
        """
        
        try:
            # Load data
            df = pd.read_csv(data_path)
            
            quality_report = {
                "dataset_info": {
                    "shape": df.shape,
                    "columns": list(df.columns),
                    "dtypes": df.dtypes.to_dict(),
                    "memory_usage": df.memory_usage(deep=True).sum()
                },
                "missing_data": {
                    "missing_counts": df.isnull().sum().to_dict(),
                    "missing_percentages": (df.isnull().sum() / len(df) * 100).to_dict(),
                    "total_missing": df.isnull().sum().sum()
                },
                "duplicates": {
                    "duplicate_rows": df.duplicated().sum(),
                    "duplicate_percentage": df.duplicated().sum() / len(df) * 100
                },
                "data_types": {
                    "numeric_columns": list(df.select_dtypes(include=[np.number]).columns),
                    "categorical_columns": list(df.select_dtypes(include=['object']).columns),
                    "datetime_columns": list(df.select_dtypes(include=['datetime']).columns)
                },
                "outliers": self._detect_outliers(df),
                "quality_score": self._calculate_quality_score(df)
            }
            
            self.quality_metrics = quality_report
            return quality_report
            
        except Exception as e:
            return {"error": f"Failed to assess data quality: {str(e)}"}
    
    def clean_data(self, data_path: str, cleaning_strategy: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Perform data cleaning based on quality assessment
        
        Args:
            data_path: Path to the dataset
            cleaning_strategy: Specific cleaning instructions
            
        Returns:
            Cleaning results and cleaned dataset path
        """
        
        try:
            df = pd.read_csv(data_path)
            original_shape = df.shape
            cleaning_actions = []
            
            # Default cleaning strategy
            if not cleaning_strategy:
                cleaning_strategy = {
                    "handle_missing": "auto",
                    "handle_duplicates": True,
                    "handle_outliers": "detect_only",
                    "standardize_types": True
                }
            
            # Handle missing values
            if cleaning_strategy.get("handle_missing") == "auto":
                for column in df.columns:
                    missing_pct = df[column].isnull().sum() / len(df) * 100
                    
                    if missing_pct > 50:
                        df = df.drop(columns=[column])
                        cleaning_actions.append(f"Dropped column '{column}' (>{missing_pct:.1f}% missing)")
                    elif df[column].dtype in ['int64', 'float64']:
                        df[column] = df[column].fillna(df[column].median())
                        cleaning_actions.append(f"Filled '{column}' missing values with median")
                    else:
                        df[column] = df[column].fillna(df[column].mode().iloc[0] if not df[column].mode().empty else 'Unknown')
                        cleaning_actions.append(f"Filled '{column}' missing values with mode")
            
            # Handle duplicates
            if cleaning_strategy.get("handle_duplicates"):
                initial_count = len(df)
                df = df.drop_duplicates()
                duplicates_removed = initial_count - len(df)
                if duplicates_removed > 0:
                    cleaning_actions.append(f"Removed {duplicates_removed} duplicate rows")
            
            # Standardize data types
            if cleaning_strategy.get("standardize_types"):
                for column in df.columns:
                    if df[column].dtype == 'object':
                        # Try to convert to numeric
                        try:
                            df[column] = pd.to_numeric(df[column])
                            cleaning_actions.append(f"Converted '{column}' to numeric")
                        except:
                            # Try to convert to datetime
                            try:
                                df[column] = pd.to_datetime(df[column])
                                cleaning_actions.append(f"Converted '{column}' to datetime")
                            except:
                                pass
            
            # Save cleaned data
            cleaned_path = data_path.replace('.csv', '_cleaned.csv')
            df.to_csv(cleaned_path, index=False)
            
            cleaning_result = {
                "status": "success",
                "original_shape": original_shape,
                "cleaned_shape": df.shape,
                "rows_removed": original_shape[0] - df.shape[0],
                "columns_removed": original_shape[1] - df.shape[1],
                "cleaning_actions": cleaning_actions,
                "cleaned_data_path": cleaned_path,
                "quality_improvement": self._calculate_quality_improvement(original_shape, df.shape)
            }
            
            self.cleaning_history.append(cleaning_result)
            return cleaning_result
            
        except Exception as e:
            return {"status": "error", "error": f"Failed to clean data: {str(e)}"}
    
    def _detect_outliers(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Detect outliers in numeric columns using IQR method"""
        
        outliers = {}
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            outlier_count = ((df[col] < lower_bound) | (df[col] > upper_bound)).sum()
            outliers[col] = {
                "count": int(outlier_count),
                "percentage": float(outlier_count / len(df) * 100),
                "bounds": {"lower": float(lower_bound), "upper": float(upper_bound)}
            }
        
        return outliers
    
    def _calculate_quality_score(self, df: pd.DataFrame) -> float:
        """Calculate overall data quality score (0-100)"""
        
        scores = []
        
        # Completeness score
        completeness = (1 - df.isnull().sum().sum() / (len(df) * len(df.columns))) * 100
        scores.append(completeness)
        
        # Uniqueness score
        uniqueness = (1 - df.duplicated().sum() / len(df)) * 100
        scores.append(uniqueness)
        
        # Consistency score (simplified - based on data types)
        consistency = 100  # Placeholder - would implement more sophisticated checks
        scores.append(consistency)
        
        return float(np.mean(scores))
    
    def _calculate_quality_improvement(self, original_shape: tuple, new_shape: tuple) -> float:
        """Calculate quality improvement percentage"""
        
        if original_shape[0] == 0:
            return 0.0
        
        # Simple metric based on data reduction efficiency
        reduction_ratio = (original_shape[0] - new_shape[0]) / original_shape[0]
        return float(min(reduction_ratio * 100, 100))
    
    def get_cleaning_summary(self) -> Dict[str, Any]:
        """Get summary of all cleaning operations performed"""
        
        return {
            "total_operations": len(self.cleaning_history),
            "latest_quality_metrics": self.quality_metrics,
            "cleaning_history": self.cleaning_history[-5:] if self.cleaning_history else []
        }
