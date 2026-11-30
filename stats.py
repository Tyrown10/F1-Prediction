import pandas as pd

## Section 1 Loading Formula 1 datasets

# Folder containing the datasets
folder = "F1 Prediction data Folder/"

# Load race results from each season
races_2022 = pd.read_csv(folder + "Formula1_2022season_raceResults.csv")
races_2023 = pd.read_csv(folder + "Formula1_2023season_raceResults.csv")
races_2024 = pd.read_csv(folder + "Formula1_2024season_raceResults.csv")
races_2025 = pd.read_csv(folder + "Formula1_2025Season_RaceResults.csv")
races_2026 = pd.read_csv(folder + "Formula1_2026Season_RaceResults.csv")

# Add the season to each dataset
races_2022["Year"] = 2022
races_2023["Year"] = 2023
races_2024["Year"] = 2024
races_2025["Year"] = 2025
races_2026["Year"] = 2026

# Combine all seasons into one dataset
races = pd.concat(
    [races_2022, races_2023, races_2024, races_2025, races_2026],
    ignore_index=True)

if __name__ == "__main__":
# Display total number of entries
    print("\nTOTAL RACE ENTRIES:", len(races))

# Display number of entries for each season
    print("\nRACE ENTRIES BY YEAR:")
    print(races.groupby("Year").size())

## Section 2 Taking a look at the data from the files

# Convert positions into numbers
races["Position"] = pd.to_numeric(
    races["Position"], errors="coerce")

# Create a column showing whether a driver finished top 5
races["Top5"] = races["Position"].between(1, 5)

# Calculate top-5 finishing percentage by starting position
top5_by_grid = races.groupby("Starting Grid")["Top5"].mean() * 100
if __name__ == "__main__":
    print("\nTOP 5 FINISHING PERCENTAGE BY STARTING GRID:")
    print(top5_by_grid.round(2))

## Section 3 Taking a look at the teams

# Calculate top-5 finishing percentage by team
top5_by_team = races.groupby("Team")["Top5"].agg(
    ["sum", "count", "mean"]
)

# Convert to percentages
top5_by_team["Percentage"] = (
    top5_by_team["mean"] * 100
).round(2)

# Sort from highest to lowest
top5_by_team = top5_by_team.sort_values(
    "Percentage", ascending=False
)
if __name__ == "__main__":
    print("\nTOP 5 FINISHING PERCENTAGE BY TEAM:")
    print(top5_by_team[["sum", "count", "Percentage"]])

##Section 4 Looking at team placement and starting position

# Group starting positions into categories
races["Grid Group"] = pd.cut(
    races["Starting Grid"],
    bins=[0, 5, 10, 22],
    labels=["Front (1-5)", "Middle (6-10)", "Back (11-22)"]
)

# Compare team performance by starting position
team_grid = races.groupby(
    ["Team", "Grid Group"], observed=True
)["Top5"].agg(["sum", "count", "mean"])

# Convert to percentages
team_grid["Percentage"] = (
    team_grid["mean"] * 100
).round(2)

if __name__ == "__main__":
    print("\nTOP 5 FINISHES BY TEAM AND STARTING POSITION:")
    print(team_grid[["sum", "count", "Percentage"]])

##Section 5 The individual drivers

# Analyze top-5 finishes by driver
driver_results = races.groupby("Driver").agg(
    Top5_Finishes=("Top5", "sum"),
    Total_Races=("Top5", "count"),
    Average_Starting_Grid=("Starting Grid", "mean")
)

# Calculate top-5 percentage
driver_results["Top5_Percentage"] = (
    driver_results["Top5_Finishes"]
    / driver_results["Total_Races"] * 100
).round(2)

# Round average starting position
driver_results["Average_Starting_Grid"] = (
    driver_results["Average_Starting_Grid"].round(2)
)

# Sort by top-5 percentage
driver_results = driver_results.sort_values(
    "Top5_Percentage", ascending=False
)

if __name__ == "__main__":
    print("\nTOP 5 FINISHING PERCENTAGE BY DRIVER:")
    print(driver_results.to_string())

## Section 6 Looking at circuit performance

# Calculate top-5 finishes by track
track_results = races.groupby("Track")["Top5"].agg(
    ["sum", "count", "mean"]
)

# Convert to percentages
track_results["Percentage"] = (
    track_results["mean"] * 100
).round(2)

if __name__ == "__main__":
    print("\nTOP 5 FINISHING PERCENTAGE BY TRACK:")
    print(track_results[["sum", "count", "Percentage"]])

# Compare starting position groups at each track
track_grid = races.groupby(
    ["Track", "Grid Group"], observed=True
)["Top5"].agg(["sum", "count", "mean"])

# Convert to percentages
track_grid["Percentage"] = (
    track_grid["mean"] * 100
).round(2)

if __name__ == "__main__":
    print("\nTOP 5 FINISHES BY TRACK AND STARTING POSITION:")
    print(track_grid[["sum", "count", "Percentage"]].to_string())

### Section 7 Driver Consistency

driver_consistency = races.groupby("Driver")["Position"].agg(
    ["mean", "std","count"])
driver_consistency.columns = ["Average_Finish","Finish_Deviation", "Race_Count"]
driver_consistency = driver_consistency[
    driver_consistency["Race_Count"] >= 20
]
driver_consistency = driver_consistency.sort_values("Finish_Deviation")
if __name__ == "__main__":
    print("\nDRIVER CONSISTENCY:")
    print(driver_consistency.round(2))

## Section 8 DNF Analysis

#Exclude drivers who did not start
dnf_data = races[races["Time/Retired"] != "DNS"].copy()

#Identify races that ended in DNF
dnf_data["DNF"] = (dnf_data["Time/Retired"] == "DNF").astype(int)

# DNF percentage by driver
driver_dnf = dnf_data.groupby("Driver")["DNF"].agg(
    ["sum", "count"])

driver_dnf.columns = ["DNFs", "Total_Races"]

driver_dnf["DNF_Percentage"] = (
    driver_dnf["DNFs"] / driver_dnf["Total_Races"] * 100)

driver_dnf = driver_dnf.sort_values(
    "DNF_Percentage", ascending=False)

if __name__ == "__main__":
    print("\nDNF PERCENTAGE BY DRIVER:")
    print(driver_dnf.round(2))

# DNF percentage by team
team_dnf = dnf_data.groupby("Team")["DNF"].agg(
    ["sum", "count"])

team_dnf.columns = ["DNFs", "Total_Races"]

team_dnf["DNF_Percentage"] = (
    team_dnf["DNFs"] / team_dnf["Total_Races"] * 100)

team_dnf = team_dnf.sort_values(
    "DNF_Percentage", ascending=False)

if __name__ == "__main__":
    print("\nDNF PERCENTAGE BY TEAM:")
    print(team_dnf.round(2))