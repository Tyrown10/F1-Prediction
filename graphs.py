from matplotlib.colors import LinearSegmentedColormap
import pandas as pd 
import matplotlib.pyplot as plt
import numpy as np
import os
from matplotlib.lines import Line2D

# Set white backgrounds for all figures
plt.rcParams["figure.facecolor"] = "white"
plt.rcParams["axes.facecolor"] = "white"
plt.rcParams["savefig.facecolor"] = "white"

#create a folder to save the images
os.makedirs("figures", exist_ok=True)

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


#### Graph 1
### Heatmap for the 2 drivers and consistent teams

# Seasons to compare
Seasons = [2022, 2023, 2024, 2025, 2026]

# Separate copy of the original race data
races1 = races.copy()

races1 = races1[races1["Year"].isin(Seasons)].copy()

# Standardize team names across all five seasons
team_names = {
    "Racing Bulls": r"Alpha\s*Tauri|Racing Bulls|\bRB\b",
    "Red Bull": r"Red Bull",
    "Ferrari": r"^Ferrari|Scuderia Ferrari",
    "Mercedes": r"^Mercedes",
    "McLaren": r"McLaren",
    "Aston Martin": r"Aston Martin",
    "Alpine": r"Alpine",
    "Williams": r"Williams",
    "Haas": r"Haas",
    "Sauber / Audi": r"Sauber|Alfa Romeo|Audi",
    "Cadillac": r"Cadillac"
}

# Match different team names
original_names = races1["Team"].str.strip()

races1["Team"] = original_names

for team, pattern in team_names.items():
    mask = original_names.str.contains(
        pattern, case=False, regex=True, na=False
    )

    races1.loc[mask, "Team"] = team

# Find teams appearing in all five seasons
team_years = races1.groupby("Team")["Year"].nunique()

consistent_teams = team_years[
    team_years == len(Seasons)
].index

# Check team participation across the five seasons
print(pd.crosstab(races1["Team"], races1["Year"]))

# Keep only consistent teams
races1 = races1[
    races1["Team"].isin(consistent_teams)
].copy()

# Convert positions to numeric values
races1["Position"] = pd.to_numeric(
    races1["Position"], errors="coerce"
)

# Keep only rows with valid positions, teams, and drivers
races1 = races1.dropna(
    subset=["Position", "Team", "Driver"]
)

races1 = races1[races1["Position"] >= 1].copy()

# Mark the result as a Top 5 finish
races1["Top5"] = races1["Position"].between(1, 5).astype(int)

# Each driver's Top 5 percentage for each team
driver_stats = races1.groupby(
    ["Team", "Driver"]
)["Top5"].agg(["mean", "count"]).reset_index()

driver_stats["Top5_Percent"] = driver_stats["mean"] * 100

# Table of consistent teams and drivers
teams = sorted(consistent_teams)

heatmap = np.full((len(teams), 2), np.nan)
driver_names = np.full((len(teams), 2), "", dtype=object)

for i, team in enumerate(teams):

    team_data = driver_stats[
        driver_stats["Team"] == team
    ].sort_values("Top5_Percent", ascending=False)

    team_data = team_data.head(2)

    for j, (_, row) in enumerate(team_data.iterrows()):
        heatmap[i, j] = row["Top5_Percent"]
        driver_names[i, j] = row["Driver"]

# Plotting the heatmap
fig, ax = plt.subplots(figsize=(12, 9))

im = ax.imshow(
    heatmap,
    cmap="Blues",
    vmin=0,
    vmax=100,
    aspect="auto"
)

# Labeling columns and rows
ax.set_xticks([0, 1])
ax.set_xticklabels(["Driver 1", "Driver 2"])

ax.set_yticks(range(len(teams)))
ax.set_yticklabels(teams)

# Graph driver names and percentages
for i in range(len(teams)):
    for j in range(2):

        if not np.isnan(heatmap[i, j]):

            # White text for dark blue, black for light blue
            if heatmap[i, j] >= 50:
                text_color = "white"
            else:
                text_color = "black"

            ax.text(
                j, i,
                f"{driver_names[i, j]}\n{heatmap[i, j]:.1f}%",
                ha="center",
                va="center",
                color=text_color
            )

cbar = ax.figure.colorbar(im, ax=ax)
cbar.set_label("Historical Top 5 Finish Percentage (%)")

