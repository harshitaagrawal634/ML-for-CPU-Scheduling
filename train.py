import os
import numpy as np
import pandas as pd
import csv

# Ensure plots directory exists
os.makedirs("plots", exist_ok=True)

# Load dataset
df = pd.read_csv("csv/dataset_after_run.csv")
array = df.values
columns = df.columns.tolist()
print(df.head())
prog_map = {"bub": "1", "fac": "2", "mat": "3", "hs": "4", "fib": "5", "ms": "6"}

# Custom train-test split
def train_test_split(X, y, test_size=0.3):
    indices = np.arange(len(X))
    np.random.shuffle(indices)
    split = int(len(X) * (1 - test_size))
    return X[indices[:split]], X[indices[split:]], y[indices[:split]], y[indices[split:]]

# Manual variance thresholding
def variance_threshold(X, threshold=0):
    variances = np.var(X, axis=0)
    selected = variances > threshold
    return X[:, selected], selected

# ETL process with normalization
def etl():
    isolate = int(0.80 * len(array))
    np.random.shuffle(array)
    dataset_isolated = array[isolate:].tolist()
    array_train = array[:isolate]

    # Map program names to numbers
    for i in range(len(array_train)):
        array_train[i][0] = float(prog_map[array_train[i][0]])

    X = array_train[:, 0:31].astype(float)
    Y = array_train[:, 33].astype(float)

    # Normalize Y
    Y_min = Y.min()
    Y_max = Y.max()
    Y = (Y - Y_min) / (Y_max - Y_min + 1e-10)  # Prevent division by zero

    # Apply variance threshold
    X, selected = variance_threshold(X, threshold=0)
    selected_columns = [columns[i] for i in range(len(selected)) if selected[i]]

    # Save isolated dataset
    with open('proc_dataset_isolated.csv', 'w', newline='') as f:
        csv.writer(f).writerows(dataset_isolated)
    
    return X, Y, selected_columns, Y_min, Y_max

X, Y, selected_columns, Y_min, Y_max = etl()

# Custom Decision Tree Regressor
class DecisionTree:
    def __init__(self, max_depth=5, min_samples_split=2):
        self.max_depth = max_depth
        self.min_samples_split = min_samples_split
        self.tree = {}

    class Node:
        def __init__(self, feature=None, threshold=None, left=None, right=None, value=None):
            self.feature = feature
            self.threshold = threshold
            self.left = left
            self.right = right
            self.value = value

    def _mse(self, y):
        return np.mean((y - np.mean(y))**2)

    def _best_split(self, X, y):
        best = {"mse": float('inf'), "feature": None, "thresh": None}
        for feature in range(X.shape[1]):
            thresholds = np.unique(X[:, feature])
            for thresh in thresholds:
                left = y[X[:, feature] <= thresh]
                right = y[X[:, feature] > thresh]
                if len(left) < 1 or len(right) < 1:
                    continue
                curr_mse = (self._mse(left) * len(left) + self._mse(right) * len(right))
                if curr_mse < best["mse"]:
                    best.update({"feature": feature, "thresh": thresh, "mse": curr_mse})
        return best["feature"], best["thresh"]

    def _build_tree(self, X, y, depth=0):
        if depth >= self.max_depth or len(y) < self.min_samples_split:
            return self.Node(value=np.mean(y))

        feature, thresh = self._best_split(X, y)
        if feature is None:
            return self.Node(value=np.mean(y))

        left_idx = X[:, feature] <= thresh
        right_idx = ~left_idx
        left = self._build_tree(X[left_idx], y[left_idx], depth + 1)
        right = self._build_tree(X[right_idx], y[right_idx], depth + 1)
        return self.Node(feature, thresh, left, right)

    def fit(self, X, y):
        self.tree = self._build_tree(X, y)

    def _predict(self, x, node):
        if node.value is not None:
            return node.value
        if x[node.feature] <= node.threshold:
            return self._predict(x, node.left)
        else:
            return self._predict(x, node.right)

    def predict(self, X):
        return np.array([self._predict(x, self.tree) for x in X])

