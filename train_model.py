import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt
import shap
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score, ConfusionMatrixDisplay

df = pd.read_csv('border_data.csv')

le_weather = LabelEncoder()
le_zone    = LabelEncoder()
df['weather_encoded'] = le_weather.fit_transform(df['weather_condition'])
df['zone_encoded']    = le_zone.fit_transform(df['location_zone'])

features = [
    'time_of_day', 'group_size', 'movement_speed',
    'crossing_frequency', 'carrying_equipment',
    'prior_incidents', 'weather_encoded', 'zone_encoded'
]

X = df[features]
y = df['threat_label']

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

y_pred     = model.predict(X_test)
acc        = accuracy_score(y_test, y_pred)

print(f"\n✅ Model trained successfully!")
print(f"   Accuracy : {acc*100:.2f}%")
print(f"   Train size: {len(X_train)}  |  Test size: {len(X_test)}\n")
print("Classification Report:")
print(classification_report(y_test, y_pred))

cm = confusion_matrix(y_test, y_pred, labels=model.classes_)
disp = ConfusionMatrixDisplay(confusion_matrix=cm, display_labels=model.classes_)
disp.plot(cmap='Blues')
plt.title("Confusion Matrix — Border Threat Classifier")
plt.tight_layout()
plt.savefig('confusion_matrix.png', dpi=150)
plt.close()
print("✅ confusion_matrix.png saved!")

importances = model.feature_importances_
indices     = np.argsort(importances)[::-1]

plt.figure(figsize=(10, 5))
plt.bar(range(len(features)), importances[indices], color='steelblue')
plt.xticks(range(len(features)), [features[i] for i in indices], rotation=45, ha='right')
plt.title("Feature Importance — Random Forest")
plt.ylabel("Importance Score")
plt.tight_layout()
plt.savefig('feature_importance.png', dpi=150)
plt.close()
print("✅ feature_importance.png saved!")

joblib.dump(model,      'model.pkl')
joblib.dump(le_weather, 'le_weather.pkl')
joblib.dump(le_zone,    'le_zone.pkl')
joblib.dump(features,   'features.pkl')
print("✅ model.pkl + encoders saved!")

#print("⚙️ Generating SHAP Explainer (this may take a minute)...")
#explainer = shap.TreeExplainer(model)
#joblib.dump(explainer, 'explainer.pkl')
#print("✅ explainer.pkl saved successfully!")


print("⚙️ Generating Robust SHAP Explainer...")
# Using a small sample of the training data helps SHAP understand the baseline
# This prevents the "index out of range" error later in Streamlit
explainer = shap.TreeExplainer(model, data=X_train.sample(100, random_state=42))

joblib.dump(explainer, 'explainer.pkl')
print("✅ explainer.pkl updated with background data!")