ax.set_title(
    f"Consistent F1 Teams: Top 5 Performance "
    f"({min(Seasons)}-{max(Seasons)})"
)

ax.set_xlabel("Driver")
ax.set_ylabel("Teams")

# Display consistent teams
print("Consistent teams:", teams)
print("Total consistent teams:", len(teams))

# Figure 1 caption
# Manually reserve space below the heatmap
fig.subplots_adjust(
    left=0.15,
    right=0.90,
    top=0.94,
    bottom=0.25
)

# Figure 1 caption
fig.text(
    0.5, 0.06,
    "Figure 1. Top 5 finish percentages for the two highest-performing drivers\n"
    "from each consistent F1 team (2022-2026).\n"
    "Max Verstappen has the highest Top 5 finish percentage at 86.7%.",
    ha="center",
    va="bottom",
    fontsize=11,
    color="black"
)

# Save Graph 1
fig.savefig(
    "figures/driver_heatmap.png",
    dpi=200,
    bbox_inches="tight",
    facecolor="white"
)

# Reserve space for the caption
fig.tight_layout(rect=[0.02, 0.15, 0.98, 0.98])


plt.tight_layout()




###Graph 2 Dumbbel graph, starting and finishing positions, gained or lost
#This graph shows the 22 drivers with the most race results and their average starting grid and finishing position, along with the average positions gained or lost.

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

# Find drivers who participated in every season
driver_years = races2.groupby("Driver")["Year"].nunique()

consistent_drivers = driver_years[
    driver_years == len(Seasons)
].index

# Keep only consistent drivers
races2 = races2[
    races2["Driver"].isin(consistent_drivers)
].copy()

# Select the top 10 based on average finishing position
top_drivers = (
    races2.groupby("Driver")["Position"]
    .mean()
    .nsmallest(10)
    .index
)

# Keep only the top 10 drivers
races2 = races2[
    races2["Driver"].isin(top_drivers)
].copy()


# Define driver_avg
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

#Combine driver averages with their teams
driver_avg = driver_avg.merge(
    latest_teams, on="Driver", how="left"
)

# Calculate average positions gained or lost
driver_avg["Change"] = (
    driver_avg["Starting Grid"] -
    driver_avg["Position"]
)

# Sort by best average finishing position
driver_avg = driver_avg.sort_values(
    "Position", ascending=True
).reset_index(drop=True)

# Sort drivers by team
driver_avg = driver_avg.sort_values(
    ["Team", "Driver"]
).reset_index(drop=True)



# Create graph
fig2, ax2 = plt.subplots(figsize=(14, 7))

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
    f"F1 Top 10 Consistent Drivers: Starting vs Finishing Position "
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

ax2.legend(loc="upper left")

ax2.grid(axis="x", linestyle="--", alpha=0.3)

plt.tight_layout()

# Figure 2 caption
fig2.text(
    0.5, 0.02,
    "Figure 2. Average starting and finishing positions of the ten best-performing\n"
    "consistent drivers. Green indicates positions gained, while red indicates positions lost.",
    ha="center",
    va="bottom",
    fontsize=10,
    color="black"
)

fig2.tight_layout(rect=[0, 0.10, 1, 1])

#plt.show()





###Graph 3, circuits and teams, average finishing position

### Graph 3: Consistent Teams and Circuits
### Improved Circuit Performance Heatmap

from matplotlib.patches import Rectangle, Patch

# Separate copy of the original race data
races3 = races.copy()

# Select seasons
Seasons = [2022, 2023, 2024, 2025, 2026]

races3 = races3[
    races3["Year"].isin(Seasons)
].copy()

# Reuse standardized team names from Graph 1
original_names3 = races3["Team"].str.strip()

races3["Team"] = original_names3

for team, pattern in team_names.items():

    mask = original_names3.str.contains(
        pattern,
        case=False,
        regex=True,
        na=False
    )

    races3.loc[mask, "Team"] = team

# Remove unnecessary spaces from circuit names
races3["Track"] = races3["Track"].str.strip()

# Find teams appearing in every season
team_years = races3.groupby("Team")["Year"].nunique()

consistent_teams = team_years[
    team_years == len(Seasons)
].index

# Find circuits appearing in every season
track_years = races3.groupby("Track")["Year"].nunique()

