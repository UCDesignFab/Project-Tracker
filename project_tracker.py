import streamlit as st
import pandas as pd
from datetime import date
import plotly.express as px

st.set_page_config(page_title="Project Schedule Tracker", layout="wide")
st.title("📅 Ongoing Projects Schedule Tracker")

# Initialize or load data
if "projects" not in st.session_state:
    st.session_state.projects = pd.DataFrame(columns=["Project Name", "Start Date", "End Date", "Status", "Progress %", "Owner"])
if "tasks" not in st.session_state:
    st.session_state.tasks = pd.DataFrame(columns=["Project Name", "Task Name", "Due Date", "Assignee", "Status", "Priority"])

tab1, tab2, tab3 = st.tabs(["Projects", "Tasks", "Dashboard & Gantt"])

with tab1:
    st.subheader("All Projects")
    edited_projects = st.data_editor(
        st.session_state.projects, 
        num_rows="dynamic", 
        use_container_width=True
    )
    st.session_state.projects = edited_projects
    
    if st.button("Add Sample Projects"):
        sample = pd.DataFrame({
            "Project Name": ["Website Redesign", "Mobile App Launch", "Q2 Marketing Campaign"],
            "Start Date": [date(2026, 2, 1), date(2026, 3, 1), date(2026, 1, 15)],
            "End Date": [date(2026, 4, 30), date(2026, 6, 30), date(2026, 3, 31)],
            "Status": ["On Track", "At Risk", "On Track"],
            "Progress %": [65, 30, 90],
            "Owner": ["Jordan", "Sarah", "Mike"]
        })
        st.session_state.projects = pd.concat([st.session_state.projects, sample], ignore_index=True)

with tab2:
    st.subheader("All Tasks")
    project_list = st.session_state.projects["Project Name"].tolist() if not st.session_state.projects.empty else ["New Project"]
    edited_tasks = st.data_editor(
        st.session_state.tasks, 
        num_rows="dynamic", 
        use_container_width=True,
        column_config={"Project Name": st.column_config.SelectboxColumn(options=project_list)}
    )
    st.session_state.tasks = edited_tasks

with tab3:
    st.subheader("Dashboard")
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Projects", len(st.session_state.projects))
    col2.metric("Overdue Tasks", len(st.session_state.tasks[st.session_state.tasks["Due Date"] < date.today()]) if not st.session_state.tasks.empty else 0)
    col3.metric("Avg Progress", f"{st.session_state.projects['Progress %'].mean():.0f}%" if not st.session_state.projects.empty else "0%")
    
    if not st.session_state.projects.empty:
        st.subheader("Gantt Chart – All Ongoing Projects")
        gantt_df = st.session_state.projects.copy()
        gantt_df = gantt_df[gantt_df["Status"] != "Done"]
        fig = px.timeline(
            gantt_df, 
            x_start="Start Date", 
            x_end="End Date", 
            y="Project Name", 
            color="Status",
            hover_data=["Progress %", "Owner"]
        )
        fig.update_layout(height=500)
        st.plotly_chart(fig, use_container_width=True)
    
    st.subheader("Filter Ongoing Projects")
    status_filter = st.multiselect("Status", options=["On Track", "At Risk", "Not Started", "Done"], default=["On Track", "At Risk"])
    filtered = st.session_state.projects[st.session_state.projects["Status"].isin(status_filter)] if not st.session_state.projects.empty else pd.DataFrame()
    st.dataframe(filtered, use_container_width=True)

# Download button
colA, colB = st.columns(2)
with colA:
    if st.button("📥 Download All Data"):
        combined = pd.concat([st.session_state.projects.add_prefix("Project_"), st.session_state.tasks.add_prefix("Task_")], axis=1)
        st.download_button("Click here to download CSV", combined.to_csv(index=False), "project_tracker_data.csv", "text/csv")