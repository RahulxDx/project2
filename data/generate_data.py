# data/generate_data.py
import numpy as np
import pandas as pd
from sklearn.preprocessing import StandardScaler
import os

def generate_raw(n=3000, random_state=42):
    """Generate synthetic B2B lead data"""
    rng = np.random.RandomState(random_state)
    
    company_size = rng.randint(5, 10000, size=n)
    annual_revenue = (company_size * rng.uniform(0.5, 15.0, size=n)) * 1000
    website_visits = rng.poisson(lam=20, size=n) + (company_size // 200)
    email_open_rate = np.clip(rng.normal(0.18, 0.12, size=n), 0, 1)
    engagement_score = np.clip(rng.normal(50, 25, size=n), 0, 100)
    last_contact_days = rng.randint(0, 720, size=n)
    previous_deal_value = np.round(rng.exponential(scale=5000, size=n), 2)
    industry = rng.choice(['SaaS', 'Finance', 'Manufacturing', 'Retail', 'Healthcare', 'Education'], size=n)

    # Simulate conversion probability with realistic business logic
    prob = (
        0.00004 * company_size +
        0.00000002 * annual_revenue +
        0.03 * website_visits +
        1.0 * email_open_rate +
        0.01 * engagement_score -
        0.0008 * last_contact_days +
        0.00015 * previous_deal_value
    )
    prob = 1 / (1 + np.exp(-(prob - np.mean(prob))))
    conversion = (rng.rand(n) < prob).astype(int)

    df = pd.DataFrame({
        'company_size': company_size,
        'annual_revenue': np.round(annual_revenue, 2),
        'website_visits': website_visits,
        'email_open_rate': np.round(email_open_rate, 4),
        'engagement_score': np.round(engagement_score, 2),
        'last_contact_days': last_contact_days,
        'previous_deal_value': previous_deal_value,
        'industry': industry,
        'conversion': conversion
    })
    return df


def preprocess_and_save(df, out_path='data/preprocessed_leads.csv'):
    """Preprocess data and save to CSV"""
    df2 = df.copy()
    
    # Introduce missing values for realism
    rng = np.random.RandomState(0)
    for col in ['annual_revenue', 'email_open_rate', 'engagement_score']:
        mask = rng.rand(len(df2)) < 0.02
        df2.loc[mask, col] = np.nan
    
    # Fill missing values with median
    numeric_cols = ['company_size', 'annual_revenue', 'website_visits', 'email_open_rate', 
                    'engagement_score', 'last_contact_days', 'previous_deal_value']
    for col in numeric_cols:
        if df2[col].isnull().any():
            df2[col].fillna(df2[col].median(), inplace=True)
    
    # One-hot encode industry (manual encoding for better control)
    industry_dummies = pd.get_dummies(df2['industry'], prefix='industry', drop_first=True)
    df_final = pd.concat([df2.drop(columns=['industry']), industry_dummies], axis=1)
    
    # Save unscaled data (scaling will be done during training)
    os.makedirs(os.path.dirname(out_path) or '.', exist_ok=True)
    df_final.to_csv(out_path, index=False)
    print(f"✓ Preprocessed dataset saved to {out_path}")
    print(f"  Rows: {len(df_final)}, Columns: {len(df_final.columns)}")
    print(f"  Conversion rate: {df_final['conversion'].mean():.2%}")


if __name__ == '__main__':
    script_dir = os.path.dirname(os.path.abspath(__file__))
    output_path = os.path.join(script_dir, 'preprocessed_leads.csv')
    
    print("Generating synthetic B2B lead data...")
    df = generate_raw(n=3000)
    preprocess_and_save(df, out_path=output_path)