consistent_tracks = track_years[
    track_years == len(Seasons)
].index

# Keep only consistent teams and circuits
races3 = races3[
    races3["Team"].isin(consistent_teams) &
    races3["Track"].isin(consistent_tracks)
].copy()

# Convert finishing positions to numeric
races3["Position"] = pd.to_numeric(
    races3["Position"],
    errors="coerce"
)

# Keep valid finishing positions
races3 = races3.dropna(
    subset=["Team", "Track", "Position"]
)

races3 = races3[
    races3["Position"] >= 1
].copy()

# Mark Top 5 finishes
races3["Top5"] = (
    races3["Position"].between(1, 5)
).astype(int)

# Calculate Top 5 percentages and result counts
team_stats = (
    races3.groupby(["Team", "Track"])["Top5"]
    .agg(["mean", "count"])
    .reset_index()
)

team_stats["Top5_Percent"] = (
    team_stats["mean"] * 100
)

# Create heatmap table
heatmap3 = team_stats.pivot(
    index="Team",
    columns="Track",
    values="Top5_Percent"
)

# Number of valid driver race results
counts3 = team_stats.pivot(
    index="Team",
    columns="Track",
    values="count"
)

# Rank teams by overall Top 5 percentage
team_ranking = (
    races3.groupby("Team")["Top5"]
    .mean()
    .sort_values(ascending=False)
)

# Include all consistent teams and circuits
heatmap3 = heatmap3.reindex(
    index=consistent_teams,
    columns=consistent_tracks
)

# Rank circuits by how many teams achieved Top 5 finishes
circuit_ranking3 = (
    heatmap3.gt(0)
    .sum(axis=0)
    .sort_values(ascending=False)
)

# Include teams without valid results at the bottom
team_order3 = team_ranking.index.tolist()

team_order3 += [
    team for team in consistent_teams
    if team not in team_order3
]

# Reorder heatmap
heatmap3 = heatmap3.reindex(
    index=team_order3,
    columns=circuit_ranking3.index
)

# Reorder result counts
counts3 = counts3.reindex(
    index=heatmap3.index,
    columns=heatmap3.columns
)

# Create display table with overall percentage
display_heatmap3 = heatmap3.copy()

display_heatmap3["Overall"] = (
    team_ranking * 100
)

# Determine figure size automatically
width3 = max(
    15,
    len(display_heatmap3.columns) * 1.05
)

height3 = max(
    7,
    len(display_heatmap3.index) * 0.65
)

# Create graph
fig3, ax3 = plt.subplots(
    figsize=(width3, height3)
)

# Custom white-to-dark-purple color scheme
cmap3 = LinearSegmentedColormap.from_list(
    "CustomPurple",
    [
        "#FFFFFF",
        "#E9DDF5",
        "#C3A6E0",
        "#9163CB",
        "#60369E",
        "#351568"
    ]
)

# Gray indicates missing results
cmap3.set_bad("#D3D3D3")

# Plot heatmap
im3 = ax3.imshow(
    np.ma.masked_invalid(
        display_heatmap3.to_numpy()
    ),
    cmap=cmap3,
    vmin=0,
    vmax=100,
    aspect="auto"
)

# Circuit labels
ax3.set_xticks(
    range(len(display_heatmap3.columns))
)

ax3.set_xticklabels(
    display_heatmap3.columns,
    rotation=45,
    ha="right",
    fontsize=10
)

# Team labels
ax3.set_yticks(
    range(len(display_heatmap3.index))
)

ax3.set_yticklabels(
    display_heatmap3.index,
    fontsize=11
)

# Make team names bold
for label in ax3.get_yticklabels():
    label.set_fontweight("bold")

# Make overall column label bold
ax3.get_xticklabels()[-1].set_fontweight("bold")

# Display percentages inside each cell
for i in range(len(display_heatmap3.index)):

    for j in range(len(display_heatmap3.columns)):

        value = display_heatmap3.iloc[i, j]

        if pd.notna(value):

            # White text on darker purple
            if value >= 50:
                text_color = "white"
            else:
                text_color = "black"

            ax3.text(
                j,
                i,
                f"{value:.1f}%",
                ha="center",
                va="center",
                fontsize=9,
                fontweight="bold",
                color=text_color
            )

        else:

            ax3.text(
                j,
                i,
                "N/A",
                ha="center",
                va="center",
                fontsize=9,
                color="dimgray"
            )