# Corrected AdaBoost Regressor
class AdaBoost:
    def __init__(self, n_estimators=25, learning_rate=1.0):
        self.n_estimators = n_estimators
        self.learning_rate = learning_rate
        self.models = []
        self.weights = []

    def fit(self, X, y):
        sample_weights = np.full(len(y), 1/len(y))
        for _ in range(self.n_estimators):
            tree = DecisionTree(max_depth=1)
            tree.fit(X, y)
            pred = tree.predict(X)
            
            # Calculate normalized errors
            errors = np.abs(y - pred)
            D = errors.max()
            if D == 0:
                D = 1e-10  # Avoid division by zero
            losses = errors / D  # Losses in [0, 1]
            
            # Compute weighted error
            error = np.sum(sample_weights * losses) / np.sum(sample_weights)
            if error >= 1.0 or error <= 0:
                break  # Stop if error is out of bounds
            
            beta = error / (1 - error)
            alpha = self.learning_rate * np.log(1 / beta)
            
            # Update sample weights
            sample_weights *= np.power(beta, (1 - losses))
            sample_weights /= np.sum(sample_weights)
            
            self.models.append(tree)
            self.weights.append(alpha)

    def predict(self, X):
        if not self.models:
            return np.zeros(len(X))
        preds = np.zeros(len(X))
        total_weight = np.sum(self.weights)
        for model, alpha in zip(self.models, self.weights):
            preds += alpha * model.predict(X)
        return preds / total_weight

# Random Forest Regressor
class RandomForest:
    def __init__(self, n_trees=10, max_depth=5, sample_ratio=0.8, feature_ratio=0.6):
        self.n_trees = n_trees
        self.max_depth = max_depth
        self.sample_ratio = sample_ratio
        self.feature_ratio = feature_ratio
        self.trees = []

    def fit(self, X, y):
        n_samples = int(self.sample_ratio * len(X))
        n_features = int(self.feature_ratio * X.shape[1])

        for _ in range(self.n_trees):
            # Bootstrap sample
            idx = np.random.choice(len(X), n_samples, replace=True)
            X_sample = X[idx]
            y_sample = y[idx]

            # Feature selection
            features = np.random.choice(X.shape[1], n_features, replace=False)
            X_subset = X_sample[:, features]

            tree = DecisionTree(max_depth=self.max_depth)
            tree.fit(X_subset, y_sample)
            self.trees.append((tree, features))

    def predict(self, X):
        if not self.trees:
            return np.zeros(len(X))
        preds = []
        for tree, features in self.trees:
            pred = tree.predict(X[:, features])
            preds.append(pred)
        return np.mean(preds, axis=0)

# Evaluation Metrics
def r2_score(y_true, y_pred):
    ss_res = np.sum((y_true - y_pred)**2)
    ss_tot = np.sum((y_true - np.mean(y_true))**2)
    return 1 - (ss_res / ss_tot) if ss_tot != 0 else 0

def mae(y_true, y_pred):
    return np.mean(np.abs(y_true - y_pred))

def mse(y_true, y_pred):
    return np.mean((y_true - y_pred)**2)

# Model Execution with denormalization
def dtb():
    X_train, X_test, y_train, y_test = train_test_split(X, Y, test_size=0.3)
    model = AdaBoost(n_estimators=25)
    model.fit(X_train, y_train)
    preds = model.predict(X_test)
    
    # Denormalize predictions and test values
    preds = preds * (Y_max - Y_min) + Y_min
    y_test = y_test * (Y_max - Y_min) + Y_min
    
    print(f"AdaBoost R2: {r2_score(y_test, preds):.4f}")
    print(f"MAE: {mae(y_test, preds):.4f}")
    print(f"MSE: {mse(y_test, preds):.4f}")

def rf():
    X_train, X_test, y_train, y_test = train_test_split(X, Y, test_size=0.3)
    model = RandomForest(n_trees=10, max_depth=5)
    model.fit(X_train, y_train)
    preds = model.predict(X_test)
    
    # Denormalize predictions and test values
    preds = preds * (Y_max - Y_min) + Y_min
    y_test = y_test * (Y_max - Y_min) + Y_min
    
    print(f"Random Forest R2: {r2_score(y_test, preds):.4f}")
    print(f"MAE: {mae(y_test, preds):.4f}")
    print(f"MSE: {mse(y_test, preds):.4f}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        if sys.argv[1] == "dtb":
            dtb()
        elif sys.argv[1] == "rf":
            rf()
        else:
            print(f"Unknown model: {sys.argv[1]}")
    else:
        print("Specify model: dtb or rf")