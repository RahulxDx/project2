# src/prediction.py
import joblib
import pandas as pd
import numpy as np
from src.data_preprocessing import align_features


def load_artifacts(model_path='models/lead_model.joblib', 
                   scaler_path='models/scaler.joblib', 
                   feature_path='models/feature_cols.joblib'):
    """Load trained model, scaler, and feature list"""
    model = joblib.load(model_path)
    scaler = joblib.load(scaler_path)
    feature_cols = joblib.load(feature_path)
    return model, scaler, feature_cols


def predict_single(input_dict, 
                   model_path='models/lead_model.joblib', 
                   scaler_path='models/scaler.joblib', 
                   feature_path='models/feature_cols.joblib'):
    """
    Predict conversion probability for a single lead
    
    Args:
        input_dict: Dictionary with lead features
        model_path: Path to trained model
        scaler_path: Path to fitted scaler
        feature_path: Path to feature list
    
    Returns:
        float: Predicted probability of conversion
    """
    # Load artifacts
    model, scaler, feature_cols = load_artifacts(model_path, scaler_path, feature_path)
    
    # Create DataFrame from input
    df = pd.DataFrame([input_dict])
    
    # Align features with training data
    df_aligned = align_features(df, feature_cols)
    
    # Scale features
    X_scaled = scaler.transform(df_aligned.values)
    
    # Predict probability
    prob = model.predict_proba(X_scaled)[0, 1]
    
    return float(round(prob, 4))


def predict_batch(df, 
                  model_path='models/lead_model.joblib', 
                  scaler_path='models/scaler.joblib', 
                  feature_path='models/feature_cols.joblib'):
    """
    Predict conversion probabilities for multiple leads
    
    Args:
        df: DataFrame with lead features
        model_path: Path to trained model
        scaler_path: Path to fitted scaler
        feature_path: Path to feature list
    
    Returns:
        numpy array: Predicted probabilities
    """
    # Load artifacts
    model, scaler, feature_cols = load_artifacts(model_path, scaler_path, feature_path)
    
    # Align features
    df_aligned = align_features(df, feature_cols)
    
    # Scale features
    X_scaled = scaler.transform(df_aligned.values)
    
    # Predict probabilities
    probs = model.predict_proba(X_scaled)[:, 1]
    
    return probs


def classify_lead_quality(probability):
    """
    Classify lead quality based on conversion probability
    
    Args:
        probability: Predicted conversion probability
    
    Returns:
        tuple: (category, color, description)
    """
    if probability >= 0.7:
        return "Hot Lead", "🔴", "High conversion likelihood - immediate action required"
    elif probability >= 0.4:
        return "Warm Lead", "🟡", "Good potential - prioritize for follow-up"
    elif probability >= 0.2:
        return "Cold Lead", "🔵", "Lower priority - nurture campaign recommended"
    else:
        return "Very Cold Lead", "⚪", "Minimal engagement - long-term nurture only"


def get_lead_insights(input_dict, probability):
    """
    Generate insights about the lead based on features and score
    
    Args:
        input_dict: Lead feature dictionary
        probability: Predicted conversion probability
    
    Returns:
        dict: Insights and recommendations
    """
    insights = {
        'score': probability,
        'category': classify_lead_quality(probability)[0],
        'strengths': [],
        'weaknesses': [],
        'recommendations': []
    }
    
    # Analyze engagement
    if input_dict.get('engagement_score', 0) > 70:
        insights['strengths'].append("High engagement score")
    elif input_dict.get('engagement_score', 0) < 30:
        insights['weaknesses'].append("Low engagement - needs attention")
        insights['recommendations'].append("Increase touchpoint frequency")
    
    # Analyze email engagement
    if input_dict.get('email_open_rate', 0) > 0.3:
        insights['strengths'].append("Strong email engagement")
    elif input_dict.get('email_open_rate', 0) < 0.1:
        insights['weaknesses'].append("Poor email response")
        insights['recommendations'].append("Review email content and timing")
    
    # Analyze recency
    if input_dict.get('last_contact_days', 0) > 180:
        insights['weaknesses'].append("No recent contact")
        insights['recommendations'].append("Re-engagement campaign needed")
    
    # Analyze company size
    if input_dict.get('company_size', 0) > 1000:
        insights['strengths'].append("Enterprise-sized company")
        insights['recommendations'].append("Assign dedicated account manager")
    
    # Analyze website activity
    if input_dict.get('website_visits', 0) > 50:
        insights['strengths'].append("High website activity")
    elif input_dict.get('website_visits', 0) < 5:
        insights['weaknesses'].append("Limited website engagement")
        insights['recommendations'].append("Send targeted content to drive visits")
    
    return insights


if __name__ == '__main__':
    # Example usage
    sample_lead = {
        'company_size': 500,
        'annual_revenue': 5000000,
        'website_visits': 25,
        'email_open_rate': 0.25,
        'engagement_score': 60,
        'last_contact_days': 45,
        'previous_deal_value': 10000
    }
    
    try:
        score = predict_single(sample_lead)
        print(f"Lead Score: {score:.4f}")
        
        category, emoji, desc = classify_lead_quality(score)
        print(f"Category: {emoji} {category}")
        print(f"Description: {desc}")
        
        insights = get_lead_insights(sample_lead, score)
        print(f"\nStrengths: {insights['strengths']}")
        print(f"Weaknesses: {insights['weaknesses']}")
        print(f"Recommendations: {insights['recommendations']}")
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure to train the model first!")