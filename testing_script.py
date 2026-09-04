import joblib
import numpy as np
import csv
import pandas as pd
import sys
from sklearn.feature_selection import VarianceThreshold

# Load trained model
model = joblib.load(f'model_{sys.argv[1]}.sav')

# Program mappings
prog_map = {"bub": "1", "fac": "2", "mat": "3", "hs": "4", "fib": "5", "ms": "6"}
prog_rev = {"1": "bub.c", "2": "fac.c", "3": "mat.c", "4": "hs.c", "5": "fib.c", "6": "ms.c"}

# Load dataset
df = pd.read_csv("proc_dataset_isolated.csv")
array = df.values

# Extract features and labels
X_raw = array[:, 0:31]  # Features before feature selection
Y = array[:, 33]  # Target variable

# Convert program names to numeric values
for index in range(len(X_raw)):
    X_raw[index][0] = prog_map[X_raw[index][0]]

# Apply feature selection (same as training)
selection = VarianceThreshold()
X_selected = selection.fit_transform(X_raw)

# Function to find best nice value
def find_best_nice_value(row):
    min_time = float('inf')
    # max_time = 0.0
    best_nice_value = 0
    row = row.reshape(1, -1)

    for nice_value in range(-20, 20):
        row[0][10] = nice_value
        exe_time = model.predict(row)[0]
        print(f"Nice Value: {nice_value}, Predicted Execution Time: {exe_time}")  # <-- Print results
        if exe_time < min_time:
            best_nice_value = nice_value
            min_time = exe_time

    # for nice_value in range(-20, 20):
    #     row[0][10] = nice_value
    #     exe_time = model.predict(row)[0]
    #     print(f"Nice Value: {nice_value}, Predicted Execution Time: {exe_time}")  # <-- Print results
    #     if exe_time > max_time:
    #         best_nice_value = nice_value
    #         max_time = exe_time

    # print(f"✅ Best Nice Value: {best_nice_value} with Execution Time: {max_time}")
    print(f"✅ Best Nice Value: {best_nice_value} with Execution Time: {min_time}")
    return best_nice_value


# Generate new input list
new_input_list = []

for idx, row in enumerate(X_raw):
    prog_name = prog_rev[row[0]]
    prog_input_size = row[17]

    # Use transformed row for consistency
    new_nice_value = find_best_nice_value(X_selected[idx])

    # Append optimal and default nice values
    new_input_list.append([prog_name, prog_input_size, new_nice_value])
    new_input_list.append([prog_name, prog_input_size, 0])

# Save new inputs to CSV
with open('input_modified.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerows(new_input_list)

print("✅ New input file 'input_modified.csv' generated successfully!")
