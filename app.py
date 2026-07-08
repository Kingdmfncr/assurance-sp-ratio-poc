"""Pilotage du ratio Sinistres/Primes (S/P) et aide à la tarification — POC personnel."""
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from data.demo_data import generate_mensuel, simulate_tarification, BRANCHES

C_PRIMARY = "#0071E3"
C_GOOD    = "#34C759"
C_WARNING = "#FF9F0A"
C_DANGER  = "#FF3B30"
C_SURF    = "#F5F5F7"
C_TEXT    = "#1D1D1F"
C_MUTED   = "#6E6E73"
C_BORDER  = "#E8E8ED"

CHART_DEFAULTS = dict(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color=C_TEXT, family="Inter, -apple-system, sans-serif", size=13),
    margin=dict(l=20, r=20, t=40, b=20),
)

st.set_page_config(page_title="Pilotage S/P & Tarification", page_icon="🛡️",
                   layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
html, body, [class*="css"] { font-family:'Inter',-apple-system,sans-serif; }
div[data-testid="stMetricValue"] { font-size: 1.7rem; font-weight: 700; }
.stTabs [aria-selected="true"] { font-weight: 700; }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_all():
    return generate_mensuel()


df = load_all()

with st.sidebar:
    st.markdown(
        "<div style='text-align:center;padding:12px 0;'>"
        "<div style='font-size:1.8rem;'>🛡️</div>"
        f"<div style='color:{C_PRIMARY};font-size:1.05rem;font-weight:700;'>Pilotage S/P</div>"
        f"<div style='color:{C_MUTED};font-size:0.72rem;'>Sinistres / Primes & tarification</div>"
        "</div>", unsafe_allow_html=True)
    st.markdown(f"<hr style='border-color:{C_BORDER};'>", unsafe_allow_html=True)

    branches = st.multiselect("Branches", BRANCHES, default=BRANCHES)
    periode = st.slider("Nombre de mois affichés", 6, 24, 12)

    st.markdown(f"<hr style='border-color:{C_BORDER};'>", unsafe_allow_html=True)
    st.markdown(
        f"<div style='background:{C_SURF};border-radius:8px;padding:10px;font-size:0.75rem;color:{C_MUTED};'>"
        "⚠️ <strong>Projet personnel (POC)</strong><br>"
        "Démonstration de compétences — données simulées, aucune mission client réelle associée."
        "</div>", unsafe_allow_html=True)

mois_disponibles = sorted(df["mois"].unique())[-periode:]
dff = df[df["branche"].isin(branches) & df["mois"].isin(mois_disponibles)]

st.title("Pilotage du ratio Sinistres/Primes (S/P)")
st.caption("Suivi de la sinistralité par branche, comparaison à la cible technique, et simulation d'impact tarifaire.")

tabs = st.tabs(["Vue d'ensemble", "Par branche", "Évolution mensuelle", "Aide à la tarification"])

with tabs[0]:
    primes_tot = dff["primes_encaissees"].sum()
    sinistres_tot = dff["sinistres_payes"].sum()
    sp_global = sinistres_tot / primes_tot if primes_tot else 0

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Primes encaissées", f"{primes_tot:,.0f} €".replace(",", " "))
    c2.metric("Sinistres payés", f"{sinistres_tot:,.0f} €".replace(",", " "))
    c3.metric("Ratio S/P global", f"{sp_global*100:.1f}%")
    c4.metric("Nb sinistres", int(dff["nb_sinistres"].sum()))

    col1, col2 = st.columns(2)
    with col1:
        sp_branche = dff.groupby("branche").apply(
            lambda g: g["sinistres_payes"].sum() / g["primes_encaissees"].sum() * 100
        ).sort_values()
        colors = [C_DANGER if v > 90 else C_WARNING if v > 75 else C_GOOD for v in sp_branche.values]
        fig = go.Figure(go.Bar(x=sp_branche.values, y=sp_branche.index, orientation="h", marker_color=colors))
        fig.add_vline(x=75, line_dash="dash", line_color=C_MUTED)
        fig.update_layout(title="Ratio S/P par branche (%) — repère 75%", height=340, **CHART_DEFAULTS)
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        rep_primes = dff.groupby("branche")["primes_encaissees"].sum()
        fig = go.Figure(go.Pie(labels=rep_primes.index, values=rep_primes.values, hole=0.55))
        fig.update_layout(title="Répartition des primes par branche", height=340, **CHART_DEFAULTS)
        st.plotly_chart(fig, use_container_width=True)

with tabs[1]:
    for branche in branches:
        b = dff[dff["branche"] == branche]
        if b.empty:
            continue
        sp = b["sinistres_payes"].sum() / b["primes_encaissees"].sum() * 100
        cible = b["cible_sp"].iloc[0] * 100
        ecart = sp - cible
        color = C_DANGER if ecart > 10 else C_WARNING if ecart > 3 else C_GOOD
        st.markdown(
            f"<div style='background:#fff;border-left:4px solid {color};border-radius:0 8px 8px 0;"
            f"padding:14px 18px;margin:8px 0;box-shadow:0 1px 3px rgba(0,0,0,0.04);'>"
            f"<strong>{branche}</strong> — S/P réel <strong>{sp:.1f}%</strong> vs cible {cible:.0f}% "
            f"(écart {ecart:+.1f} pts)<br>"
            f"<span style='color:{C_MUTED};font-size:0.85rem;'>{b['nb_contrats'].sum():,} contrats-mois · "
            f"{int(b['nb_sinistres'].sum())} sinistres</span></div>".replace(",", " "),
            unsafe_allow_html=True)

with tabs[2]:
    fig = go.Figure()
    for branche in branches:
        b = dff[dff["branche"] == branche].sort_values("mois")
        fig.add_trace(go.Scatter(x=b["mois"], y=b["ratio_sp"] * 100, mode="lines+markers", name=branche))
    fig.update_layout(title="Évolution du ratio S/P par branche (%)", height=420, **CHART_DEFAULTS)
    st.plotly_chart(fig, use_container_width=True)

with tabs[3]:
    st.markdown("### Simulation d'impact d'une révision tarifaire")
    st.markdown(
        f"<p style='color:{C_MUTED};font-size:0.85rem;'>Hypothèse : sinistralité stable à court terme "
        f"(pas d'effet d'antisélection modélisé — simulation de première approche).</p>",
        unsafe_allow_html=True)

    branche_sim = st.selectbox("Branche à simuler", branches)
    hausse = st.slider("Variation de tarif (%)", -20, 30, 5)

    b_sim = dff[dff["branche"] == branche_sim]
    if not b_sim.empty:
        res = simulate_tarification(b_sim, hausse)
        c1, c2, c3 = st.columns(3)
        c1.metric("Primes actuelles", f"{res['primes_actuelles']:,.0f} €".replace(",", " "))
        c2.metric("Primes simulées", f"{res['primes_simulees']:,.0f} €".replace(",", " "),
                  delta=f"{hausse:+}%")
        c3.metric("Ratio S/P simulé", f"{res['sp_simule']*100:.1f}%",
                  delta=f"{res['delta_sp_points']:+.1f} pts", delta_color="inverse")
