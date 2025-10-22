
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.figure_factory as ff

# -----------------------------------------------
# Function to load CSV file
# -----------------------------------------------
def load_data(uploaded_file):
    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
            return df
        except Exception as e:
            st.error(f"Error reading file. Ensure it is a valid CSV. Details: {e}")
            return None
    return None

# -----------------------------------------------
# Function to display summary, charts, and tables
# -----------------------------------------------
def preprocess_and_analyze(df):
    st.subheader("📋 Data Preview")
    st.dataframe(df)

    # Basic statistics
    st.subheader("📊 Column Statistics")
    numeric_cols = df.select_dtypes(include=['number'])
    if not numeric_cols.empty:
        st.dataframe(numeric_cols.describe().T)
    else:
        st.info("No numeric columns found for summary statistics.")

    # Sidebar controls
    st.sidebar.header("🎨 Chart Controls")
    all_columns = df.columns.tolist()
    if len(all_columns) < 2:
        st.warning("Upload a dataset with at least two columns to generate charts.")
        return

    x_axis = st.sidebar.selectbox("Select X-axis:", options=all_columns)
    y_axis = st.sidebar.selectbox("Select Y-axis:", options=all_columns)
    chart_type = st.sidebar.selectbox(
        "Select Chart Type:",
        ["Bar Chart", "Line Chart", "Scatter Plot", "Pie Chart"]
    )

    # -----------------------------
    # Filters
    # -----------------------------
    st.sidebar.subheader("🔧 Filters")

    # Categorical filter
    cat_cols = df.select_dtypes(include=['object', 'category']).columns.tolist()
    if cat_cols:
        filter_col = st.sidebar.selectbox("Select Column to Filter:", ["None"] + cat_cols)
        if filter_col != "None":
            unique_vals = df[filter_col].dropna().unique().tolist()
            selected_val = st.sidebar.selectbox(f"Select value from '{filter_col}':", unique_vals)
            df = df[df[filter_col] == selected_val]

    # Numeric range filter
    if not numeric_cols.empty:
        slider_col = st.sidebar.selectbox("Select Numeric Column to Filter:", ["None"] + numeric_cols.columns.tolist())
        if slider_col != "None":
            min_val, max_val = df[slider_col].min(), df[slider_col].max()
            range_vals = st.sidebar.slider(
                f"Select Range for {slider_col}:",
                float(min_val),
                float(max_val),
                (float(min_val), float(max_val))
            )
            df = df[df[slider_col].between(range_vals[0], range_vals[1])]

    # Threshold filter for Y-axis
    threshold = st.sidebar.number_input("Set Minimum Y Value:", min_value=0.0, value=0.0, step=1.0)
    if y_axis in df.columns:
        df[y_axis] = pd.to_numeric(df[y_axis], errors='coerce')
        df = df.dropna(subset=[y_axis])
        df = df[df[y_axis] >= threshold]

    # -----------------------------
    # Download filtered dataset
    # -----------------------------
    csv = df.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Filtered Data",
        data=csv,
        file_name="filtered_data.csv",
        mime="text/csv"
    )

    # -----------------------------
    # Charts
    # -----------------------------
    st.subheader(f"📈 {chart_type}")
    try:
        if chart_type == "Bar Chart":
            fig = px.bar(df, x=x_axis, y=y_axis, color=x_axis, title=f"{y_axis} by {x_axis}")
        elif chart_type == "Line Chart":
            fig = px.line(df, x=x_axis, y=y_axis, title=f"{y_axis} over {x_axis}")
        elif chart_type == "Scatter Plot":
            fig = px.scatter(df, x=x_axis, y=y_axis, color=x_axis, title=f"{y_axis} vs {x_axis}")
        elif chart_type == "Pie Chart":
            fig = px.pie(df, names=x_axis, values=y_axis, title=f"{y_axis} Distribution by {x_axis}")
        st.plotly_chart(fig, use_container_width=True)
    except Exception as e:
        st.error(f"Could not create chart: {e}")

    # -----------------------------
    # Optional Extra Insights
    # -----------------------------
    st.subheader("📊 Additional Insights")

    if not numeric_cols.empty:
        st.markdown("**Histogram of Numeric Columns:**")
        for col in numeric_cols.columns:
            fig_hist = px.histogram(df, x=col, nbins=20, title=f"Histogram of {col}")
            st.plotly_chart(fig_hist, use_container_width=True)

        st.markdown("**Correlation Heatmap:**")
        corr = numeric_cols.corr()
        fig_corr = ff.create_annotated_heatmap(
            z=corr.values,
            x=list(corr.columns),
            y=list(corr.columns),
            colorscale='Viridis'
        )
        st.plotly_chart(fig_corr, use_container_width=True)

# -----------------------------------------------
# Main Streamlit App
# -----------------------------------------------
st.set_page_config(page_title="Interactive Data Dashboard", layout="wide")
st.title("📊 Interactive Data Dashboard")

st.sidebar.header("📁 Upload Your Dataset")
uploaded_file = st.sidebar.file_uploader("Upload your CSV file here", type=["csv"])

data_frame = load_data(uploaded_file)

if data_frame is not None:
    preprocess_and_analyze(data_frame)
else:
    st.info("👆 Please upload a CSV file to start exploring your data.")

