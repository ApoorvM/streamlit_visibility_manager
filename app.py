import streamlit as st
import pandas as pd
import numpy as np
from visibility_manager import VisibilityManager

# Initialize visibility manager
vm = VisibilityManager()

# Set page config
st.set_page_config(
    page_title="Sample Streamlit App",
    page_icon="📊",
    layout="wide"
)

# Initialize session state for page management
if 'show_manager' not in st.session_state:
    st.session_state.show_manager = False

# Check if we should show the visibility manager page
if st.session_state.show_manager:
    vm.show_visibility_manager_page()
    st.stop()

# Main Dashboard
st.title("Data Visualization Dashboard")

# Sidebar
with st.sidebar:
    st.title("Settings")
    
    # Visibility Manager Button
    if st.button("⚙️ Visibility Manager"):
        st.session_state.show_manager = True
        st.rerun()
    
    st.divider()
    
    # Sample dashboard controls
    dataset = st.selectbox("Select Dataset", ["Sales Data", "Customer Data", "Product Data"])
    chart_type = st.selectbox("Chart Type", ["Line", "Bar", "Scatter"])

# Main content
chart_data = pd.DataFrame(
    np.random.randn(20, 3),
    columns=['A', 'B', 'C']
)

st.subheader("Sample Visualization")
if chart_type == "Line":
    st.line_chart(chart_data)
elif chart_type == "Bar":
    st.bar_chart(chart_data)
else:
    st.scatter_chart(chart_data)

# Display some sample data
st.subheader("Sample Data")
st.dataframe(chart_data)