# Highlight the best-performing team at each circuit
for j, track in enumerate(heatmap3.columns):

    # Find highest Top 5 percentage
    best_value = heatmap3[track].max()

    # Only highlight positive percentages
    if pd.notna(best_value) and best_value > 0:

        for i, team in enumerate(heatmap3.index):

            value = heatmap3.loc[team, track]

            # Highlight all teams tied for best
            if pd.notna(value) and np.isclose(
                value, best_value
            ):

                ax3.add_patch(
                    Rectangle(
                        (j - 0.5, i - 0.5),
                        1,
                        1,
                        fill=False,
                        edgecolor="#DAA520",
                        linewidth=2.5,
                        zorder=4
                    )
                )

# Separate the overall performance column
ax3.axvline(
    len(display_heatmap3.columns) - 1.5,
    color="black",
    linewidth=2
)

# Add gridlines between cells
ax3.set_xticks(
    np.arange(
        -0.5,
        len(display_heatmap3.columns),
        1
    ),
    minor=True
)

ax3.set_yticks(
    np.arange(
        -0.5,
        len(display_heatmap3.index),
        1
    ),
    minor=True
)

ax3.grid(
    which="minor",
    color="white",
    linewidth=1
)

ax3.tick_params(
    which="minor",
    bottom=False,
    left=False
)

# Add colorbar
cbar3 = fig3.colorbar(
    im3,
    ax=ax3,
    pad=0.02
)

cbar3.set_label(
    "Top 5 Finish Percentage (%)",
    fontsize=11
)

cbar3.set_ticks([0, 25, 50, 75, 100])

cbar3.set_ticklabels(
    ["0%", "25%", "50%", "75%", "100%"]
)

# Graph title
ax3.set_title(
    "F1 Consistent Teams: Circuit Performance (2022-2026)",
    fontsize=16,
    fontweight="bold",
    pad=20
)

# Axis labels
ax3.set_xlabel(
    "Circuits",
    fontsize=12
)

ax3.set_ylabel(
    "F1 Teams",
    fontsize=12
)

# Create custom legend
legend_elements3 = [

    Patch(
        facecolor="white",
        edgecolor="#DAA520",
        linewidth=2.5,
        label="Best Team at Each Circuit"
    ),

    Patch(
        facecolor="#D3D3D3",
        edgecolor="gray",
        label="No Available Valid Results"
    ),

    Patch(
        facecolor="white",
        edgecolor="gray",
        label="0% = No Top 5 Finishes"
    )
]

# Display graph
# Add legend below graph
fig3.legend(
    handles=legend_elements3,
    loc="lower center",
    bbox_to_anchor=(0.5, 0.18),
    ncol=3,
    fontsize=10,
    frameon=True,
    title="Graph Legend"
)

# Additional information
fig3.text(
    0.5, 0.145,
    "Teams are ranked by overall Top 5 finish percentage.",
    ha="center",
    fontsize=10,
    color="dimgray"
)

fig3.text(
    0.5, 0.115,
    "Circuits are ordered by the number of teams "
    "achieving at least one Top 5 finish.",
    ha="center",
    fontsize=10,
    color="dimgray"
)

fig3.text(
    0.5, 0.085,
    "Only teams and circuits appearing in all five seasons "
    "are included.",
    ha="center",
    fontsize=10,
    color="dimgray"
)

# Figure 3 caption
fig3.text(
    0.5, 0.015,
    "Figure 3. Top 5 finish percentages for consistent F1 teams across consistent circuits.\n"
    "Darker purple indicates better performance, while gold outlines highlight the best teams.",
    ha="center",
    va="bottom",
    fontsize=11,
    color="black"
)

# Increase figure height
fig3.set_size_inches(width3, height3 + 3)

# Reserve space for legend and caption
fig3.tight_layout(
    rect=[0.02, 0.30, 0.98, 0.98]
)




### Graph 4: Overall Team Performance Bar Chart

# Use the same team ranking from Graph 3
team_percent = team_ranking * 100

fig4, ax4 = plt.subplots(figsize=(12, 8))

# White to dark blue color scheme
colors = plt.cm.Blues(
    np.linspace(0.35, 0.95, len(team_percent))
)

bars = ax4.barh(
    team_percent.index,
    team_percent.values,
    color=colors
)

