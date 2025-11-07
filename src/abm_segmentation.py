# src/abm_segmentation.py
import joblib
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
import os
import pandas as pd
import numpy as np


def create_abm_clusters(data_csv='data/preprocessed_leads.csv', 
                        n_clusters=4, 
                        out_path='models/kmeans.joblib'):
    """
    Create ABM clusters using KMeans and save artifacts
    """
    print("=" * 60)
    print("CREATING ABM CLUSTERS")
    print("=" * 60)
    
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    
    # Load data
    print("\n1. Loading data...")
    df = pd.read_csv(data_csv)
    print(f"   Samples: {len(df)}")
    
    # Prepare features (exclude conversion if present)
    feature_cols = [c for c in df.columns if c != 'conversion']
    X = df[feature_cols].values
    
    # Scale features for clustering
    print("\n2. Scaling features...")
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Perform clustering
    print(f"\n3. Running KMeans (k={n_clusters})...")
    kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    labels = kmeans.fit_predict(X_scaled)
    
    # Add cluster labels to dataframe
    df['abm_cluster'] = labels
    
    # Save artifacts
    print("\n4. Saving artifacts...")
    joblib.dump(kmeans, out_path)
    joblib.dump(scaler, 'models/cluster_scaler.joblib')
    df.to_csv('models/clustered_leads.csv', index=False)
    
    print(f"   ✓ KMeans model saved to {out_path}")
    print(f"   ✓ Cluster scaler saved to models/cluster_scaler.joblib")
    print(f"   ✓ Clustered data saved to models/clustered_leads.csv")
    
    # Analyze clusters
    print("\n5. Cluster Analysis:")
    print("-" * 60)
    
    for cluster_id in range(n_clusters):
        cluster_data = df[df['abm_cluster'] == cluster_id]
        print(f"\n   Cluster {cluster_id}:")
        print(f"   - Size: {len(cluster_data)} leads ({len(cluster_data)/len(df)*100:.1f}%)")
        
        if 'conversion' in df.columns:
            conv_rate = cluster_data['conversion'].mean()
            print(f"   - Conversion rate: {conv_rate:.2%}")
        
        if 'engagement_score' in df.columns:
            avg_engagement = cluster_data['engagement_score'].mean()
            print(f"   - Avg engagement: {avg_engagement:.2f}")
        
        if 'company_size' in df.columns:
            avg_size = cluster_data['company_size'].mean()
            print(f"   - Avg company size: {avg_size:.0f}")
    
    print("\n" + "=" * 60)
    print("CLUSTERING COMPLETE")
    print("=" * 60 + "\n")
    
    return df


def cluster_recommendations(df):
    """
    Generate marketing recommendations for each cluster
    """
    if 'abm_cluster' not in df.columns:
        return {}
    
    recs = {}
    
    # Calculate cluster statistics
    summary = df.groupby('abm_cluster').agg({
        'conversion': ['count', 'mean'],
        'engagement_score': 'mean' if 'engagement_score' in df.columns else 'count',
        'company_size': 'mean' if 'company_size' in df.columns else 'count'
    }).reset_index()
    
    # Flatten column names
    summary.columns = ['cluster', 'count', 'conv_rate', 'avg_engagement', 'avg_company_size']
    
    # Generate recommendations based on conversion rate
    for _, row in summary.iterrows():
        cluster_id = int(row['cluster'])
        conv_rate = row['conv_rate']
        count = int(row['count'])
        
        if conv_rate > 0.6:
            priority = "🔴 HIGH PRIORITY"
            strategy = "Executive outreach, personalized demos, premium SLA offers"
            tactics = ["Assign dedicated account manager", "Schedule C-level meetings", 
                      "Offer custom pricing packages", "Priority implementation support"]
        elif conv_rate > 0.35:
            priority = "🟡 MEDIUM PRIORITY"
            strategy = "Targeted email campaigns, product-led demos, case studies"
            tactics = ["Send industry-specific case studies", "Invite to webinars",
                      "Offer free trial extensions", "Automated nurture sequences"]
        else:
            priority = "🟢 LOW PRIORITY"
            strategy = "Nurture campaigns, educational content, automated touchpoints"
            tactics = ["Add to drip campaigns", "Share blog content and whitepapers",
                      "Monitor engagement signals", "Quarterly check-ins"]
        
        recs[cluster_id] = {
            'priority': priority,
            'size': count,
            'conversion_rate': conv_rate,
            'strategy': strategy,
            'tactics': tactics
        }
    
    return recs


def get_cluster_summary(df):
    """
    Get detailed summary statistics for each cluster
    """
    if 'abm_cluster' not in df.columns:
        return None
    
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    numeric_cols = [c for c in numeric_cols if c != 'abm_cluster']
    
    summary = df.groupby('abm_cluster')[numeric_cols].mean().round(2)
    summary['count'] = df.groupby('abm_cluster').size()
    
    return summary


if __name__ == '__main__':
    df = create_abm_clusters()
    recs = cluster_recommendations(df)
    
    print("\nCluster Recommendations:")
    print("=" * 60)
    for cluster_id, rec in recs.items():
        print(f"\nCluster {cluster_id}: {rec['priority']}")
        print(f"Strategy: {rec['strategy']}")