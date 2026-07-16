import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time
from train_model import (
    load_data, preprocess_data, calculate_wcss, 
    perform_kmeans, prepare_cluster_summary
)

# --- PAGE CONFIG ---
st.set_page_config(
    page_title="Customer Segmentation Dashboard",
    page_icon="🛍",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- CUSTOM CSS (Glassmorphism & Theme) ---
def add_custom_css():
    st.markdown("""
    <style>
    /* Main Background Gradient */
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 100%);
        color: #f8fafc;
    }
    
    /* Headers */
    h1, h2, h3 {
        color: #e2e8f0;
        font-family: 'Inter', sans-serif;
        font-weight: 700;
    }
    
    /* Sidebar */
    [data-testid="stSidebar"] {
        background: rgba(15, 23, 42, 0.6) !important;
        backdrop-filter: blur(12px) !important;
        -webkit-backdrop-filter: blur(12px) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    /* Cards / Glassmorphism */
    .glass-card {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(10px);
        -webkit-backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 15px;
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }
    .glass-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 15px rgba(0, 0, 0, 0.2);
    }
    
    /* Metric styling */
    div[data-testid="metric-container"] {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.1);
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }

    /* DataFrame styling */
    .stDataFrame {
        border-radius: 10px;
        overflow: hidden;
    }
    </style>
    """, unsafe_allow_html=True)

add_custom_css()

# --- TITLE & HEADER ---
st.markdown("<h1 style='text-align: center; color: #a78bfa;'>🛍 Customer Segmentation using K-Means Clustering</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #cbd5e1; font-size: 1.2rem; margin-bottom: 30px;'>Analyze customer behavior and identify customer groups using Machine Learning.</p>", unsafe_allow_html=True)

# --- SIDEBAR NAVIGATION ---
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/3135/3135715.png", width=100)
    st.markdown("### Navigation")
    menu = ["Home", "Dataset Overview", "Elbow Method", "Customer Clusters", "Business Insights"]
    choice = st.radio("Go to:", menu)
    
    st.markdown("---")
    st.markdown("### 🛠 Data Options")
    uploaded_file = st.file_uploader("Upload Custom Dataset (CSV)", type=["csv"])
    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
            st.success("Custom file uploaded successfully!")
        except Exception as e:
            st.error(f"Error reading custom file: {e}")
            df = None
    else:
        df = load_data("customer_segmentation.csv")

    st.markdown("---")
    st.markdown("<p style='font-size: 0.8rem; color: #94a3b8;'>B.Tech CS Project © 2026</p>", unsafe_allow_html=True)

# Process Data early
if df is not None:
    df_clean, X = preprocess_data(df)
else:
    df_clean, X = None, None

# --- HOME PAGE ---
if choice == "Home":
    st.markdown("""
    <div class="glass-card">
        <h3>Project Overview</h3>
        <p>This web application implements <strong>K-Means Clustering</strong>, an unsupervised machine learning algorithm, to group retail store customers based on their purchasing behavior.</p>
        <p>By analyzing customer features such as <strong>Annual Income</strong> and <strong>Spending Score</strong>, the business can tailor marketing strategies, optimize product placements, and enhance customer satisfaction.</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        <div class="glass-card">
            <h4>Algorithm Used: K-Means</h4>
            <ul>
                <li>Identifies <b>K</b> distinct centroids.</li>
                <li>Assigns every data point to the nearest cluster.</li>
                <li>Iteratively minimizes within-cluster variance.</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class="glass-card">
            <h4>Key Features</h4>
            <ul>
                <li>Interactive <b>Plotly</b> Dashboards</li>
                <li>Optimal K detection via <b>Elbow Method</b></li>
                <li>Actionable <b>Business Insights</b></li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

# --- DATASET SECTION ---
elif choice == "Dataset Overview":
    st.markdown("### 📊 Dataset Information")
    if df is not None:
        st.markdown('<div class="glass-card">', unsafe_allow_html=True)
        col1, col2, col3, col4 = st.columns(4)
        col1.metric("Total Rows", df.shape[0])
        col2.metric("Total Columns", df.shape[1])
        col3.metric("Missing Values", df.isnull().sum().sum())
        col4.metric("Duplicated Rows", df.duplicated().sum())
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown("#### Dataset Preview")
        st.dataframe(df.head(10), use_container_width=True)
        
        st.markdown("#### Feature Distributions")
        if 'Annual Income (k$)' in df.columns and 'Spending Score (1-100)' in df.columns and 'Age' in df.columns:
            fig1 = px.histogram(df, x="Annual Income (k$)", nbins=20, title="Annual Income Distribution", color_discrete_sequence=['#636efa'])
            fig2 = px.histogram(df, x="Spending Score (1-100)", nbins=20, title="Spending Score Distribution", color_discrete_sequence=['#ef553b'])
            fig3 = px.histogram(df, x="Age", nbins=20, title="Age Distribution", color_discrete_sequence=['#00cc96'])
            
            # Make plots transparent to fit the theme
            for fig in [fig1, fig2, fig3]:
                fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font=dict(color='white'))
                
            c1, c2, c3 = st.columns(3)
            with c1: st.plotly_chart(fig1, use_container_width=True)
            with c2: st.plotly_chart(fig2, use_container_width=True)
            with c3: st.plotly_chart(fig3, use_container_width=True)
    else:
        st.warning("Dataset not found. Please upload a valid CSV.")

# --- ELBOW METHOD SECTION ---
elif choice == "Elbow Method":
    st.markdown("### 📈 Determining Optimal Clusters")
    if X is not None:
        with st.spinner("Calculating WCSS for different values of K..."):
            wcss = calculate_wcss(X, max_k=10)
            
        fig = px.line(x=list(range(1, 11)), y=wcss, markers=True,
                      title="Elbow Method Graph",
                      labels={"x": "Number of Clusters (K)", "y": "WCSS (Within-Cluster Sum of Squares)"})
        
        fig.add_vline(x=5, line_dash="dash", line_color="yellow", annotation_text="Optimal K=5")
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font=dict(color='white'))
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("""
        <div class="glass-card">
            <h4>Why K=5?</h4>
            <p>The Elbow Method plots the WCSS against the number of clusters. The "elbow" point indicates where adding more clusters no longer yields a significant decrease in variance.</p>
            <p>In the graph above, the steepest drop ends around <b>K=5</b>. Beyond 5, the curve flattens out, meaning 5 is the optimal number of customer segments for this dataset.</p>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.error("Data preprocessing failed. Cannot calculate Elbow Method.")

# --- CUSTOMER CLUSTERS ---
elif choice == "Customer Clusters":
    st.markdown("### 🎯 K-Means Clustering Results")
    
    if X is not None:
        n_clusters = st.slider("Select Number of Clusters (K):", min_value=2, max_value=10, value=5, step=1)
        
        with st.spinner("Training Model..."):
            time.sleep(0.5) # Slight animation feel
            labels, centers = perform_kmeans(X, n_clusters)
            df_clean['Cluster'] = labels
            
        fig = px.scatter(df_clean, x='Annual Income (k$)', y='Spending Score (1-100)', 
                         color=df_clean['Cluster'].astype(str),
                         title=f"Customer Segments (K={n_clusters})",
                         color_discrete_sequence=px.colors.qualitative.Bold,
                         hover_data=['CustomerID'] if 'CustomerID' in df_clean.columns else None)
        
        # Add Centroids
        fig.add_trace(go.Scatter(x=centers[:, 0], y=centers[:, 1],
                                 mode='markers', marker=dict(size=15, color='yellow', symbol='star'),
                                 name='Centroids'))
        
        fig.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)', font=dict(color='white'),
                          legend_title_text='Cluster')
        st.plotly_chart(fig, use_container_width=True)
        
        # Download clustered dataset
        csv = df_clean.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="⬇️ Download Clustered Dataset",
            data=csv,
            file_name='clustered_customers.csv',
            mime='text/csv',
        )
    else:
        st.error("Data preprocessing failed. Cannot perform clustering.")