# Best team at the top
ax4.invert_yaxis()

# Add percentages to bars
for bar, value in zip(bars, team_percent.values):

    ax4.text(
        bar.get_width() + 1,
        bar.get_y() + bar.get_height() / 2,
        f"{value:.1f}%",
        va="center",
        fontsize=10
    )

ax4.set_xlabel("Historical Top 5 Finish Percentage (%)")
ax4.set_ylabel("F1 Teams")

ax4.set_title(
    f"F1 Team Performance Across Consistent Circuits "
    f"({min(Seasons)}-{max(Seasons)})"
)

ax4.set_xlim(0, 110)
ax4.grid(axis="x", linestyle="--", alpha=0.3)
ax4.set_axisbelow(True)

plt.tight_layout()

# Figure 4 caption
fig4.text(
    0.5, 0.02,
    "Figure 4. Overall Top 5 finish percentages for consistent F1 teams across\n"
    "consistent circuits (2022-2026), ranked from highest to lowest performance.",
    ha="center",
    va="bottom",
    fontsize=10,
    color="black"
)

fig4.tight_layout(rect=[0, 0.08, 1, 1])

# Display both graphs
#plt.show()


### Graph 5: Historical Team Performance Line Chart


# Separate copy of the original race data
races5 = races.copy()

# Seasons to compare
Seasons = [2022, 2023, 2024, 2025, 2026]

races5 = races5[
    races5["Year"].isin(Seasons)
].copy()

# Standardize team names
team_names5 = {
    "Racing Bulls": r"Alpha\s*Tauri|Racing Bulls|\bRB\b",
    "Red Bull": r"Red Bull",
    "Ferrari": r"Ferrari",
    "Mercedes": r"Mercedes",
    "McLaren": r"McLaren",
    "Aston Martin": r"Aston Martin",
    "Alpine": r"Alpine",
    "Williams": r"Williams",
    "Haas": r"Haas",
    "Sauber / Audi": r"Sauber|Alfa Romeo|Audi",
    "Cadillac": r"Cadillac"
}

# Match different team names across seasons
original_names5 = races5["Team"].str.strip()

races5["Team"] = original_names5

for team, pattern in team_names5.items():

    mask = original_names5.str.contains(
        pattern,
        case=False,
        regex=True,
        na=False
    )

    races5.loc[mask, "Team"] = team

# Identify consistent and non-consistent teams
team_years5 = races5.groupby("Team")["Year"].nunique()

consistent_teams5 = team_years5[
    team_years5 == len(Seasons)
].index

non_consistent_teams5 = team_years5[
    team_years5 < len(Seasons)
].index

# Convert finishing positions to numeric values
races5["Position"] = pd.to_numeric(
    races5["Position"],
    errors="coerce"
)

# Keep valid race results
races5 = races5.dropna(
    subset=["Team", "Position"]
)

races5 = races5[
    races5["Position"] >= 1
].copy()

# Mark Top 5 finishes
races5["Top5"] = (
    races5["Position"].between(1, 5)
).astype(int)

# Calculate Top 5 percentage for each team and season
team_performance5 = (
    races5.groupby(["Year", "Team"])["Top5"]
    .mean() * 100
)

# Create table containing teams and seasons
line_data5 = team_performance5.unstack()

# Include all seasons and all participating teams
line_data5 = line_data5.reindex(
    index=Seasons,
    columns=team_years5.index
)

# Number of teams
teams5 = line_data5.columns
n_teams = len(teams5)

# Determine the number of rows and columns
n_cols = 3
n_rows = int(np.ceil(n_teams / n_cols))

# Create individual graphs for each team
fig5, axes5 = plt.subplots(
    n_rows,
    n_cols,
    figsize=(15, 3.5 * n_rows),
    sharex=True,
    sharey=True,
    squeeze=False
)

# Convert axes into a one-dimensional array
axes5 = axes5.flatten()

# Assign team-inspired colors
team_colors5 = {
    "Red Bull": "#3671C6",
    "Ferrari": "#E80020",
    "McLaren": "#FF8000",
    "Mercedes": "#20B2AA",
    "Aston Martin": "#229971",
    "Williams": "#64C4FF",
    "Alpine": "#FF87BC",
    "Haas": "#808080",
    "Racing Bulls": "#6692FF",
    "Sauber / Audi": "#52B252",
    "Cadillac": "#333333"
}

