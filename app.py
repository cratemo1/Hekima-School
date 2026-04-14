import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta

# ------------------------------
# Page config
st.set_page_config(page_title="Hekima School Dashboard", layout="wide")
st.title("📚 Hekima School - Integrated Dashboard")
st.markdown("Monitor academic performance, financial health, enrollment trends, and student demographics.")

# ------------------------------
# Generate synthetic data
@st.cache_data
def load_data():
    np.random.seed(42)
    years = list(range(2019, 2025))
    terms = ["Term 1", "Term 2", "Term 3"]
    grades = ["Grade 1", "Grade 2", "Grade 3", "Grade 4", "Grade 5", "Grade 6", "Grade 7", "Grade 8", "Grade 9", "Grade 10", "Grade 11", "Grade 12"]
    subjects = ["Math", "English", "Science", "Social Studies", "Kiswahili"]
    
    # --------------------------
    # Academic data: average scores per grade per term per subject
    academic_data = []
    for year in years:
        for term in terms:
            for grade in grades:
                for subject in subjects:
                    # Base score varies by grade and subject
                    if grade in ["Grade 10", "Grade 11", "Grade 12"]:
                        base = np.random.uniform(65, 85)
                    else:
                        base = np.random.uniform(70, 90)
                    if subject == "Math":
                        base -= np.random.uniform(0, 5)
                    elif subject == "English":
                        base += np.random.uniform(0, 3)
                    avg_score = np.clip(base + np.random.normal(0, 3), 50, 100)
                    academic_data.append({
                        "Academic_Year": year,
                        "Term": term,
                        "Grade": grade,
                        "Subject": subject,
                        "Average_Score": round(avg_score, 1),
                        "Pass_Rate": round(np.random.uniform(0.75, 0.98), 2)
                    })
    df_academic = pd.DataFrame(academic_data)
    
    # --------------------------
    # Financial data: fees collection, expenses, salary, utilities
    financial_data = []
    for year in years:
        for month in range(1, 13):
            month_date = datetime(year, month, 1)
            fees_collected = np.random.uniform(500000, 1500000)  # KES
            expenses = np.random.uniform(300000, 900000)
            salary_expense = np.random.uniform(200000, 600000)
            utilities = np.random.uniform(50000, 150000)
            miscellaneous = np.random.uniform(20000, 80000)
            profit = fees_collected - (expenses + salary_expense + utilities + miscellaneous)
            financial_data.append({
                "Date": month_date,
                "Academic_Year": year,
                "Month": month_date.strftime("%b"),
                "Fees_Collected": round(fees_collected, 2),
                "Total_Expenses": round(expenses + salary_expense + utilities + miscellaneous, 2),
                "Profit": round(profit, 2),
                "Salary_Expense": round(salary_expense, 2),
                "Utilities": round(utilities, 2)
            })
    df_finance = pd.DataFrame(financial_data)
    
    # --------------------------
    # Enrollment data per grade per year
    enrollment_data = []
    for year in years:
        for grade in grades:
            enrollment = np.random.randint(20, 80)
            if grade in ["Grade 1", "Grade 2", "Grade 3"]:
                enrollment = int(enrollment * 1.2)
            enrollment_data.append({
                "Academic_Year": year,
                "Grade": grade,
                "Enrollment": enrollment,
                "Boys": np.random.randint(10, enrollment),
                "Girls": enrollment - np.random.randint(10, enrollment)
            })
    df_enrollment = pd.DataFrame(enrollment_data)
    
    # --------------------------
    # Student demographics (for pie charts)
    demo_data = []
    for year in years:
        demo_data.append({
            "Academic_Year": year,
            "Day_Scholars": np.random.randint(300, 600),
            "Boarders": np.random.randint(100, 300),
            "Scholarship": np.random.randint(20, 80)
        })
    df_demo = pd.DataFrame(demo_data)
    
    return df_academic, df_finance, df_enrollment, df_demo

df_academic, df_finance, df_enrollment, df_demo = load_data()

# ------------------------------
# Sidebar filters
st.sidebar.header("🔍 Filters")

years = st.sidebar.multiselect(
    "Academic Year",
    options=sorted(df_academic["Academic_Year"].unique()),
    default=sorted(df_academic["Academic_Year"].unique())
)

grades = st.sidebar.multiselect(
    "Grade (for Academic & Enrollment)",
    options=df_academic["Grade"].unique(),
    default=["Grade 4", "Grade 8", "Grade 12"]
)

terms = st.sidebar.multiselect(
    "Term (Academic)",
    options=df_academic["Term"].unique(),
    default=df_academic["Term"].unique()
)

