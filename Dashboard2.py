from io import BytesIO

import pandas as pd
import plotly.express as px
import streamlit as st
from openpyxl import load_workbook

st.set_page_config(page_title="Anglo Backend Progress Tracker", layout="wide")

DEFAULT_FILE_URL = r"C:\Users\ranno\OneDrive - International Hotel School\Documents\Work Projects\Copy of Copy of Skills Progragmme Template_Aug2025 B5 of 1  _11 September 2025.xlsx"


@st.cache_data(show_spinner=False)
def load_data(file_source, is_generic_mode, color_column=None, debug_colors=False):
    df = pd.read_excel(file_source)

    if is_generic_mode:
        return df

    try:
        wb = load_workbook(file_source)
        ws = wb.active
    except Exception as e:
        st.error(f"Error loading workbook: {e}")
        st.stop()

    headers = [cell.value for cell in next(ws.iter_rows(min_row=1, max_row=1))]
    try:
        color_col_idx = headers.index(color_column)
    except ValueError:
        st.error(
            f"Error: The selected compliance column '{color_column}' was not found in the Excel file."
        )
        st.stop()

    compliance_status = []
    raw_colors = []

    # Updated map with extra Excel color variations
    color_map = {
        "FF92D050": "Compliant and Loaded",  # green
        "FFFFFF00": "Compliant",  # bright yellow
        "FFFFC000": "Compliant",  # gold yellow
        "FF00B0F0": "Not Yet Compliant",  # blue
        "FFFF0000": "Cannot be resolved",  # red
    }

    for row_num in range(2, ws.max_row + 1):
        try:
            cell = ws.cell(row=row_num, column=color_col_idx + 1)
            fill_color = str(cell.fill.start_color.rgb).upper().strip()
        except (AttributeError, IndexError):
            fill_color = "No Color"

        raw_colors.append(fill_color)
        compliance = color_map.get(fill_color, "Still to be resolved")
        compliance_status.append(compliance)

    df["Compliance Status"] = compliance_status

    if debug_colors:
        df["Raw Color"] = raw_colors
        return df

    return df


def to_excel(df):
    output = BytesIO()
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        df.to_excel(writer, index=False, sheet_name="Learners")
    return output.getvalue()


st.sidebar.header("📂 Data Source")

uploaded_file = st.sidebar.file_uploader("Upload an Excel File", type=["xlsx"])
if uploaded_file:
    st.sidebar.success("✅ Using uploaded file")
    file_source = uploaded_file
else:
    st.sidebar.info("📡 Using default file")
    file_source = DEFAULT_FILE_URL

if st.sidebar.button("🔄 Refresh data"):
    st.cache_data.clear()

st.sidebar.markdown("---")

mode = st.sidebar.radio(
    "Select Application Mode:", ["Learner Dashboard", "Generic Excel Analyzer"]
)

headers = []
try:
    if uploaded_file:
        df_temp = pd.read_excel(uploaded_file, nrows=1)
    else:
        df_temp = pd.read_excel(DEFAULT_FILE_URL, nrows=1)
    headers = list(df_temp.columns)
except Exception as e:
    st.error(f"Error reading file headers: {e}")
    st.stop()

if mode == "Learner Dashboard":
    st.sidebar.header("⚙️ Column Selection")
    color_column = st.sidebar.selectbox(
        "Select Compliance Color Column:", headers, index=0
    )
    comments_column = st.sidebar.selectbox(
        "Select Comments Column:",
        headers,
        index=headers.index("Comments") if "Comments" in headers else 0,
    )
    page = st.sidebar.radio("Navigation", ["Overview", "Learner Table", "Follow-ups"])
    debug_colors = st.sidebar.checkbox("Show Raw Color Values for Debugging")
else:
    page = st.sidebar.radio("Navigation", ["Data Preview", "Charts"])
    color_column = None
    comments_column = None
    debug_colors = False

try:
    with st.spinner("Loading and processing data..."):
        df = load_data(
            file_source,
            is_generic_mode=(mode == "Generic Excel Analyzer"),
            color_column=color_column,
            debug_colors=debug_colors,
        )