# Plot each team separately
for i, team in enumerate(teams5):

    ax5 = axes5[i]

    # Distinguish consistent and non-consistent teams
    if team in consistent_teams5:
        line_style = "-"
        status = "Consistent"
    else:
        line_style = "--"
        status = "Non-consistent"

    # Get team color
    color = team_colors5.get(team, "gray")

    # Plot team performance without markers
    ax5.plot(
        line_data5.index,
        line_data5[team],
        color=color,
        linestyle=line_style,
        linewidth=2.5
    )

    # Assign markers based on annual performance
    for year, value in line_data5[team].items():

        # Only plot seasons with valid results
        if pd.notna(value):

            # Filled circle: at least one Top 5 finish
            if value > 0:
                marker_color = color

            # Empty circle: no Top 5 finishes
            else:
                marker_color = "white"

            # Plot marker
            ax5.scatter(
                year,
                value,
                marker="o",
                s=55,
                facecolors=marker_color,
                edgecolors=color,
                linewidths=1.8,
                zorder=3
            )

            # Display percentage above each marker
            ax5.annotate(
                f"{value:.1f}%",
                (year, value),
                xytext=(0, 8),
                textcoords="offset points",
                ha="center",
                fontsize=9
            )

    # Team name and participation status
    ax5.set_title(
        f"{team} ({status})",
        fontweight="bold",
        fontsize=11
    )

    # Axis settings
    ax5.set_xticks(Seasons)
    ax5.set_xlim(2021.7, 2026.3)
    ax5.set_ylim(-5, 115)
    ax5.set_yticks([0, 25, 50, 75, 100])

    # Display axis labels on every subplot
    ax5.tick_params(
        labelbottom=True,
        labelleft=True
    )

    # Gridlines
    ax5.grid(
        linestyle="--",
        alpha=0.3
    )

    ax5.set_axisbelow(True)

# Remove unused graphs
for j in range(n_teams, len(axes5)):
    fig5.delaxes(axes5[j])

# Overall title
fig5.suptitle(
    "F1 Historical Team Performance (2022-2026)",
    fontsize=18,
    fontweight="bold"
)

# Overall axis labels
# Overall axis labels
fig5.supxlabel(
    "Season",
    y=0.24,
    fontsize=12
)

fig5.supylabel(
    "Top 5 Finish Percentage (%)",
    fontsize=12
)


# Create custom legend
legend_elements5 = [

    # Solid line: consistent teams
    Line2D(
        [0], [0],
        color="black",
        linestyle="-",
        linewidth=2.5,
        label="Consistent Team (All 5 Seasons)"
    ),

    # Dashed line: non-consistent teams
    Line2D(
        [0], [0],
        color="black",
        linestyle="--",
        linewidth=2.5,
        label="Non-Consistent Team (Fewer Than 5 Seasons)"
    ),

    # Filled circle: at least one Top 5 finish
    Line2D(
        [0], [0],
        color="black",
        marker="o",
        markerfacecolor="black",
        linestyle="None",
        markersize=7,
        label="At Least One Top 5 Race Finish"
    ),

    # Empty circle: no Top 5 finishes
    Line2D(
        [0], [0],
        color="black",
        marker="o",
        markerfacecolor="white",
        markeredgewidth=1.5,
        linestyle="None",
        markersize=7,
        label="No Top 5 Race Finishes"
    )
]
# Shared legend
fig5.legend(
    handles=legend_elements5,
    loc="lower center",
    bbox_to_anchor=(0.5, 0.12),
    ncol=2,
    fontsize=10,
    title="Graph Legend",
    title_fontsize=12,
    frameon=True,
    columnspacing=2.5,
    labelspacing=0.8
)

# Additional information
fig5.text(
    0.5, 0.09,
    "Missing markers indicate no available valid race results.",
    ha="center",
    fontsize=10,
    color="dimgray"
)

fig5.text(
    0.5, 0.065,
    "Top 5 Percentage = Top 5 finishes / Valid driver race results x 100",
    ha="center",
    fontsize=10,
    color="dimgray"
)

