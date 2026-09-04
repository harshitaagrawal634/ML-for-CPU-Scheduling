import os
from sklearn import preprocessing
from sklearn.feature_selection import VarianceThreshold
from sklearn.model_selection import GridSearchCV
from sklearn import model_selection, tree
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import AdaBoostRegressor, RandomForestRegressor
from sklearn.neighbors import KNeighborsRegressor
from sklearn.svm import SVR
from sklearn.neural_network import MLPRegressor
from sklearn.metrics import r2_score, explained_variance_score, mean_absolute_error, mean_squared_error

import sys
import csv
import numpy as np
import pandas as pd
import scikitplot
import joblib
import matplotlib.pyplot as plt

# Ensure plots directory exists
os.makedirs("plots", exist_ok=True)

# Load dataset
df = pd.read_csv("csv/dataset_after_run.csv")
array = df.values
columns = df.columns

prog_map = {"bub": "1", "fac": "2", "mat": "3", "hs": "4", "fib": "5", "ms": "6"}
X = []
Y = []
Y_test = []
selected_columns = []
prediction = []

def etl():
    global array, X, Y, selected_columns
    isolate = int(0.80 * len(array))
    np.random.shuffle(array)
    dataset_isolated = array[isolate:].tolist()
    array = array[:isolate]

    X = array[:, 0:31]
    Y = array[:, 33]

    for index in range(len(X)):
        X[index][0] = prog_map[X[index][0]]

    selection = VarianceThreshold()
    X = selection.fit_transform(X)
    selected_columns = [columns[i] for i, selected in enumerate(selection.get_support()) if selected]

    with open('proc_dataset_isolated.csv', 'w', newline='') as f:
        csvwriter = csv.writer(f)
        csvwriter.writerows(dataset_isolated)

etl()

def dt():
    global Y_test, prediction
    X_train, X_test, Y_train, Y_test = model_selection.train_test_split(X, Y, test_size=0.30, random_state=1)
    model = tree.DecisionTreeRegressor(criterion='squared_error', splitter='best')
    model.fit(X_train, Y_train)
    prediction = model.predict(X_test)
    print_accuracy(model, 'model_dt')
    
    scikitplot.estimators.plot_feature_importances(model, feature_names=selected_columns, x_tick_rotation=90, text_fontsize='small')
    plt.ylabel('Feature Importance')
    plt.savefig("plots/feature_importance_dt.png")
    plt.close()

def dtb():
    global Y_test, prediction
    X_train, X_test, Y_train, Y_test = model_selection.train_test_split(X, Y, test_size=0.30)
    model = AdaBoostRegressor(DecisionTreeRegressor(max_depth=50), n_estimators=25, loss='exponential')
    model.fit(X_train, Y_train)
    prediction = model.predict(X_test)
    print_accuracy(model, 'model_dtb')
    
    plt.plot(range(len(prediction)), prediction, 'ro')
    plt.plot(range(len(prediction)), Y_test)
    plt.legend(['Prediction', 'Actual data'])
    plt.xlabel('Testing data')
    plt.ylabel('Time in microseconds')
    plt.savefig("plots/dtb_predictions.png")
    plt.close()

def rf():
    global Y_test, prediction
    X_train, X_test, Y_train, Y_test = model_selection.train_test_split(X, Y, test_size=0.30)
    model = RandomForestRegressor(criterion='squared_error', n_estimators=10)
    model.fit(X_train, Y_train)
    prediction = model.predict(X_test)
    print_accuracy(model, 'model_rf')
    
    scikitplot.estimators.plot_learning_curve(model, X_test, Y_test)
    plt.title('Learning Curve')
    plt.savefig("plots/learning_curve_rf.png")
    plt.close()

def knn():
    global Y_test, prediction
    X_train, X_test, Y_train, Y_test = model_selection.train_test_split(X, Y, test_size=0.40, random_state=1)
    parameters = {'n_neighbors': [2, 5, 10], 'weights': ['uniform', 'distance'], 'algorithm': ['auto', 'ball_tree', 'kd_tree', 'brute']}
    model = GridSearchCV(KNeighborsRegressor(), parameters, verbose=1)
    model.fit(X_train, Y_train)
    prediction = model.predict(X_test)
    print_accuracy(model, 'model_knn')
    
    plt.hist(Y_test, bins=100, histtype='stepfilled')
    plt.xlabel('Testing data')
    plt.ylabel('Time in microseconds')
    plt.savefig("plots/knn_histogram.png")
    plt.close()

def svm():
    global Y_test, prediction
    X_train, X_test, Y_train, Y_test = model_selection.train_test_split(X, Y, test_size=0.20, random_state=1)
    X_train, X_test, Y_train, Y_test = map(preprocessing.scale, [X_train, X_test, Y_train, Y_test])
    parameters = {'kernel': ('linear', 'poly', 'rbf', 'sigmoid'), 'C': [1, 10], 'shrinking': (True, False)}
    model = GridSearchCV(SVR(), parameters, verbose=1)
    model.fit(X_train, Y_train)
    prediction = model.predict(X_test)
    print_accuracy(model, 'model_svm')

def mlp():
    global Y_test, prediction
    X_train, X_test, Y_train, Y_test = model_selection.train_test_split(X, Y, test_size=0.30, random_state=1)
    X_train, X_test, Y_train, Y_test = map(preprocessing.scale, [X_train, X_test, Y_train, Y_test])
    param_grid = {'activation': ['identity', 'logistic', 'tanh', 'relu'], 'solver': ['lbfgs', 'sgd', 'adam'], 'hidden_layer_sizes': [(1,), (5,), (10,), (15,), (20,), (30,), (50,)]}
    model = GridSearchCV(MLPRegressor(), param_grid, verbose=1)
    model.fit(X_train, Y_train)
    prediction = model.predict(X_test)
    print_accuracy(model, 'model_mlp')

def print_accuracy(model, name):
    difference = [abs(p - y) / y if y != 0 else 0 for p, y in zip(prediction, Y_test)]
    print(f'Raw Accuracy = {100.0 - (100 * sum(difference) / len(difference))}')
    print(f'R2 Score = {r2_score(Y_test, prediction)}')
    print(f'MAE = {mean_absolute_error(Y_test, prediction)}')
    print(f'MSE = {mean_squared_error(Y_test, prediction)}')
    joblib.dump(model, f'{name}.sav')

def undefined():
    print(f'No ML algorithm called {sys.argv[1]}')

if __name__ == "__main__":
    models = {'dt': dt, 'dtb': dtb, 'rf': rf, 'knn': knn, 'svm': svm, 'mlp': mlp}
    models.get(sys.argv[1], undefined)()
