"""
Streamlit dashboard for fraud detection system visualization.
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import requests
import time

# Page config
st.set_page_config(
    page_title="Fraud Detection Dashboard",
    page_icon="🚨",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API base URL
API_BASE_URL = "http://localhost:8000"

# Custom CSS with animations and styling
st.markdown("""
<style>
    /* Main styling */
    .main-header {
        background: linear-gradient(90deg, #1e3c72 0%, #2a5298 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    /* Pulse animation for alerts */
    @keyframes pulse {
        0%, 100% { transform: scale(1); opacity: 1; }
        50% { transform: scale(1.05); opacity: 0.9; }
    }
    
    .pulse-alert {
        animation: pulse 2s ease-in-out infinite;
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a6f 100%);
        padding: 15px;
        border-radius: 8px;
        color: white;
        font-weight: bold;
        box-shadow: 0 4px 15px rgba(255, 107, 107, 0.4);
    }
    
    /* Fade in animation */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .fade-in {
        animation: fadeIn 0.6s ease-out;
    }
    
    /* Slide in animation */
    @keyframes slideIn {
        from { transform: translateX(-100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    
    .slide-in {
        animation: slideIn 0.5s ease-out;
    }
    
    /* Glow effect for metrics */
    .metric-glow {
        padding: 15px;
        border-radius: 8px;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
        transition: transform 0.3s ease;
    }
    
    .metric-glow:hover {
        transform: translateY(-5px);
        box-shadow: 0 6px 20px rgba(102, 126, 234, 0.6);
    }
    
    /* Banking theme colors */
    .banking-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 12px;
        color: white;
        box-shadow: 0 8px 16px rgba(0, 0, 0, 0.1);
    }
    
    /* Security shield animation */
    @keyframes shieldPulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.1); }
    }
    
    .security-shield {
        animation: shieldPulse 3s ease-in-out infinite;
        font-size: 3em;
        text-align: center;
    }
    
    /* Transaction card styling */
    .transaction-card {
        background: white;
        padding: 15px;
        border-radius: 8px;
        border-left: 4px solid #667eea;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        margin: 10px 0;
        transition: all 0.3s ease;
    }
    
    .transaction-card:hover {
        transform: translateX(5px);
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
    }
    
    /* Risk level badges */
    .risk-high {
        background: linear-gradient(135deg, #ff6b6b 0%, #ee5a6f 100%);
        color: white;
        padding: 8px 16px;
        border-radius: 20px;
        font-weight: bold;
        display: inline-block;
        box-shadow: 0 2px 8px rgba(255, 107, 107, 0.3);
    }
    
    .risk-medium {
        background: linear-gradient(135deg, #feca57 0%, #ff9ff3 100%);
        color: white;
        padding: 8px 16px;
        border-radius: 20px;
        font-weight: bold;
        display: inline-block;
        box-shadow: 0 2px 8px rgba(254, 202, 87, 0.3);
    }
    
    .risk-low {
        background: linear-gradient(135deg, #48dbfb 0%, #0abde3 100%);
        color: white;
        padding: 8px 16px;
        border-radius: 20px;
        font-weight: bold;
        display: inline-block;
        box-shadow: 0 2px 8px rgba(72, 219, 251, 0.3);
    }
    
    /* Loading spinner */
    @keyframes spin {
        0% { transform: rotate(0deg); }
        100% { transform: rotate(360deg); }
    }
    
    .spinner {
        border: 4px solid #f3f3f3;
        border-top: 4px solid #667eea;
        border-radius: 50%;
        width: 40px;
        height: 40px;
        animation: spin 1s linear infinite;
        margin: 20px auto;
    }
    
    /* Icon animations */
    .icon-bounce {
        animation: bounce 2s infinite;
    }
    
    @keyframes bounce {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-10px); }
    }
    
    /* Chart container */
    .chart-container {
        background: white;
        padding: 20px;
        border-radius: 10px;
        box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
        margin: 10px 0;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_data(ttl=5)
def fetch_data(endpoint):
    """Fetch data from API with caching"""
    try:
        response = requests.get(f"{API_BASE_URL}{endpoint}", timeout=5)
        if response.status_code == 200:
            return response.json()
        return None
    except:
        return None

def main():
    # Enhanced header with animations
    st.markdown("""
    <div class="main-header fade-in">
        <h1>🛡️ Real-Time Fraud Detection System</h1>
        <p style="margin: 0; font-size: 1.2em;">Advanced AI-Powered Banking Security Dashboard</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar with icons
    st.sidebar.markdown("### 🧭 Navigation")
    st.sidebar.markdown("---")
    page = st.sidebar.radio(
        "Select Page",
        ["📊 Overview", "💳 Live Transactions", "🚨 Fraud Alerts", "📈 Analytics", "🤖 Model Performance"],
        label_visibility="collapsed"
    )
    
    # Map radio selection to page names
    page_map = {
        "📊 Overview": "Overview",
        "💳 Live Transactions": "Live Transactions",
        "🚨 Fraud Alerts": "Fraud Alerts",
        "📈 Analytics": "Analytics",
        "🤖 Model Performance": "Model Performance"
    }
    page = page_map[page]
    
    # Check API connection with visual indicator
    health = fetch_data("/health")
    if not health:
        st.markdown("""
        <div class="pulse-alert fade-in">
            <h3 style="margin: 0; color: white;">⚠️ Connection Error</h3>
            <p style="margin: 5px 0; color: white;">Cannot connect to API server</p>
            <p style="margin: 0; font-size: 0.9em; color: rgba(255,255,255,0.9);">
                Please ensure the API server is running: <code>uvicorn api:app --reload</code>
            </p>
        </div>
        """, unsafe_allow_html=True)
        return
    else:
        # Status indicator
        st.markdown("""
        <div style="background: linear-gradient(135deg, #48dbfb 0%, #0abde3 100%); padding: 10px; border-radius: 8px; margin-bottom: 20px; color: white; text-align: center;">
            <strong>🟢 System Online</strong> | API Connected | Model Loaded
        </div>
        """, unsafe_allow_html=True)
    
    if page == "Overview":
        show_overview()
    elif page == "Live Transactions":
        show_live_transactions()
    elif page == "Fraud Alerts":
        show_fraud_alerts()
    elif page == "Analytics":
        show_analytics()
    elif page == "Model Performance":
        show_model_performance()

def show_overview():
    """Overview dashboard"""
    st.markdown("""
    <div class="fade-in">
        <h2>📊 System Overview</h2>
        <div class="security-shield">🛡️</div>
    </div>
    """, unsafe_allow_html=True)
    
    # Fetch statistics
    stats = fetch_data("/stats")
    
    if stats:
        # Enhanced metrics with icons
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown("""
            <div class="metric-glow fade-in">
                <h3 style="margin: 0; color: white;">💸 Total Transactions</h3>
                <h2 style="margin: 5px 0; color: white;">{:,}</h2>
            </div>
            """.format(stats['total_transactions']), unsafe_allow_html=True)
        
        with col2:
            fraud_rate = stats['fraud_rate'] * 100
            alert_class = "pulse-alert" if fraud_rate > 5 else "metric-glow"
            st.markdown(f"""
            <div class="{alert_class} fade-in">
                <h3 style="margin: 0; color: white;">🚨 Fraud Rate</h3>
                <h2 style="margin: 5px 0; color: white;">{fraud_rate:.2f}%</h2>
                <p style="margin: 0; font-size: 0.9em;">{stats['fraudulent_transactions']} cases detected</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            st.markdown("""
            <div class="metric-glow fade-in">
                <h3 style="margin: 0; color: white;">👥 Total Customers</h3>
                <h2 style="margin: 5px 0; color: white;">{:,}</h2>
            </div>
            """.format(stats['total_customers']), unsafe_allow_html=True)
        
        with col4:
            alert_style = "pulse-alert" if stats['active_alerts'] > 0 else "metric-glow"
            st.markdown(f"""
            <div class="{alert_style} fade-in">
                <h3 style="margin: 0; color: white;">⚠️ Active Alerts</h3>
                <h2 style="margin: 5px 0; color: white;">{stats['active_alerts']}</h2>
                <p style="margin: 0; font-size: 0.9em;">Recent activity</p>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Transaction volume
        st.subheader("Transaction Volume")
        col1, col2 = st.columns(2)
        
        with col1:
            st.metric("Total Volume", f"${stats['total_volume']:,.2f}")
        
        with col2:
            avg_per_transaction = stats['total_volume'] / stats['total_transactions'] if stats['total_transactions'] > 0 else 0
            st.metric("Avg per Transaction", f"${avg_per_transaction:,.2f}")
        
        # Recent transactions chart
        st.subheader("Recent Activity")
        transactions = fetch_data("/transactions?limit=100")
        
        if transactions:
            df = pd.DataFrame(transactions)
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            df = df.sort_values('timestamp')
            
            # Time series of transactions
            fig = px.line(
                df, 
                x='timestamp', 
                y='amount',
                color='risk_level',
                title='Transaction Amount Over Time',
                labels={'amount': 'Amount ($)', 'timestamp': 'Time', 'risk_level': 'Risk Level'}
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Risk level distribution
            col1, col2 = st.columns(2)
            
            with col1:
                risk_counts = df['risk_level'].value_counts()
                fig_pie = px.pie(
                    values=risk_counts.values,
                    names=risk_counts.index,
                    title="Risk Level Distribution"
                )
                st.plotly_chart(fig_pie, use_container_width=True)
            
            with col2:
                fraud_counts = df['is_fraud'].value_counts()
                fig_bar = px.bar(
                    x=fraud_counts.index.astype(str),
                    y=fraud_counts.values,
                    title="Fraud Detection Results",
                    labels={'x': 'Is Fraud', 'y': 'Count'}
                )
                st.plotly_chart(fig_bar, use_container_width=True)

def show_live_transactions():
    """Live transactions monitoring"""
    st.markdown("""
    <div class="fade-in">
        <h2>💳 Live Transaction Monitoring</h2>
        <p style="color: #666;">Real-time transaction processing and fraud detection</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Auto-refresh with visual indicator
    col1, col2 = st.columns([1, 4])
    with col1:
        auto_refresh = st.checkbox("🔄 Auto-refresh", value=True)
    with col2:
        if auto_refresh:
            st.markdown("""
            <div style="display: flex; align-items: center; gap: 10px;">
                <div class="spinner" style="width: 20px; height: 20px; border-width: 2px;"></div>
                <span style="color: #667eea;">Live monitoring active</span>
            </div>
            """, unsafe_allow_html=True)
    
    if auto_refresh:
        time.sleep(0.1)  # Small delay for better UX
    
    # Fetch transactions
    transactions = fetch_data("/transactions?limit=50")
    
    if transactions:
        df = pd.DataFrame(transactions)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values('timestamp', ascending=False)
        
        # Filters
        col1, col2, col3 = st.columns(3)
        with col1:
            risk_filter = st.multiselect("Risk Level", df['risk_level'].unique(), default=df['risk_level'].unique())
        with col2:
            fraud_filter = st.selectbox("Fraud Status", ["All", "Fraudulent", "Normal"])
        with col3:
            min_amount = st.number_input("Min Amount", min_value=0.0, value=0.0)
        
        # Apply filters
        filtered_df = df[df['risk_level'].isin(risk_filter)]
        if fraud_filter == "Fraudulent":
            filtered_df = filtered_df[filtered_df['is_fraud'] == True]
        elif fraud_filter == "Normal":
            filtered_df = filtered_df[filtered_df['is_fraud'] == False]
        filtered_df = filtered_df[filtered_df['amount'] >= min_amount]
        
        # Display table
        st.subheader(f"Transactions ({len(filtered_df)} shown)")
        
        # Enhanced transaction display with risk badges
        st.markdown("### 📋 Transaction List")
        for idx, row in filtered_df.head(20).iterrows():
            risk_class = f"risk-{row['risk_level']}"
            fraud_indicator = "🚨 FRAUD" if row['is_fraud'] else "✅ SAFE"
            fraud_color = "#ff6b6b" if row['is_fraud'] else "#48dbfb"
            
            st.markdown(f"""
            <div class="transaction-card fade-in">
                <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;">
                    <div>
                        <strong>Transaction #{row['transaction_id']}</strong><br>
                        <small>Customer: {row['customer_id']} | {row['timestamp']}</small>
                    </div>
                    <div style="text-align: right;">
                        <h3 style="margin: 0; color: {fraud_color};">{row['amount']:,.2f} USD</h3>
                        <span class="{risk_class}">{row['risk_level'].upper()}</span>
                        <span style="background: {'#ff6b6b' if row['is_fraud'] else '#48dbfb'}; color: white; padding: 4px 12px; border-radius: 12px; font-size: 0.8em; margin-left: 5px;">
                            {fraud_indicator}
                        </span>
                    </div>
                </div>
                <div style="margin-top: 10px;">
                    <strong>Fraud Score:</strong> {row['fraud_score']:.2%}
                    <div style="background: #f0f0f0; height: 8px; border-radius: 4px; margin-top: 5px;">
                        <div style="background: linear-gradient(90deg, #48dbfb 0%, #ff6b6b 100%); height: 100%; width: {row['fraud_score']*100}%; border-radius: 4px;"></div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # Also show dataframe for detailed view
        display_df = filtered_df[['transaction_id', 'customer_id', 'amount', 'fraud_score', 'risk_level', 'is_fraud', 'timestamp']].copy()
        display_df['fraud_score'] = display_df['fraud_score'].apply(lambda x: f"{x:.2%}")
        display_df['amount'] = display_df['amount'].apply(lambda x: f"${x:,.2f}")
        display_df['is_fraud'] = display_df['is_fraud'].apply(lambda x: "🚨 Yes" if x else "✅ No")
        
        with st.expander("📊 Detailed Table View"):
            st.dataframe(display_df, use_container_width=True, height=400)
        
        # Fraud score distribution
        st.subheader("Fraud Score Distribution")
        fig = px.histogram(
            filtered_df,
            x='fraud_score',
            nbins=30,
            title="Distribution of Fraud Scores",
            labels={'fraud_score': 'Fraud Score', 'count': 'Frequency'}
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("No transactions found")

def show_fraud_alerts():
    """Fraud alerts page"""
    st.markdown("""
    <div class="fade-in">
        <h2>🚨 Fraud Alerts & Security Monitoring</h2>
        <p style="color: #666;">Real-time suspicious activity detection</p>
    </div>
    """, unsafe_allow_html=True)
    
    alerts = fetch_data("/alerts?limit=100")
    
    if alerts:
        df = pd.DataFrame(alerts)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values('timestamp', ascending=False)
        
        # Enhanced alert summary with animations
        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(f"""
            <div class="metric-glow fade-in">
                <h3 style="margin: 0; color: white;">📊 Total Alerts</h3>
                <h2 style="margin: 5px 0; color: white;">{len(df)}</h2>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            high_risk = len(df[df['risk_level'] == 'high'])
            st.markdown(f"""
            <div class="pulse-alert fade-in">
                <h3 style="margin: 0; color: white;">🔴 High Risk</h3>
                <h2 style="margin: 5px 0; color: white;">{high_risk}</h2>
            </div>
            """, unsafe_allow_html=True)
        with col3:
            medium_risk = len(df[df['risk_level'] == 'medium'])
            st.markdown(f"""
            <div class="metric-glow fade-in" style="background: linear-gradient(135deg, #feca57 0%, #ff9ff3 100%);">
                <h3 style="margin: 0; color: white;">🟡 Medium Risk</h3>
                <h2 style="margin: 5px 0; color: white;">{medium_risk}</h2>
            </div>
            """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Enhanced alerts display
        st.markdown("### 🔔 Recent Security Alerts")
        
        for idx, alert in df.head(20).iterrows():
            risk_class = "risk-high" if alert['risk_level'] == 'high' else "risk-medium"
            st.markdown(f"""
            <div class="transaction-card slide-in">
                <div style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <h4 style="margin: 0;">🚨 Alert #{alert['transaction_id']}</h4>
                        <span class="{risk_class}">{alert['risk_level'].upper()} RISK</span>
                    </div>
                    <div style="text-align: right;">
                        <strong>${alert['amount']:,.2f}</strong><br>
                        <small>{alert['timestamp']}</small>
                    </div>
                </div>
                <hr style="margin: 10px 0;">
                <p><strong>Customer ID:</strong> {alert['customer_id']} | 
                   <strong>Fraud Score:</strong> {alert['fraud_score']:.2%}</p>
                <p style="color: #666; font-style: italic;">{alert['message']}</p>
            </div>
            """, unsafe_allow_html=True)
        
        # Alert timeline
        st.subheader("Alert Timeline")
        df['date'] = df['timestamp'].dt.date
        daily_alerts = df.groupby('date').size().reset_index(name='count')
        
        fig = px.line(
            daily_alerts,
            x='date',
            y='count',
            title="Daily Alert Count",
            labels={'date': 'Date', 'count': 'Number of Alerts'}
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No alerts at this time")

def show_analytics():
    """Analytics page"""
    st.markdown("""
    <div class="fade-in">
        <h2>📈 Transaction Analytics & Insights</h2>
        <p style="color: #666;">Deep dive into transaction patterns and fraud trends</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Banking theme header
    st.markdown("""
    <div class="banking-card fade-in">
        <div style="display: flex; align-items: center; gap: 20px;">
            <div style="font-size: 4em;">🏦</div>
            <div>
                <h3 style="margin: 0; color: white;">Financial Intelligence Dashboard</h3>
                <p style="margin: 5px 0; color: rgba(255,255,255,0.9);">Advanced analytics powered by machine learning</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    transactions = fetch_data("/transactions?limit=1000")
    
    if transactions:
        df = pd.DataFrame(transactions)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        
        # Amount analysis
        st.subheader("Amount Analysis")
        col1, col2 = st.columns(2)
        
        with col1:
            fig = px.box(
                df,
                x='risk_level',
                y='amount',
                title="Amount Distribution by Risk Level"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            fraud_df = df[df['is_fraud'] == True]
            normal_df = df[df['is_fraud'] == False]
            
            fig = go.Figure()
            fig.add_trace(go.Histogram(x=normal_df['amount'], name='Normal', opacity=0.7))
            fig.add_trace(go.Histogram(x=fraud_df['amount'], name='Fraud', opacity=0.7))
            fig.update_layout(title="Amount Distribution: Normal vs Fraud", barmode='overlay')
            st.plotly_chart(fig, use_container_width=True)
        
        # Fraud score vs amount
        st.subheader("Fraud Score vs Amount")
        fig = px.scatter(
            df,
            x='amount',
            y='fraud_score',
            color='risk_level',
            size='amount',
            hover_data=['transaction_id', 'customer_id'],
            title="Fraud Score vs Transaction Amount"
        )
        st.plotly_chart(fig, use_container_width=True)
        
        # Time-based analysis
        st.subheader("Time-Based Patterns")
        df['hour'] = df['timestamp'].dt.hour
        df['day_of_week'] = df['timestamp'].dt.day_name()
        
        col1, col2 = st.columns(2)
        
        with col1:
            hourly_fraud = df.groupby('hour')['is_fraud'].sum().reset_index()
            fig = px.bar(
                hourly_fraud,
                x='hour',
                y='is_fraud',
                title="Fraud Cases by Hour of Day"
            )
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            daily_fraud = df.groupby('day_of_week')['is_fraud'].sum().reset_index()
            fig = px.bar(
                daily_fraud,
                x='day_of_week',
                y='is_fraud',
                title="Fraud Cases by Day of Week"
            )
            st.plotly_chart(fig, use_container_width=True)

def show_model_performance():
    """Model performance page"""
    st.markdown("""
    <div class="fade-in">
        <h2>🤖 AI Model Performance</h2>
        <p style="color: #666;">Machine learning model metrics and evaluation</p>
    </div>
    """, unsafe_allow_html=True)
    
    # AI/ML theme header
    st.markdown("""
    <div class="banking-card fade-in" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
        <div style="display: flex; align-items: center; gap: 20px;">
            <div style="font-size: 4em;" class="icon-bounce">🤖</div>
            <div>
                <h3 style="margin: 0; color: white;">Random Forest Classifier</h3>
                <p style="margin: 5px 0; color: rgba(255,255,255,0.9);">Advanced fraud detection with 15 engineered features</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.info("💡 Model performance metrics are displayed after training. Use the API endpoint `/model/retrain` to retrain the model.")
    
    # Enhanced model metrics display
    st.markdown("### 📊 Performance Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown("""
        <div class="metric-glow fade-in">
            <h3 style="margin: 0; color: white;">🎯 Accuracy</h3>
            <h2 style="margin: 5px 0; color: white;">98.08%</h2>
            <p style="margin: 0; font-size: 0.8em; color: rgba(255,255,255,0.8);">Overall correctness</p>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class="metric-glow fade-in" style="background: linear-gradient(135deg, #48dbfb 0%, #0abde3 100%);">
            <h3 style="margin: 0; color: white;">🎪 Precision</h3>
            <h2 style="margin: 5px 0; color: white;">100%</h2>
            <p style="margin: 0; font-size: 0.8em; color: rgba(255,255,255,0.8);">No false positives</p>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div class="metric-glow fade-in" style="background: linear-gradient(135deg, #feca57 0%, #ff9ff3 100%);">
            <h3 style="margin: 0; color: white;">📈 Recall</h3>
            <h2 style="margin: 5px 0; color: white;">62.07%</h2>
            <p style="margin: 0; font-size: 0.8em; color: rgba(255,255,255,0.8);">Fraud detection rate</p>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown("""
        <div class="metric-glow fade-in" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
            <h3 style="margin: 0; color: white;">⚖️ F1-Score</h3>
            <h2 style="margin: 5px 0; color: white;">76.60%</h2>
            <p style="margin: 0; font-size: 0.8em; color: rgba(255,255,255,0.8);">Balanced metric</p>
        </div>
        """, unsafe_allow_html=True)
    
    # Feature importance visualization
    st.markdown("### 🔑 Top Features")
    st.markdown("""
    <div class="chart-container fade-in">
        <p><strong>Most Important Features for Fraud Detection:</strong></p>
        <ul style="line-height: 2;">
            <li>💰 <strong>Amount Log</strong> - Transaction amount (log scale)</li>
            <li>📊 <strong>Amount Z-Score</strong> - Statistical deviation</li>
            <li>🔄 <strong>Transaction Type</strong> - Type of transaction</li>
            <li>🌍 <strong>International Flag</strong> - Foreign location indicator</li>
            <li>📈 <strong>Amount vs Average</strong> - Deviation from customer average</li>
        </ul>
    </div>
    """, unsafe_allow_html=True)
    
    # Retrain button
    if st.button("🔄 Retrain Model"):
        with st.spinner("Retraining model..."):
            try:
                response = requests.post(f"{API_BASE_URL}/model/retrain")
                if response.status_code == 200:
                    st.success("Model retrained successfully!")
                else:
                    st.error("Error retraining model")
            except:
                st.error("Cannot connect to API")

if __name__ == "__main__":
    main()