# Figure 5 caption
fig5.text(
    0.5, 0.015,
    "Figure 5. Annual Top 5 finish percentages showing changes in team performance\n"
    "from 2022 to 2026. Solid lines represent teams participating in all five seasons,\n"
    "while dashed lines represent teams participating in fewer seasons.",
    ha="center",
    va="bottom",
    fontsize=11,
    color="black"
)

# Adjust figure size
fig5.set_size_inches(15, 3 * n_rows + 2)

# Reserve space for axis labels, legend, and caption
fig5.tight_layout(
    rect=[0.03, 0.28, 0.99, 0.95]
)

# Save the graph
fig5.savefig(
    "figures/historical_team_performance.png",
    dpi=200,
    bbox_inches="tight"
)

# Display the graph

# Figure 5 caption
fig5.text(
    0.5, -0.04,
    "Figure 5. Annual Top 5 finish percentages showing changes in team performance\n"
    "from 2022 to 2026. Solid lines represent teams that participated in all five seasons,\n"
    "while dashed lines represent teams that participated in fewer seasons.",
    ha="center",
    va="bottom",
    fontsize=10,
    color="black"
)



### Graph 6: Stacked Bar Chart
### Consistent Team Finishing Position Distribution

# Separate copy of the standardized race data
races6 = races5.copy()

# Keep only teams that participated in all five seasons
races6 = races6[
    races6["Team"].isin(consistent_teams5)
].copy()

# Keep valid finishing positions
races6 = races6.dropna(
    subset=["Team", "Position"]
)

races6 = races6[
    races6["Position"] >= 1
].copy()

# Define finishing position categories
categories6 = [
    "Podium (P1-P3)",
    "P4-P5",
    "P6-P10",
    "P11+"
]

# Categorize each finishing position
races6["Finish_Category"] = pd.cut(
    races6["Position"],
    bins=[0, 3, 5, 10, np.inf],
    labels=categories6
)

# Count finishing results for each team and category
finish_counts6 = pd.crosstab(
    races6["Team"],
    races6["Finish_Category"]
)

# Make sure all categories are included
finish_counts6 = finish_counts6.reindex(
    columns=categories6,
    fill_value=0
)

# Convert counts into percentages
finish_percent6 = (
    finish_counts6.div(
        finish_counts6.sum(axis=1),
        axis=0
    ) * 100
)

# Calculate overall Top 5 percentage for ranking
top5_ranking6 = (
    finish_percent6["Podium (P1-P3)"] +
    finish_percent6["P4-P5"]
)

# Sort teams by highest Top 5 percentage
team_order6 = top5_ranking6.sort_values(
    ascending=False
).index

finish_percent6 = finish_percent6.reindex(
    team_order6
)

# Create graph
fig6, ax6 = plt.subplots(figsize=(14, 8))

# Forest green to light green color scheme
colors6 = [
    "#0B3D0B",  # Dark forest green: Podium
    "#228B22",  # Forest green: P4-P5
    "#81B29A",  # Sage green: P6-P10
    "#DDEEDB"   # Light green: P11+
]

# Starting position for each stacked bar
left6 = np.zeros(len(finish_percent6))

# Plot each finishing position category
for i, category in enumerate(categories6):

    values = finish_percent6[category].values

    bars = ax6.barh(
        finish_percent6.index,
        values,
        left=left6,
        color=colors6[i],
        edgecolor="white",
        linewidth=0.8,
        height=0.7,
        label=category
    )

    # Display percentages inside each section
    for j, value in enumerate(values):

        # Avoid cluttering very small sections
        if value >= 5:

            # White text on darker greens
            # Black text on lighter greens
            if i < 2:
                text_color = "white"
            else:
                text_color = "black"

            ax6.text(
                left6[j] + value / 2,
                j,
                f"{value:.1f}%",
                ha="center",
                va="center",
                fontsize=10,
                fontweight="bold",
                color=text_color
            )

    # Move the starting position for the next category
    left6 += values

# Best-performing team at the top
ax6.invert_yaxis()

# Axis labels
ax6.set_xlabel(
    "Percentage of Valid Driver Race Results (%)",
    fontsize=11
)

ax6.set_ylabel(
    "F1 Teams",
    fontsize=11
)

# Graph title
ax6.set_title(
    "F1 Consistent Teams: Finishing Position Distribution "
    "(2022-2026)",
    fontsize=15,
    fontweight="bold"
)

# Axis settings
ax6.set_xlim(0, 100)
ax6.set_xticks(np.arange(0, 101, 10))