# Apply filters to academic and enrollment data
filtered_academic = df_academic[
    (df_academic["Academic_Year"].isin(years)) &
    (df_academic["Grade"].isin(grades)) &
    (df_academic["Term"].isin(terms))
]

filtered_enrollment = df_enrollment[
    (df_enrollment["Academic_Year"].isin(years)) &
    (df_enrollment["Grade"].isin(grades))
]

filtered_finance = df_finance[df_finance["Academic_Year"].isin(years)]
filtered_demo = df_demo[df_demo["Academic_Year"].isin(years)]

# ------------------------------
# Key Metrics Row
st.markdown("---")
col1, col2, col3, col4 = st.columns(4)
with col1:
    total_enrollment = filtered_enrollment["Enrollment"].sum()
    st.metric("📊 Total Enrollment", f"{total_enrollment:,}")
with col2:
    avg_score = filtered_academic["Average_Score"].mean()
    st.metric("📖 Avg Academic Score", f"{avg_score:.1f}%")
with col3:
    total_fees = filtered_finance["Fees_Collected"].sum()
    st.metric("💰 Total Fees Collected (KES)", f"KES {total_fees:,.0f}")
with col4:
    total_profit = filtered_finance["Profit"].sum()
    st.metric("📈 Net Profit (KES)", f"KES {total_profit:,.0f}")
st.markdown("---")

# ------------------------------
# Tabs for different sections
tab1, tab2, tab3, tab4 = st.tabs(["📚 Academics", "💰 Financial Performance", "👥 Enrollment & Demographics", "📋 Raw Data"])

# ==============================
# TAB 1: ACADEMICS
# ==============================
with tab1:
    st.subheader("Academic Performance Overview")
    
    # Average score trend over terms
    academic_trend = filtered_academic.groupby(["Academic_Year", "Term"])["Average_Score"].mean().reset_index()
    fig1 = px.line(academic_trend, x="Term", y="Average_Score", color="Academic_Year",
                   markers=True, title="Average Score by Term & Year")
    st.plotly_chart(fig1, use_container_width=True)
    
    col1, col2 = st.columns(2)
    with col1:
        # Subject performance heatmap (by grade)
        heat_data = filtered_academic.pivot_table(values="Average_Score", index="Grade", columns="Subject", aggfunc="mean")
        fig2 = px.imshow(heat_data, text_auto=True, aspect="auto", color_continuous_scale="RdYlGn",
                         title="Average Score by Grade & Subject")
        st.plotly_chart(fig2, use_container_width=True)
    
    with col2:
        # Pass rate by grade (bar)
        pass_rate = filtered_academic.groupby("Grade")["Pass_Rate"].mean().reset_index()
        fig3 = px.bar(pass_rate, x="Grade", y="Pass_Rate", color="Pass_Rate",
                      color_continuous_scale="Blues", title="Pass Rate by Grade")
        st.plotly_chart(fig3, use_container_width=True)
    
    # Subject performance over years (line)
    subject_trend = filtered_academic.groupby(["Academic_Year", "Subject"])["Average_Score"].mean().reset_index()
    fig4 = px.line(subject_trend, x="Academic_Year", y="Average_Score", color="Subject",
                   markers=True, title="Subject Performance Across Years")
    st.plotly_chart(fig4, use_container_width=True)

# ==============================
# TAB 2: FINANCIAL PERFORMANCE
# ==============================
with tab2:
    st.subheader("Financial Performance Over Time")
    
    # Monthly fees and expenses line
    finance_monthly = filtered_finance.groupby("Date")[["Fees_Collected", "Total_Expenses"]].sum().reset_index()
    fig5 = px.line(finance_monthly, x="Date", y=["Fees_Collected", "Total_Expenses"],
                   title="Fees Collected vs Total Expenses (Monthly)",
                   labels={"value": "KES", "variable": "Category"})
    st.plotly_chart(fig5, use_container_width=True)
    
    col1, col2 = st.columns(2)
    with col1:
        # Profit trend
        profit_trend = filtered_finance.groupby("Date")["Profit"].sum().reset_index()
        fig6 = px.area(profit_trend, x="Date", y="Profit", title="Net Profit Over Time",
                       color_discrete_sequence=["green"])
        fig6.add_hline(y=0, line_dash="dash", line_color="red")
        st.plotly_chart(fig6, use_container_width=True)
    
    with col2:
        # Expense breakdown (pie)
        latest_year = max(years)
        year_expenses = filtered_finance[filtered_finance["Academic_Year"] == latest_year]
        expense_breakdown = {
            "Salaries": year_expenses["Salary_Expense"].sum(),
            "Utilities": year_expenses["Utilities"].sum(),
            "Other Expenses": year_expenses["Total_Expenses"].sum() - (year_expenses["Salary_Expense"].sum() + year_expenses["Utilities"].sum())
        }
        expense_df = pd.DataFrame(list(expense_breakdown.items()), columns=["Expense Type", "Amount"])
        fig7 = px.pie(expense_df, values="Amount", names="Expense Type", title=f"Expense Breakdown ({latest_year})")
        st.plotly_chart(fig7, use_container_width=True)
    
    # Annual financial summary bar
    annual_finance = filtered_finance.groupby("Academic_Year")[["Fees_Collected", "Total_Expenses", "Profit"]].sum().reset_index()
    fig8 = px.bar(annual_finance, x="Academic_Year", y=["Fees_Collected", "Total_Expenses", "Profit"],
                  barmode="group", title="Annual Financial Summary")
    st.plotly_chart(fig8, use_container_width=True)