# --- BUSINESS INSIGHTS ---
elif choice == "Business Insights":
    st.markdown("### 💡 Business Insights & Recommendations")
    
    if X is not None:
        # For business insights, we typically stick to the optimal K=5
        labels, centers = perform_kmeans(X, 5)
        summary_df = prepare_cluster_summary(df_clean, labels)
        
        for index, row in summary_df.iterrows():
            st.markdown(f"""
            <div class="glass-card">
                <h4 style='color: #a78bfa;'>{row['Cluster Name']}</h4>
                <p><b>Number of Customers:</b> {row['Count']} | <b>Avg Income:</b> {row['Avg_Income']:.2f} k$ | <b>Avg Spending:</b> {row['Avg_Spending']:.2f}</p>
                <p><b>Recommended Strategy:</b> {row['Strategy / Insight']}</p>
            </div>
            """, unsafe_allow_html=True)
            
        st.markdown("#### Search Customer by ID")
        if 'CustomerID' in df_clean.columns:
            search_id = st.number_input("Enter Customer ID:", min_value=df_clean['CustomerID'].min(), max_value=df_clean['CustomerID'].max(), step=1)
            customer_data = df_clean[df_clean['CustomerID'] == search_id]
            if not customer_data.empty:
                st.dataframe(customer_data)
            else:
                st.warning("Customer ID not found.")
    else:
        st.error("Data preprocessing failed.")