# Create shared legend
ax6.legend(
    title="Finishing Position Categories",
    loc="upper center",
    bbox_to_anchor=(0.5, -0.12),
    ncol=4,
    fontsize=10,
    title_fontsize=11,
    frameon=True
)

# Additional information
fig6.text(
    0.5, 0.13,
    "Only teams participating in all five seasons are included.",
    ha="center",
    fontsize=10,
    color="dimgray"
)

fig6.text(
    0.5, 0.105,
    "Teams are ranked by their overall Top 5 finish percentage.",
    ha="center",
    fontsize=10,
    color="dimgray"
)

fig6.text(
    0.5, 0.08,
    "Percentages below 5% are not labeled to avoid clutter.",
    ha="center",
    fontsize=10,
    color="dimgray"
)

# Figure 6 caption
fig6.text(
    0.5, 0.02,
    "Figure 6. Distribution of finishing positions for consistent F1 teams (2022-2026).\n"
    "The stacked bars compare how frequently each team finishes in different position categories.",
    ha="center",
    va="bottom",
    fontsize=11,
    color="black"
)

# Increase figure height
fig6.set_size_inches(14, 10)

# Reserve space for legend and caption
fig6.tight_layout(
    rect=[0.02, 0.28, 0.98, 0.98]
)


# Save the graph
fig6.savefig(
    "figures/team_finishing_distribution.png",
    dpi=200,
    bbox_inches="tight"
)

# Figure 6 caption
fig6.text(
    0.5, -0.05,
    "Figure 6. Distribution of finishing positions for consistent F1 teams (2022-2026).\n"
    "The stacked bars compare how frequently each team finishes in different position categories.",
    ha="center",
    va="bottom",
    fontsize=10,
    color="black"
)




if __name__ == "__main__":
    #Graph 1: Top 5 Finishing Percentage by Driver and Team
    print(driver_stats)

    #Graph 2: Average Starting Grid vs Finishing Position
    print("Number of drivers:", len(driver_avg))
    print(driver_avg[
    ["Driver", "Team", "Starting Grid", "Position", "Change"]
])
    # Print results

    #Graph 3: Consistent Teams and Circuits (2022-2026)
    print("Consistent teams:")
    print(consistent_teams.tolist())
    print("Consistent circuits:")
    print(consistent_tracks.tolist())
    print(heatmap3.round(1))

    #Graph 4: Overall Team Performance Bar Chart
     #Print team rankings
    print("Team Rankings:")

    print((team_ranking * 100).round(2))

    #Graph 5: Historical Team Performance Line Chart
    # Graph 5: Historical Team Performance
    print("Total teams:", n_teams)
    print("Consistent teams:")
    print(consistent_teams5.tolist())

    print("Non-consistent teams:")
    print(non_consistent_teams5.tolist())

    print("Yearly Team Performance:")
    print(line_data5.round(2))
    
    # Graph 6: Consistent Team Finishing Distribution
    print("Finishing Position Counts:")
    print(finish_counts6)

    print("Finishing Position Percentages:")
    print(finish_percent6.round(2))

    print("Total Percentage for Each Team:")
    print(finish_percent6.sum(axis=1).round(2))
    plt.show()


 # Saving Figures
    # Save all figures at 200 DPI with white backgrounds
    # and prevent titles, labels, and legends from being cut off

    fig.savefig(
        "figures/driver_heatmap.png",
        dpi=200,
        bbox_inches="tight",
        facecolor="white"
    )

    fig2.savefig(
        "figures/starting_vs_finishing.png",
        dpi=200,
        bbox_inches="tight",
        facecolor="white"
    )

    fig3.savefig(
        "figures/circuit_heatmap.png",
        dpi=200,
        bbox_inches="tight",
        facecolor="white"
    )

    fig4.savefig(
        "figures/team_performance.png",
        dpi=200,
        bbox_inches="tight",
        facecolor="white"
    )

    fig5.savefig(
        "figures/historical_team_performance.png",
        dpi=200,
        bbox_inches="tight",
        facecolor="white"
    )

    fig6.savefig(
        "figures/team_finishing_distribution.png",
        dpi=200,
        bbox_inches="tight",
        facecolor="white"
    )

    print("\nAll six figures have been successfully saved.")

    # Display all figures after saving
    plt.show()


    