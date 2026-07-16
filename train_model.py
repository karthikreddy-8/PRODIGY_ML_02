import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

def load_data(filepath):
    """Loads the dataset from the given filepath."""
    try:
        df = pd.read_csv(filepath)
        return df
    except Exception as e:
        return None

def preprocess_data(df):
    """
    Cleans the data and selects features for clustering.
    We will use 'Annual Income (k$)' and 'Spending Score (1-100)' for 2D clustering.
    """
    # Drop rows with missing values in the critical columns if any
    features = ['Annual Income (k$)', 'Spending Score (1-100)']
    
    if not all(col in df.columns for col in features):
        return None, None
        
    df_clean = df.dropna(subset=features).copy()
    X = df_clean[features].values
    
    # Optional: Feature Scaling 
    # For this specific dataset, K-Means often works well without scaling because 
    # both income and spending score are in relatively similar ranges (1-137 and 1-100)
    # But for standard practice, we can scale or just return X directly.
    # We will use raw X here to keep cluster centers intuitively scaled for the plots.
    
    return df_clean, X

def calculate_wcss(X, max_k=10):
    """Calculates the Within-Cluster-Sum-of-Squares (WCSS) for different K values."""
    wcss = []
    for k in range(1, max_k + 1):
        kmeans = KMeans(n_clusters=k, init='k-means++', random_state=42, n_init=10)
        kmeans.fit(X)
        wcss.append(kmeans.inertia_)
    return wcss

def perform_kmeans(X, n_clusters=5):
    """Fits K-Means and returns cluster labels and centers."""
    kmeans = KMeans(n_clusters=n_clusters, init='k-means++', random_state=42, n_init=10)
    labels = kmeans.fit_predict(X)
    centers = kmeans.cluster_centers_
    return labels, centers

def assign_cluster_names(row):
    """Assigns business-friendly names to clusters based on income and spending."""
    income = row['Annual Income (k$)']
    spending = row['Spending Score (1-100)']
    
    # These thresholds are approximate based on the Mall Customer dataset structure
    if income >= 70 and spending >= 70:
        return 'VIP Customers'
    elif income >= 70 and spending < 40:
        return 'High Income - Low Spending'
    elif income < 40 and spending >= 70:
        return 'Low Income - High Spending'
    elif income < 40 and spending < 40:
        return 'Low Income - Low Spending'
    else:
        return 'Average Customers'

def get_cluster_insights(cluster_name):
    """Returns business insights and recommendations for a given cluster."""
    insights = {
        'VIP Customers': "Reward Programs, Premium Membership, Exclusive Pre-sale Access.",
        'High Income - Low Spending': "Targeted Marketing, Discount Coupons, Product Demos to build interest.",
        'Low Income - High Spending': "Value deals, Installment options, Loyalty points.",
        'Low Income - Low Spending': "Flash Sales, Clearance discounts, Budget-friendly bundles.",
        'Average Customers': "Standard promotional campaigns, Seasonal sales, Engagement emails."
    }
    return insights.get(cluster_name, "General Marketing Campaigns.")

def prepare_cluster_summary(df, labels):
    """Prepares an aggregated summary of the clusters."""
    df['Cluster'] = labels
    # We will map generic Cluster names first, then use the heuristic to assign categories
    df['Cluster Name'] = df.apply(assign_cluster_names, axis=1)
    
    summary = df.groupby('Cluster Name').agg(
        Count=('CustomerID', 'count'),
        Avg_Income=('Annual Income (k$)', 'mean'),
        Avg_Spending=('Spending Score (1-100)', 'mean')
    ).reset_index()
    
    summary['Strategy / Insight'] = summary['Cluster Name'].apply(get_cluster_insights)
    return summary