except FileNotFoundError:
    st.error("File not found! Please check the file path or upload a new file.")
    st.stop()
except Exception as e:
    st.error(f"An error occurred while loading the data: {e}")
    st.stop()

if debug_colors and mode == "Learner Dashboard":
    st.title("Raw Color Debugging Table")
    st.dataframe(df[["Compliance Status", "Raw Color"]], use_container_width=True)
    st.stop()

if mode == "Learner Dashboard":
    if page == "Overview":
        st.title("📊 Learner Compliance Overview")
        df["Compliance Status"] = df["Compliance Status"].str.strip()
        total_learners = len(df)
        status_counts = df["Compliance Status"].value_counts().reset_index()
        status_counts.columns = ["Compliance Status", "Count"]

        col1, col2, col3 = st.columns(3)
        col1.metric("Total Learners", total_learners)
        col2.metric(
            "Compliant Learners",
            status_counts[status_counts["Compliance Status"] == "Compliant"][
                "Count"
            ].sum(),
        )
        col3.metric(
            "Compliant and Loaded",
            status_counts[status_counts["Compliance Status"] == "Compliant and Loaded"][
                "Count"
            ].sum(),
        )

        st.write("🔎 Debug: Status counts feeding the pie chart")
        st.dataframe(status_counts)  # 👈 This will confirm real counts before chart

        fig = px.pie(
            status_counts,
            values="Count",
            names="Compliance Status",
            hole=0.3,
            color="Compliance Status",
            color_discrete_map={
                "Compliant": "gold",
                "Compliant and Loaded": "green",
                "Not Yet Compliant": "blue",
                "Still to be resolved": "lightgrey",
                "Cannot be resolved": "red",
            },
        )
        st.plotly_chart(fig, use_container_width=True)

        if comments_column in df.columns:
            st.title("Follow-up Comments Overview")
            comment_counts = (
                df[comments_column].fillna("No Comment").value_counts().reset_index()
            )
            comment_counts.columns = ["Comment Status", "Count"]
            fig2 = px.bar(
                comment_counts, x="Comment Status", y="Count", title="Follow-up Status"
            )
            st.plotly_chart(fig2, use_container_width=True)

    elif page == "Learner Table":
        st.title("Learner Table")
        filter_status = st.selectbox(
            "Filter by Compliance", ["All"] + df["Compliance Status"].unique().tolist()
        )
        filtered_df = df.copy()
        if filter_status != "All":
            filtered_df = df[df["Compliance Status"] == filter_status]
        st.dataframe(filtered_df, use_container_width=True)
        st.download_button(
            "⬇️ Download this table as Excel",
            data=to_excel(filtered_df),
            file_name="Learner_Table.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

    else:
        st.title("📌 Follow-ups needed")
        pending = df[
            df["Compliance Status"].isin(["Not Yet Compliant", "Still to be resolved"])
        ]
        if pending.empty:
            st.success("All learners are compliant or resolved! 🎉")
        else:
            st.dataframe(pending, use_container_width=True)
            st.download_button(
                "⬇️ Download follow-up list",
                data=to_excel(pending),
                file_name="Follow_ups.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            )

else:
    if page == "Data Preview":
        st.title("Data Preview")
        st.dataframe(df, use_container_width=True)
        st.download_button(
            "⬇️ Download Full Table as Excel",
            data=to_excel(df),
            file_name="generic_data.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        )

    elif page == "Charts":
        st.title("Dynamic Charts")
        categorical_cols = df.select_dtypes(
            include=["object", "category"]
        ).columns.tolist()
        if not categorical_cols:
            st.warning(
                "No categorical columns found in the data to create a bar chart."
            )
        else:
            chart_column = st.selectbox(
                "Select a column to visualize:", categorical_cols
            )
            chart_data = df[chart_column].value_counts().reset_index()
            chart_data.columns = [chart_column, "Count"]
            fig = px.bar(chart_data, x=chart_column, y="Count")
            st.plotly_chart(fig, use_container_width=True)