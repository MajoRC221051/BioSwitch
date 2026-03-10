import streamlit as st
import numpy as np
import plotly.graph_objects as go

st.set_page_config(page_title="BioSwitch-K2", layout="wide")

st.title("🧬 BioSwitch-K2: Hidden Habitability Digital Twin")

st.markdown("""
BioSwitch-K2 explores detectability bias in life detection.
Inspired by K2-18b, this model links biomass growth, biosignature gas production,
UV-driven atmospheric destruction, and instrumental detection thresholds.
""")

# Sidebar parameters
st.sidebar.header("⚙ Model Parameters")

UV = st.sidebar.slider("UV Radiation (Stellar Activity)", 0.0, 1.0, 0.5)
temperature = st.sidebar.slider("Environmental Temperature (K)", 250, 320, 284)
threshold = st.sidebar.slider("Detection Threshold", 0.0, 1.0, 0.3)

r = st.sidebar.slider("Biomass Growth Rate (r)", 0.05, 0.5, 0.2)
alpha = st.sidebar.slider("Gas Production Efficiency (α)", 0.01, 0.2, 0.05)

K = 1.0
T_opt = 285
B0 = 0.1
G0 = 0.0
steps = 200

def update_biomass(B, r, K, T, T_opt):
    stress = 0.001 * (T - T_opt) ** 2
    dB = r * B * (1 - B / K) - stress
    return max(B + dB, 0)

def update_gas(G, B, alpha, UV):
    lambda_eff = 0.05 + 0.3 * UV
    dG = alpha * B - lambda_eff * G
    return max(G + dG, 0)

def run_simulation():
    B = B0
    G = G0
    B_history = []
    G_history = []
    for _ in range(steps):
        B = update_biomass(B, r, K, temperature, T_opt)
        G = update_gas(G, B, alpha, UV)
        B_history.append(B)
        G_history.append(G)
    return B_history, G_history

B_hist, G_hist = run_simulation()

fig = go.Figure()
fig.add_trace(go.Scatter(y=B_hist, name="Biomass"))
fig.add_trace(go.Scatter(y=G_hist, name="Gas Concentration"))
fig.add_hline(y=threshold, line_dash="dash", line_color="red")

fig.update_layout(
    title="Biomass and Biosignature Gas Evolution",
    xaxis_title="Time Steps",
    yaxis_title="Normalized Abundance"
)

st.plotly_chart(fig, use_container_width=True)

final_B = B_hist[-1]
final_G = G_hist[-1]

st.subheader("Detectability Outcome")

if final_B <= 0.01:
    st.error("No Life Regime")
elif final_G > threshold:
    st.success("Detectable Life Regime")
else:
    st.warning("Hidden Life Regime")
