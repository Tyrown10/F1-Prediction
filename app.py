import streamlit as st
import stats
import graphs
import Base_line_starting_Grid

#Page set up
st.set_page_config(
    page_title="F1 Prediction Program",
    layout="wide")
st.title("F1 Top-5 Finishes Analysis Program")
#Navigation Menu
choice = st.sidebar.radio(
    "Select an option:",
    [
        "Home",
        "Driver Statistics",
        "Team Statistics",
        "Circuit Statistics",
        "Starting Grid Statistics",
        "Driver Consistency",
        "DNF Analysis",
        "Model Performance",
        "Race Prediction",
        "Graphs"])
#User Selection
if choice == "Home":

    st.header("Welcome to F1 Prediction!")

    st.write("Historical Formula 1 analysis from 2022-2026.")

    st.metric("Total Race Entries", len(stats.races))

    st.metric(
        "Model Accuracy",
        f"{Base_line_starting_Grid.accuracy:.2%}"
    )

elif choice == "Driver Statistics":

    st.header("Driver Statistics")
    st.dataframe(stats.driver_results)

elif choice == "Team Statistics":

    st.header("Team Statistics")
    st.dataframe(stats.top5_by_team.round(2))

elif choice == "Circuit Statistics":

    st.header("Circuit Statistics")
    st.dataframe(stats.track_grid.round(2))

elif choice == "Starting Grid Statistics":

    st.header("Starting Grid Statistics")
    st.dataframe(stats.top5_by_grid.round(2))
    st.bar_chart(stats.top5_by_grid)

elif choice == "Driver Consistency":

    st.header("Driver Consistency")
    st.dataframe(stats.driver_consistency.round(2))

elif choice == "DNF Analysis":

    st.header("Driver DNF Statistics")
    st.dataframe(stats.driver_dnf.round(2))

    st.header("Team DNF Statistics")
    st.dataframe(stats.team_dnf.round(2))

elif choice == "Model Performance":

    st.header("Model Performance")

    st.metric(
        "Model Accuracy",
        f"{Base_line_starting_Grid.accuracy:.2%}"
    )

elif choice == "Race Prediction":

    st.header("Race Prediction")
    st.write("Race prediction coming soon.")

elif choice == "Graphs":

    st.header("F1 Historical Performance")

    st.subheader("Driver and Team Heatmap")
    st.pyplot(graphs.fig, clear_figure=False)

    st.subheader("Starting vs Finishing Position")
    st.pyplot(graphs.fig2, clear_figure=False)

    st.subheader("Team and Circuit Heatmap")
    st.pyplot(graphs.fig3, clear_figure=False)

    st.subheader("Overall Team Performance")
    st.pyplot(graphs.fig4, clear_figure=False)