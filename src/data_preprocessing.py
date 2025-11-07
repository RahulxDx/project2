# src/data_preprocessing.py
import pandas as pd
import numpy as np


def load_preprocessed(path):
    """Load preprocessed dataset from CSV"""
    df = pd.read_csv(path)
    return df


def get_feature_matrix(df, target_col='conversion'):
    """
    Separate features and target variable
    
    Returns:
        X: Feature matrix (DataFrame)
        y: Target vector (numpy array) or None
        feature_cols: List of feature column names
    """
    df2 = df.copy()
    
    if target_col in df2.columns:
        y = df2[target_col].values
        X = df2.drop(columns=[target_col])
    else:
        y = None
        X = df2
    
    feature_cols = X.columns.tolist()
    return X, y, feature_cols


def prepare_for_training(df_path):
    """
    Load data and prepare for model training
    
    Returns:
        X: Feature DataFrame
        y: Target array
        feature_cols: List of feature names
    """
    df = load_preprocessed(df_path)
    X, y, feature_cols = get_feature_matrix(df)
    return X, y, feature_cols


def align_features(df, expected_features):
    """
    Align DataFrame columns with expected feature set
    Used for prediction to ensure feature consistency
    
    Args:
        df: Input DataFrame
        expected_features: List of expected feature names
    
    Returns:
        DataFrame with aligned features
    """
    df_aligned = df.copy()
    
    # Add missing columns with zeros
    for col in expected_features:
        if col not in df_aligned.columns:
            df_aligned[col] = 0.0
    
    # Keep only expected features in correct order
    df_aligned = df_aligned[expected_features]
    
    return df_aligned