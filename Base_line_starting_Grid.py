import glob  # Import glob to easily find and load multiple season CSV files matching a pattern
import numpy as np  # Import NumPy for numerical array operations
import pandas as pd  # Import Pandas for loading and handling tabular data
from sklearn.linear_model import LogisticRegression  # Import the Logistic Regression classifier
from sklearn.metrics import accuracy_score, classification_report  # Import metrics to test prediction accuracy
from sklearn.model_selection import train_test_split  # Import function to split data for training and testing


# 1. LOAD & PREPARE THE DATA FROM YOUR FOLDER

# Use glob to find all season race results CSVs inside your data folder
csv_files = glob.glob(
    "F1 Prediction data Folder/Formula1_*[sS]eason_[rR]aceResults.csv")
print("Number of CSV files loaded:", len(csv_files))

# Load and combine all available season CSV files into one master DataFrame
df_list = [pd.read_csv(file) for file in csv_files]  # Read each CSV file into a list
df = pd.concat(
    df_list, ignore_index=True
)  # Concatenate all season dataframes together

# Inspect available columns if needed (uncomment line below to check exact headers)
# print(df.columns)

# Note: Adjust these column names ('GridPosition', 'Position', 'Driver', 'Team')
# if your CSV headers vary slightly. Standard datasets use grid and position columns.
# Define the correct column names from our CSV files
grid_col = 'Starting Grid'
pos_col = 'Position'
driver_col = 'Driver'
team_col = 'Team'

# Convert starting grid and finishing positions into numbers
df[grid_col] = pd.to_numeric(df[grid_col], errors='coerce')
df[pos_col] = pd.to_numeric(df[pos_col], errors='coerce')

# Filter out rows where grid position is 0 or missing (e.g., pit lane starts)
df = df[df[grid_col] > 0].copy()  # Keep only valid starting slots (1-20)

# Create binary target variable: 1 if the driver finished in the Top 5, 0 otherwise
df['top_5'] = (df[pos_col] <= 5).astype(
    int
)  # Convert condition into binary integers (1 or 0)


# 2. BASELINE: HISTORICAL PROBABILITIES

# Group data by starting grid position and compute the percentage of Top 5 finishes
historical_probs = (
    df.groupby(grid_col)['top_5'].mean().reset_index()
)  # Calculate historical likelihood per grid spot
historical_probs.columns = [
    'grid',
    'historical_top5_probability',
]  # Rename columns for clarity

print('--- Historical Top 5 Probability by Starting Grid Position ---')
print(historical_probs.head(5))  # Print baseline probabilities for front row spots


# 3. ADVANCED MODEL: LOGISTIC REGRESSION (GRID + DRIVER + TEAM)

# Define features to use: grid position, driver identity, and constructor team identity
features = [grid_col, driver_col, team_col, "Track"]

# One-hot encode categorical text fields (driver and team) into binary 0/1 columns
X = pd.get_dummies(
    df[features], drop_first=True
)  # drop_first prevents multicollinearity issues
y = df['top_5']  # Set target variable (1 for Top 5 finish, 0 otherwise)

# Split dataset into training set (80%) to learn patterns and test set (20%) to evaluate accuracy
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# Initialize Logistic Regression model with a high iteration limit to ensure clean optimization convergence
log_reg = LogisticRegression(
    max_iter=1000
)  # Create the logistic regression classifier instance

# Train the model using the training data split
log_reg.fit(
    X_train, y_train
)  # Model learns relationships between grid/driver/team and finishing Top 5


# 4. EVALUATE & TEST PREDICTIONS

# Predict binary outcomes (0 or 1) on the unseen test set
y_pred = log_reg.predict(
    X_test
)  # Model forecasts whether each test entry finished Top 5

# Calculate overall accuracy comparing predictions against actual race results
accuracy = accuracy_score(
    y_test, y_pred
)  # Compute ratio of correct predictions
print(f'\nModel Accuracy (Grid + Driver + Team + Track): {accuracy:.2%}')  # Output final percentage score

# Print detailed evaluation breakdown (Precision, Recall, F1-Score)
print('\nClassification Report:')
print(
    classification_report(y_test, y_pred)
)
## Custom Race Prediction

def predict_race(driver, team, track, grid):

    # Create a DataFrame using the user's selections
    race_input = pd.DataFrame({
        "Starting Grid": [grid],
        "Driver": [driver],
        "Team": [team],
        "Track": [track]
    })

    # Convert text into numerical columns
    race_input = pd.get_dummies(race_input)

    # Match the columns used to train the model
    race_input = race_input.reindex(
        columns=X.columns, fill_value=0
    )

    # Calculate the probability of a Top 5 finish
    probability = log_reg.predict_proba(race_input)[0][1]

    return probability * 100