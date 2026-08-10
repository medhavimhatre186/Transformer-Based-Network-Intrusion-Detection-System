import streamlit as st
import pandas as pd
import numpy as np
import torch
import plotly.express as px
import os
from utils import load_transformer_model, preprocess_input, predict_intrusion

# 1. Page Settings
st.set_page_config(page_title="Transformer NIDS Dashboard", layout="wide", page_icon="🛡️")

# Resolve absolute path boundaries based on app.py location
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "models", "transformer_nids.keras")
DEFAULT_DATA_PATH = os.path.join(BASE_DIR, "data", "sample_network_traffic.csv")

# 2. Cache Model Loading (Crucial for heavy Transformer layers)
@st.cache_resource
def init_model():
    model = load_transformer_model(MODEL_PATH)
    return model

model = init_model()

# 3. Main Data Core & Inference Loop (Handled early to populate indicators)
# Setup sidebar file uploader field placeholder
uploaded_file = st.sidebar.file_uploader("Upload PCAP/Network Log CSV", type=["csv"])

if uploaded_file is not None:
    df = pd.read_csv(uploaded_file)
else:
    df = pd.read_csv(DEFAULT_DATA_PATH)

# Run Inference Engine early to feed the metrics and sidebar statuses
processed_features = preprocess_input(df)
predictions, confidence = predict_intrusion(model, processed_features)
df['Status'] = predictions
df['Confidence'] = confidence

# Calculate core metrics
total_packets = len(df)
malicious_count = len(df[df['Status'] != 'Normal'])
attack_ratio = (malicious_count / total_packets) * 100 if total_packets > 0 else 0

# 4. Enhanced Sidebar Panel
st.sidebar.title("🛡️ NIDS Control Center")
st.sidebar.markdown("---")

# Visual Status Indicator Widget in Sidebar
st.sidebar.markdown("### 🟢 Engine Status")
if attack_ratio > 5.0:
    st.sidebar.error(f"⚠️ HIGH RISK SYSTEM STATE\n\nThreat Level: {attack_ratio:.2f}%")
else:
    st.sidebar.success("🛡️ SECURE STATE\n\nTelemetry nominal.")

st.sidebar.markdown("---")
st.sidebar.markdown("### 📂 Data Source")
if uploaded_file is not None:
    st.sidebar.caption("📁 Currently analyzing uploaded network log file.")
else:
    st.sidebar.caption("💡 Using integrated default telemetry stream.")

# 5. Main Dashboard Header & Visual Branding Accent Banner
st.title("Network Intrusion Detection System")
st.subheader("Real-time Transformer-based Traffic Analysis")

# Modern styling UI badge
st.markdown(
    """
    <div style="background-color:#1E293B; padding:12px; border-radius:8px; border-left: 5px solid #3B82F6; margin-top: 15px; margin-bottom: 25px;">
        <span style="color:#F8FAFC; font-weight:bold; font-size:15px;">🛡️ Enterprise Security Operations Console</span> 
        <span style="color:#94A3B8; font-size:13px;">| Powered by Keras Self-Attention Network Engines</span>
    </div>
    """, 
    unsafe_allow_html=True
)

if uploaded_file is None:
    st.info("💡 Showing pre-loaded test network logs. Upload your own network logs in the sidebar.")

# 6. Top KPI Metric Cards
col1, col2, col3 = st.columns(3)
col1.metric("Total Inspected Packets", f"{total_packets:,}")
col2.metric("Intrusions Detected", f"{malicious_count:,}", delta=f"{malicious_count} Threats", delta_color="inverse")
col3.metric("Network Threat Level", f"{attack_ratio:.2f}%", delta="Transformer Engine Active")

# Real-time System Alert Banner System
if attack_ratio > 5.0:
    st.error(f"🚨 CRITICAL ALERTS: Transformer Network Constraints flagged {malicious_count} active anomalies. Investigate flagged endpoints immediately.")
else:
    st.success("🟢 System Secure: Network telemetry matches baseline normal operations.")

st.markdown("---")

# 7. Tabbed Interactive Display Layout Layout
tab1, tab2 = st.tabs(["📊 Threat Analytics Dashboard", "🔍 Complete Log Inspector"])

with tab1:
    # Asymmetric Split Screen for analytics
    chart_col, table_col = st.columns([2, 3])

    with chart_col:
        st.markdown("### 📊 Threat Category Distribution")
        fig = px.pie(df, names='Status', color_discrete_sequence=px.colors.qualitative.Set2, hole=0.4)
        fig.update_layout(margin=dict(t=20, b=20, l=20, r=20)) # Tighten margins for clean fit
        st.plotly_chart(fig, use_container_width=True)

    with table_col:
        st.markdown("### 🔍 Highlighted Anomaly Logs")
        threat_df = df[df['Status'] != 'Normal'].sort_values(by='Confidence', ascending=False)
        
        if not threat_df.empty:
            ideal_cols = ['Source', 'Destination', 'Protocol', 'Status', 'Confidence']
            available_cols = [col for col in ideal_cols if col in threat_df.columns]
            
            if len(available_cols) <= 2:
                fallback_cols = list(df.columns[:3]) + ['Status', 'Confidence']
                available_cols = [col for col in fallback_cols if col in threat_df.columns]
                
            st.dataframe(threat_df[available_cols], use_container_width=True, height=280)
            
            # Enterprise Feature: Export detected threats to CSV
            csv_buffer = threat_df[available_cols].to_csv(index=False).encode('utf-8')
            st.markdown("<div style='margin-top: 10px;'></div>", unsafe_allow_html=True)
            st.download_button(
                label="📥 Export Threat Log to CSV",
                data=csv_buffer,
                file_name="detected_network_threats.csv",
                mime="text/csv",
                use_container_width=True
            )
        else:
            st.success("✅ Clean Sweep! No current anomalies flag your Transformer constraints.")

with tab2:
    st.markdown("### 🔎 Full System Transmission Telemetry")
    st.caption("Complete database log of parsed frame metadata fields flowing through the validation layers.")
    st.dataframe(df, use_container_width=True)

# 8. Deep Learning Engine Technical Specifications
st.markdown("---")
st.markdown("### 🛠️ Engine Performance & Core Specifications")

spec_col1, spec_col2, spec_col3 = st.columns(3)
with spec_col1:
    st.info("**Model Architecture:**\n\nMulti-Head Self-Attention Transformer Layers")
with spec_col2:
    st.info("**Feature Pipeline:**\n\nRobust Normalization Scaling Array Alignment (`scaler.pkl`)")
with spec_col3:
    st.info("**Target Framework:**\n\nTensorFlow / Keras HDF5 Serialization Engine")
    
