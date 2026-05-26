from sklearn.ensemble import RandomForestClassifier
import pandas as pd
import joblib

df = pd.read_csv("historical_data.csv")

features = df[['ema50', 'ema200', 'rsi', 'atr']]
target = df['target']

model = RandomForestClassifier()
model.fit(features, target)

joblib.dump(model, "model.pkl")
