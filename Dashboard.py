import streamlit as st
import pandas as pd
import plotly.express as px
from io import BytesIO
from openpyxl import load_workbook

st.set_page_config(page_title="Anglo Backend Progress Tracker", layout="wide")

DEFAULT_FILE_URL = r"C:\Users\ranno\OneDrive - International Hotel School\Documents\Work Projects\Copy of Copy of Skills Progragmme Template_Aug2025 B5 of 1  _11 September 2025.xlsx"

@st.cache_data
def load_data(file_url=DEFAULT_FILE_URL, uploaded_file=None):
    if uploaded_file is not None:
       file= uploaded_file
    else:
        file = file_url
        
    df = pd.read_excel(file)
    
    wb= load_workbook(file, data_only=True)
    ws= wb.active
    
    compliance_status = []
    for row_num in range(2, ws.max_row + 1):
        try:
            color= ws[f"A{row_num}"].fill.start_color.rgb
        except AttributeError:
            color= None
        except IndexError:
            color= None
            
        if color == "FF92D050":
            compliance = "Compliant and loaded"
        elif color == "FFFFFF00":
            compliance= "QA'ed and not submitted"
        elif color == "FF00B0F0":
            compliance = "Awaiting documents"
        elif color == "FFFF0000":
            compliance = "Not reachable"
        else:
            compliance= "Not QA'ed and not submitted"
            
        compliance_status.append(compliance)
        
    df["Compliance Status"]= compliance_status
    return df

def to_excel(df):
    output= BytesIO()
    with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
        df.to_excel(writer, index=False, sheet_name="Learners")
    return output.getvalue()

st.sidebar.header("📂 Data Source")
uploaded_file= st.sidebar.file_uploader("Upload an Excel File", type=["xlsx"])

if uploaded_file:
    st.sidebar.success("✅ Using uploaded file")
else:
    st.sidebar.info("📡 Using Sharepoint file")
    
if st.sidebar.button("🔄 Refresh data"):
    st.cache_data.clear()
         
page = st.sidebar.radio("Navigation", ["Overview", "Learner Table", "Follow-ups"])

try:
    df = load_data(uploaded_file=uploaded_file)
except FileNotFoundError:
    st.error("File not found! Please check the file path or upload a new file.")
    st.stop()
except Exception as e:
    st.error(f"An error occurred while loading the data: {e}")
    st.stop()

# Overview Page
if page == "Overview":
    st.title("📊 Learner Compliance Overview")

    total_learners = len(df)
    status_counts = df["Compliance Status"].value_counts()
        
        # Display key metrics in columns
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Learners", total_learners)
    col2.metric("QA'ed and not submitted", status_counts.get("QA'ed and not submitted", 0))
    col3.metric("Compliant and Loaded", status_counts.get("Compliant and loaded", 0))
        
    st.markdown("---")
    st.header("Compliance Status Breakdown")

        # Create columns dynamically for each status metric
    status_names = status_counts.index.tolist()
    cols = st.columns(len(status_names))
        
    for i, status in enumerate(status_names):
        with cols[i]:
                st.metric(status, status_counts.get(status, 0))
    
    if "Comments" in df.columns:
        status_counts= df["Comments"].fillna("No Comment").value_counts().reset_index()
        status_counts.columns = ["Status", "Count"]
        fig2= px.bar(status_counts, x="Status", y="Count", title="Follow-up Status")
        st.plotly_chart(fig2, use_container_width=True)
        
# Learner table page
elif page == "Learner Table":
    st.title("Learner Table")
    
    filter_status= st.selectbox("Filter by Compliance", ["All"] + df["Compliance Status"].unique().tolist())
    filtered_df = df.copy()
    if filter_status != "All":
        filtered_df = df[df["Compliance Status"]== filter_status]
        
    st.dataframe(filtered_df, use_container_width= True)
    
    st.download_button(label="⬇️ Download this table as Excel", data=to_excel(filtered_df), file_name="Learner_Table.xlsx", mime= "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" )
    
# Follow up page
else:
    st.title("📌 Follow-ups needed")
    
    pending= df[df["Compliance Status"].isin(["Awaiting documents", "Not QA'ed and not submitted"])]
    if pending.empty:
        st.success("All learners are compliant or resolved! 🎉")
    else:
        st.write("Learners still missing documents:")
        st.dataframe(pending, use_container_width=True)
        
        st.download_button(label="⬇️ Download follow-up list", data=to_excel(pending), file_name="Follow_ups.xlsx", mime= "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet" )
        