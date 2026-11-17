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


####Graph 1
###Heatmap for the 2 drivers and 11 teams

#Seasons to compare
seasons = [2022, 2023, 2024, 2025, 2026]

races = races[races["Season"].isin(seasons)].copy()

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
    team_data = driver_stats[driver_stats["team"] == team].sort_values("Top5_Percent", ascending=False)

    team_data = team_data.head(2)

    for j, (_, row) in enumerate(team_data.iterrows()):
        heatmap[i, j] = row["Top5_Percent"]
        driver_names[i, j] = row["Driver"]

#Ploting the heatmap 

fig, ax = plt.subplots(figsize=(12, 9))

im = ax.imshow(heatmap,cmap="RdYlGn", vmin=0, vmax=100, aspect="auto")

#Labeling column and rows

ax.set_xticks([0, 1])
ax.set_xticklabels(["Driver 1", "Driver 2"])

ax.set_yticks(range(len(teams)))
ax.set_yticklabels(teams)

#Graph driver names and percetanges
for i in range(len(teams)):
    for j in range(2):
        if not np.isnan(heatmap[i, j]):
            ax.text(j, i, f"{driver_names[i, j]}\n{heatmap[i, j]:.1f}%", ha="center", va="center", color="black")

cbar = ax.figure.colorbar(im, ax=ax)
cbar.set_label("Historical Top 5 Finish Percentage (%)")

ax.set_title(f"F1 Top 5 Performance ({min(seasons)}-{max(seasons)})")

ax.set_xlabel("Driver")
ax.set_ylabel("Teams")

plt.tight_layout()
plt.show()


###Graph 2 
###Heatmap, of the column of the drivers and the row of teams, Who is most likely to finish on top
races = races[races["Season"].isin(seasons)].copy()

#Positions to numbers
races["Position"] = pd.to_numeric(races["Position"], errors="coerce")
races["Grid"] = pd.to_numeric(races["Grid"], errors="coerce")

#Keep valid starting positions
races = races[races["Grid"].between(1, 22)].copy()

#Mark whether each driver finished Top 5
races["Top5"] = (races["Position"] <= 5).astype(int)

#Group Starting positions
grid_labels = ["1-3", "4-5", "6-10","11-15", "16+"]

races["Grid Group"] = pd.cut(
    races["Grid"], bins=[0, 3, 5, 10, 15, 22], labels=grid_labels)

#Calculate team Top 5 rate for each starting group
team_stats = (races.groupby(["Team", "Grid_Group"], observed=True)["Top5"].agg(["mean", "count"]).reset_index())
team_stats["Top5_Percent"] = team_stats["mean"] * 100

#Creating a heatmap table
heatmap2 = team_stats.pivot(index="Team", columns="Grid_Group", values="Top5_Percent")

#Creating table showing number of race starts
counts = team_stats.pivot(index="Team", columns="Grid_Group", values="count")

#Keeping starting positions in order
heatmap = heatmap.reindex(columns=grid_labels)
counts = counts.reindex(index=heatmap.index, columns=grid_labels)

#Plotting heatmap 2
fig, ax = plt.subplots(figsize=(12, 9))

im = ax.imshow(np.ma.masked_invalid(heatmap), cmap="RdYlGn", vmin=0, vmax=100, aspect="auto")

#Labeling axes
ax.set_xticks(range(len(grid_labels)))
ax.set_xticklabels(grid_labels)

ax.set_yticks(np.arange(len(heatmap.index)))
ax.set_yticklabels(heatmap.index)

#Showing percetages and sample sizes
for i in range(len(heatmap.index)):
    for j in range(len(grid_labels)):
        value = heatmap.iloc[i, j]
        count = counts.iloc[i, j]
        if pd.notna(value):
            ax.text(j, i, f"{value:.1f}%\n(n={int(count)})", ha="center", va="center", color="black")

#Color Bar
cbar = ax.figure.colorbar(im, ax=ax)
cbar.set_label("Historical Top 5 Finish Percentage (%)")

ax.set_title(f"F1 Top 5 Performance by Starting Position ({min(seasons)}-{max(seasons)})")
ax.set_xlabel("Starting Grid Position")
ax.set_ylabel("F1 Teams")

plt.tight_layout()
plt.show()

print(team_stats)

##Comparing teams near the front

front_grid = races[races["Grid"].between(1, 5)]

#Calculating Top 5 for each team
front_stats = (front_grid.groupby("Team")["Top5"].agg(["mean", "count"]))
front_stats["Top5_Percent"] = front_stats["mean"] * 100

#Sort highest to lowest
front_stats = front_stats.sort_values("Top5_Percent", ascending=False)

#Plot
plt.figure(figsize=(11, 7))
plt.barh(front_stats.index, front_stats["Top5_Percent"])
plt.gca().invert_yaxis()

plt.xlabel("Top 5 Finish Percentage (%)")
plt.ylabel("F1 Teams")
plt.title("F1 Teams: Top 5 Finishes When Starting 1st - 5th Position")
plt.tight_layout()
plt.show()

print(front_stats)

