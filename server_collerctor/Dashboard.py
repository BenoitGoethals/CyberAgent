import streamlit as st
import plotly.graph_objects as go
from facade import Facade
import time
import sys

# Initialize the facade
@st.cache_resource
def get_facade():
    return Facade()

def format_bytes(bytes_value):
    """Convert bytes to human readable format"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_value < 1024:
            return f"{bytes_value:.1f} {unit}"
        bytes_value /= 1024

def create_system_info_card(system_info):
    try:
        col1, col2 = st.columns(2)

        with col1:
            st.subheader("System Info")
            st.write(f"Computer: {system_info.os_info.computer_name}")
            st.write(f"OS: {system_info.os_info.name} {system_info.os_info.version}")
            st.write(f"Architecture: {system_info.os_info.architecture}")

            st.subheader("CPU")
            st.write(f"Physical cores: {system_info.cpu_info.physical_cores}")
            st.write(f"Total cores: {system_info.cpu_info.total_cores}")

            if system_info.cpu_info.cpu_percent:
                cpu_usage = sum(system_info.cpu_info.cpu_percent) / len(system_info.cpu_info.cpu_percent)
                fig = go.Figure(go.Indicator(
                    mode="gauge+number",
                    value=cpu_usage,
                    title={'text': "CPU Usage %"},
                    gauge={'axis': {'range': [0, 100]},
                          'bar': {'color': "darkblue"},
                          'steps': [
                              {'range': [0, 50], 'color': "lightgray"},
                              {'range': [50, 80], 'color': "gray"},
                              {'range': [80, 100], 'color': "red"}]}))
                st.plotly_chart(fig, use_container_width=True, key=f"cpu_{system_info.os_info.computer_name}")

        with col2:
            st.subheader("Memory")
            memory_used_gb = system_info.memory_info.used / (1024**3)
            memory_total_gb = system_info.memory_info.total / (1024**3)

            fig = go.Figure(go.Indicator(
                mode="gauge+number",
                value=system_info.memory_info.percent,
                title={'text': f"Memory Usage ({memory_used_gb:.1f}GB / {memory_total_gb:.1f}GB)"},
                gauge={'axis': {'range': [0, 100]},
                      'bar': {'color': "darkblue"},
                      'steps': [
                          {'range': [0, 50], 'color': "lightgray"},
                          {'range': [50, 80], 'color': "gray"},
                          {'range': [80, 100], 'color': "red"}]}))
            st.plotly_chart(fig, use_container_width=True, key=f"mem_{system_info.os_info.computer_name}")

            st.subheader("Disk Usage")
            for idx, partition in enumerate(system_info.disk_partitions):
                if partition.total > 0:
                    st.write(f"Drive {partition.device} ({partition.filesystem})")

                    st.write(f"Used: {format_bytes(partition.used)} / Total: {format_bytes(partition.total)}")

    except Exception as e:
        st.error(f"Error displaying system info: {str(e)}")

def main():
    st.set_page_config(
        page_title="System Monitor",
        page_icon="🖥️",
        layout="wide"
    )

    st.title("System Monitor Dashboard")

    try:
        facade = get_facade()

        # Add a refresh button
        if st.button("Refresh Data"):
            st.experimental_rerun()

        # Get system information
        systems_info = facade.get_info_hardware()

        if not systems_info:
            st.warning("No system information available. Please check your connection.")
            return

        # Create tabs for each system
        tabs = st.tabs([f"System: {name}" for name in systems_info.keys()])

        for tab, (system_name, system_info) in zip(tabs, systems_info.items()):
            with tab:
                create_system_info_card(system_info)

    except KeyboardInterrupt:
        st.error("Application was interrupted. Please refresh the page.")
        sys.exit(0)
    except Exception as e:
        st.error(f"An error occurred: {str(e)}")

if __name__ == "__main__":
    main()