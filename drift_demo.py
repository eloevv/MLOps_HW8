import numpy as np
import pandas as pd
from sklearn.datasets import load_iris
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from evidently.report import Report
from evidently.metric_preset import DataDriftPreset, ClassificationPreset
from evidently.metrics import DatasetDriftMetric, ColumnDriftMetric

iris = load_iris(as_frame=True)
X = iris.data
y = iris.target

X_ref, X_curr, y_ref, y_curr = train_test_split(X, y, test_size=0.3, random_state=42)

clf = RandomForestClassifier(n_estimators=50, random_state=42)
clf.fit(X_ref, y_ref)

X_curr_drifted = X_curr.copy()
for col in X_curr_drifted.columns:
    X_curr_drifted[col] = X_curr_drifted[col] * 1000

ref_df = X_ref.copy()
ref_df["target"] = y_ref.values
ref_df["prediction"] = clf.predict(X_ref)

curr_drifted_df = X_curr_drifted.copy()
curr_drifted_df["target"] = y_curr.values
curr_drifted_df["prediction"] = clf.predict(X_curr_drifted)

data_report = Report(metrics=[
    DatasetDriftMetric(),
    ColumnDriftMetric(column_name="sepal length (cm)"),
    ColumnDriftMetric(column_name="petal width (cm)"),
])

data_report.run(reference_data=ref_df, current_data=curr_drifted_df)
data_report.save_html("/home/claude/hw8/data_drift_report.html")

result = data_report.as_dict()
drift_detected = result["metrics"][0]["result"]["dataset_drift"]
drift_share = result["metrics"][0]["result"]["share_of_drifted_columns"]

print(f"Дрифт обнаружен: {drift_detected}")
print(f"Доля дрейфующих признаков: {drift_share:.0%}")

model_report = Report(metrics=[ClassificationPreset()])
model_report.run(reference_data=ref_df, current_data=curr_drifted_df)
model_report.save_html("/home/claude/hw8/model_degradation_report.html")

ref_acc = (ref_df["prediction"] == ref_df["target"]).mean()
curr_acc = (curr_drifted_df["prediction"] == curr_drifted_df["target"]).mean()
print(f"Accuracy на эталонных данных: {ref_acc:.3f}")
print(f"Accuracy на дрейфующих данных: {curr_acc:.3f}")
print(f"Деградация модели: {ref_acc - curr_acc:.3f}")