# ==============================
# TAB 3: ENROLLMENT & DEMOGRAPHICS
# ==============================
with tab3:
    st.subheader("Enrollment Trends & Student Demographics")
    
    # Enrollment over years by grade (selected grades)
    enroll_trend = filtered_enrollment.groupby(["Academic_Year", "Grade"])["Enrollment"].sum().reset_index()
    fig9 = px.line(enroll_trend, x="Academic_Year", y="Enrollment", color="Grade",
                   markers=True, title="Enrollment by Grade Over Years")
    st.plotly_chart(fig9, use_container_width=True)
    
    col1, col2 = st.columns(2)
    with col1:
        # Gender distribution for latest year
        latest_year = max(years)
        gender_data = filtered_enrollment[filtered_enrollment["Academic_Year"] == latest_year]
        boys = gender_data["Boys"].sum()
        girls = gender_data["Girls"].sum()
        fig10 = px.pie(values=[boys, girls], names=["Boys", "Girls"], title=f"Gender Distribution ({latest_year})")
        st.plotly_chart(fig10, use_container_width=True)
    
    with col2:
        # Day vs Boarding vs Scholarship (from demo data)
        demo_year = filtered_demo[filtered_demo["Academic_Year"] == latest_year].iloc[0]
        demo_counts = [demo_year["Day_Scholars"], demo_year["Boarders"], demo_year["Scholarship"]]
        demo_labels = ["Day Scholars", "Boarders", "Scholarship"]
        fig11 = px.pie(values=demo_counts, names=demo_labels, title=f"Student Type ({latest_year})")
        st.plotly_chart(fig11, use_container_width=True)
    
    # Enrollment by grade (horizontal bar) for latest year
    enroll_latest = filtered_enrollment[filtered_enrollment["Academic_Year"] == latest_year].sort_values("Enrollment")
    fig12 = px.bar(enroll_latest, x="Enrollment", y="Grade", orientation="h",
                   color="Enrollment", title=f"Enrollment per Grade ({latest_year})")
    st.plotly_chart(fig12, use_container_width=True)

# ==============================
# TAB 4: RAW DATA & DOWNLOADS
# ==============================
with tab4:
    st.subheader("Download Filtered Data")
    
    dataset_choice = st.radio("Select dataset to preview/download:", 
                              ["Academic Data", "Financial Data", "Enrollment Data", "Demographic Data"])
    
    if dataset_choice == "Academic Data":
        st.dataframe(filtered_academic)
        csv = filtered_academic.to_csv(index=False).encode('utf-8')
        st.download_button("Download CSV", csv, "academic_data.csv", "text/csv")
    elif dataset_choice == "Financial Data":
        st.dataframe(filtered_finance)
        csv = filtered_finance.to_csv(index=False).encode('utf-8')
        st.download_button("Download CSV", csv, "financial_data.csv", "text/csv")
    elif dataset_choice == "Enrollment Data":
        st.dataframe(filtered_enrollment)
        csv = filtered_enrollment.to_csv(index=False).encode('utf-8')
        st.download_button("Download CSV", csv, "enrollment_data.csv", "text/csv")
    else:
        st.dataframe(filtered_demo)
        csv = filtered_demo.to_csv(index=False).encode('utf-8')
        st.download_button("Download CSV", csv, "demographic_data.csv", "text/csv")

# ------------------------------
# Footer
st.markdown("---")
st.caption("📌 Hekima School Dashboard – Data is synthetic for demonstration. Replace with real data sources.")
