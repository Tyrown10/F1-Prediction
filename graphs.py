import pandas as pd 
import matplotlib.pyplot as plt
import numpy as np

folder = "F1 Prediction data Folder/"

races_2022 = pd.read_csv(folder + "Formula1_2022season_raceResults.csv")
races_2023 = pd.read_csv(folder + "Formula1_2023season_raceResults.csv")
races_2024 = pd.read_csv(folder + "Formula1_2024season_raceResults.csv")
races_2025 = pd.read_csv(folder + "Formula1_2025Season_RaceResults.csv")
races_2026 = pd.read_csv(folder + "Formula1_2026Season_RaceResults.csv")

races_2022["Year"] = 2022
races_2023["Year"] = 2023
races_2024["Year"] = 2024
races_2025["Year"] = 2025
races_2026["Year"] = 2026

races = pd.concat(
    [races_2022, races_2023, races_2024, races_2025, races_2026],
    ignore_index=True)

#Getting position from races value
races["Position"] = pd.to_numeric(
    races["Position"], errors="coerce")

races["Starting Grid"] = pd.to_numeric(
    races["Starting Grid"], errors="coerce")


####Graph 1
###Heatmap for the 2 drivers and 11 teams

#Seasons to compare
Seasons = [2022, 2023, 2024, 2025, 2026]

races = races[races["Year"].isin(Seasons)].copy()

# Keep only rows with valid positions, teams, and drivers
races = races.dropna(subset=["Position", "Team", "Driver"])

#Mark the result was a Top 5 finish
races["Top5"] = (races["Position"] <= 5).astype(int)

# Each driver's Top 5 percentage for each teams
driver_stats = races.groupby(["Team", "Driver"])["Top5"].agg(["mean", "count"]).reset_index()

driver_stats["Top5_Percent"] = driver_stats["mean"] * 100

#Table of the teams and drivers 
teams = sorted(races["Team"].unique())

heatmap = np.full((len(teams),2), np.nan)
driver_names = np.full((len(teams),2), "", dtype=object)

for i, team in enumerate(teams):
    team_data = driver_stats[driver_stats["Team"] == team].sort_values("Top5_Percent", ascending=False)

    team_data = team_data.head(2)

    for j, (_, row) in enumerate(team_data.iterrows()):
        heatmap[i, j] = row["Top5_Percent"]
        driver_names[i, j] = row["Driver"]

#Ploting the heatmap 

fig, ax = plt.subplots(figsize=(12, 9))

im = ax.imshow(heatmap,cmap="Blues", vmin=0, vmax=100, aspect="auto")

#Labeling column and rows

ax.set_xticks([0, 1])
ax.set_xticklabels(["Driver 1", "Driver 2"])

ax.set_yticks(range(len(teams)))
ax.set_yticklabels(teams)

#Graph driver names and percetanges
for i in range(len(teams)):
    for j in range(2):
        if not np.isnan(heatmap[i, j]):

            #White txt for blue, black for light blue
            if heatmap[i, j] >= 50:
                text_color = "white"
            else: 
                text_color = "black"

            ax.text(j, i, f"{driver_names[i, j]}\n{heatmap[i, j]:.1f}%", ha="center", va="center", color=text_color)

cbar = ax.figure.colorbar(im, ax=ax)
cbar.set_label("Historical Top 5 Finish Percentage (%)")

ax.set_title(f"F1 Top 5 Performance ({min(Seasons)}-{max(Seasons)})")

ax.set_xlabel("Driver")
ax.set_ylabel("Teams")

plt.tight_layout()
plt.show()

print(driver_stats)


###Graph 2 Dumbbel graph, starting and finishing positions, gained or lost

### Graph 2: Dumbbell Chart
# Starting Grid vs Finishing Position

# Separate copy of race data
races2 = races.copy()

# Keep valid data
races2 = races2.dropna(
    subset=["Starting Grid", "Position", "Team", "Driver"]
)

races2 = races2[
    (races2["Starting Grid"] >= 1) &
    (races2["Position"] >= 1)
].copy()

# Select 22 drivers with the most race results
top_drivers = (
    races2.groupby("Driver")
    .size()
    .nlargest(22)
    .index
)

races2 = races2[
    races2["Driver"].isin(top_drivers)
].copy()

# Calculate average positions for each driver
driver_avg = (
    races2.groupby("Driver")[
        ["Starting Grid", "Position"]
    ]
    .mean()
    .reset_index()
)

# Find each driver's most recent team
latest_teams = (
    races2.sort_values("Year")
    .drop_duplicates("Driver", keep="last")
    [["Driver", "Team"]]
)

driver_avg = driver_avg.merge(
    latest_teams, on="Driver", how="left"
)

# Calculate average positions gained or lost
driver_avg["Change"] = (
    driver_avg["Starting Grid"] -
    driver_avg["Position"]
)

# Sort drivers by team
driver_avg = driver_avg.sort_values(
    ["Team", "Driver"]
).reset_index(drop=True)

print("Number of drivers:", len(driver_avg))

# Create graph
fig2, ax2 = plt.subplots(figsize=(14, 12))

y = np.arange(len(driver_avg))

# Draw connecting lines and dots
for i, (_, row) in enumerate(driver_avg.iterrows()):

    start = row["Starting Grid"]
    end = row["Position"]
    change = row["Change"]

    # Green = gained, red = lost, gray = no change
    if change > 0:
        color = "green"
    elif change < 0:
        color = "red"
    else:
        color = "gray"

    # Connecting line
    ax2.plot(
        [start, end], [i, i],
        color=color, linewidth=3, alpha=0.7
    )

    # Starting grid
    ax2.scatter(
        start, i, color="blue",
        s=90, zorder=3
    )

    # Finishing position
    ax2.scatter(
        end, i, color="orange",
        s=90, zorder=4
    )

    # Average positions gained/lost
    ax2.text(
        23, i, f"{change:+.1f}",
        va="center", fontsize=10,
        color=color
    )

# Driver names and teams
labels = [
    f"{row['Driver']} ({row['Team']})"
    for _, row in driver_avg.iterrows()
]

ax2.set_yticks(y)
ax2.set_yticklabels(labels)

# First driver at top
ax2.invert_yaxis()

# Grid positions
ax2.set_xticks(range(1, 23))
ax2.set_xlim(0, 25)

ax2.set_xlabel("Average Grid / Finishing Position")
ax2.set_ylabel("F1 Drivers")

ax2.set_title(
    f"F1 Starting vs Finishing Position "
    f"({min(Seasons)}-{max(Seasons)})"
)

# Legend
ax2.scatter([], [], color="blue",
            label="Starting Grid")
ax2.scatter([], [], color="orange",
            label="Finishing Position")
ax2.plot([], [], color="green",
         linewidth=3, label="Positions Gained")
ax2.plot([], [], color="red",
         linewidth=3, label="Positions Lost")

ax2.legend(loc="lower right")

ax2.grid(axis="x", linestyle="--", alpha=0.3)

plt.tight_layout()
plt.show()

# Print results
print(driver_avg[
    ["Driver", "Team", "Starting Grid", "Position", "Change"]
])
