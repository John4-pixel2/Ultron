import asyncio
import os
from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.express as px
import psutil
import streamlit as st

st.set_page_config(layout="wide", page_title="AI Swarm Dashboard")
st.title("🤖 AI Swarm Management Dashboard")
st.sidebar.header("Navigation")
page = st.sidebar.radio(
    "Seite wählen:", ["Übersicht", "Ressourcen", "Agenten", "Logs", "Einstellungen"]
)


class ResourceMonitor:

    def __init__(self):
        self.history = {"time": [], "cpu": [], "memory": [], "disk": []}
        self.max_history = 100

    def update(self):
        """Aktualisiert die Ressourcennutzung"""
        self.history["time"].append(datetime.now())
        self.history["cpu"].append(psutil.cpu_percent())
        self.history["memory"].append(psutil.virtual_memory().percent)
        self.history["disk"].append(psutil.disk_usage("/").percent)
        for key in self.history:
            if len(self.history[key]) > self.max_history:
                self.history[key] = self.history[key][-self.max_history :]


@st.cache_resource
def get_resource_monitor():
    return ResourceMonitor()


def show_overview():
    st.header("Systemübersicht")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("CPU Auslastung", f"{psutil.cpu_percent()}%")
    with col2:
        st.metric("Arbeitsspeicher", f"{psutil.virtual_memory().percent}%")
    with col3:
        st.metric("Festplatte", f"{psutil.disk_usage(" / ").percent}%")
    with col4:
        st.metric("Laufende Prozesse", len(psutil.pids()))
    st.subheader("Ressourcennutzung")
    monitor = get_resource_monitor()
    monitor.update()
    df = pd.DataFrame(monitor.history)
    if not df.empty:
        fig = px.line(
            df,
            x="time",
            y=["cpu", "memory", "disk"],
            labels={"value": "Auslastung %", "variable": "Ressource"},
            title="Ressourcennutzung über die Zeit",
        )
        st.plotly_chart(fig, use_container_width=True)


def show_resources():
    st.header("Ressourcenüberwachung")
    st.subheader("CPU-Auslastung")
    cpu_col1, cpu_col2 = st.columns([3, 1])
    with cpu_col1:
        st.line_chart(
            pd.DataFrame({"CPU %": get_resource_monitor().history.get("cpu", [])})
        )
    with cpu_col2:
        st.metric("Aktuell", f"{psutil.cpu_percent()}%")
    st.subheader("Speichernutzung")
    mem = psutil.virtual_memory()
    mem_col1, mem_col2 = st.columns([3, 1])
    with mem_col1:
        st.progress(mem.percent / 100, text=f"Verwendet: {mem.percent}%")
    with mem_col2:
        st.metric("Verfügbar", f"{mem.available / 1024 ** 3:.1f} GB")


def show_agents():
    st.header("Agenten-Übersicht")
    agent_data = {
        "Agent": [f"Agent_{i}" for i in range(1, 6)],
        "Status": ["Aktiv", "Inaktiv", "Fehler", "Aktiv", "Wartung"],
        "Letzte Aktivität": [
            datetime.now().strftime("%Y-%m-%d %H:%M:%S") for _ in range(5)
        ],
        "CPU %": [f"{i * 10}%" for i in range(1, 6)],
        "Speicher (MB)": [f"{i * 100}" for i in range(1, 6)],
    }
    st.dataframe(pd.DataFrame(agent_data), use_container_width=True)


def show_logs():
    st.header("Systemprotokolle")
    log_file = "logs/supervisor.log"
    if os.path.exists(log_file):
        with open(log_file, "r") as f:
            logs = f.readlines()
        st.text_area("Letzte Log-Einträge", "\n".join(logs[-100:]), height=400)
    else:
        st.warning("Keine Logdatei gefunden")


def show_settings():
    st.header("Einstellungen")
    st.subheader("Allgemein")
    auto_refresh = st.checkbox("Automatische Aktualisierung", value=True)
    refresh_rate = st.slider("Aktualisierungsrate (Sekunden)", 1, 60, 5)
    st.subheader("Benachrichtigungen")
    email_notifications = st.checkbox("E-Mail-Benachrichtigungen", value=False)
    if email_notifications:
        email = st.text_input("E-Mail-Adresse", "beispiel@email.com")
    if st.button("Einstellungen speichern"):
        st.success("Einstellungen wurden gespeichert!")


if page == "Übersicht":
    show_overview()
elif page == "Ressourcen":
    show_resources()
elif page == "Agenten":
    show_agents()
elif page == "Logs":
    show_logs()
elif page == "Einstellungen":
    show_settings()
if st.button("Aktualisieren"):
    st.experimental_rerun()
