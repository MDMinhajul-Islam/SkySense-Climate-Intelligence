import json
from pathlib import Path

import pandas as pd

r = Path("reports")
profile = json.loads((r / "tables/dataset_profile.json").read_text())
cleaning = json.loads((r / "tables/cleaning_report.json").read_text())
metrics = pd.read_csv(r / "metrics/model_metrics.csv")
best = pd.read_csv(r / "metrics/best_models_by_task.csv")
anomaly = pd.read_csv(r / "tables/anomaly_method_comparison.csv")
deep = json.loads((r / "metrics/deep_learning_metrics.json").read_text())
importance = pd.read_csv(r / "metrics/permutation_feature_importance.csv")
shap = pd.read_csv(r / "metrics/shap_feature_importance.csv")
env = pd.read_csv(r / "tables/environmental_associations.csv")
test = metrics[metrics.partition.eq("test")]
payload = {
    "profile": profile,
    "cleaning": cleaning,
    "best": best.fillna("").to_dict("records"),
    "test": test.fillna("").to_dict("records"),
    "anomaly": anomaly.to_dict("records"),
    "deep": deep,
    "top_permutation": importance.groupby(["target","horizon_days"], as_index=False).first().to_dict("records"),
    "top_shap": shap.groupby(["target","horizon_days"], as_index=False).first().to_dict("records"),
    "top_environmental": env.loc[env.spearman_pooled.abs().nlargest(5).index].to_dict("records"),
}
Path("presentation").mkdir(exist_ok=True)
Path("presentation/presentation_data.json").write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
print("Wrote presentation/presentation_data.json")
