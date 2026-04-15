# ================================
# 1. IMPORT LIBRARIES
# ================================
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.preprocessing import LabelEncoder
import joblib


# ================================
# 2. LOAD DATASET
# ================================
df = pd.read_csv("clean_flight_data.csv")

print("Dataset Shape:", df.shape)


# ================================
# 3. CREATE TARGET VARIABLE
# ================================
# Delay = 1 if ARRDELAY > 15 else 0
df['Delay'] = (df['ARRDELAY'] > 15).astype(int)


# ================================
# 4. FEATURE SELECTION (API FRIENDLY 🔥)
# ================================
# ❌ DEPDELAY removed
# ✔ Only pre-flight features

features = ['MARKETING_AIRLINE_NETWORK', 'ORIGIN', 'DEST', 'CRSELAPSEDTIME']

X = df[features]
y = df['Delay']


# ================================
# 5. ENCODING (IMPORTANT 🔥)
# ================================
le_airline = LabelEncoder()
le_origin = LabelEncoder()
le_dest = LabelEncoder()

X['MARKETING_AIRLINE_NETWORK'] = le_airline.fit_transform(X['MARKETING_AIRLINE_NETWORK'])
X['ORIGIN'] = le_origin.fit_transform(X['ORIGIN'])
X['DEST'] = le_dest.fit_transform(X['DEST'])


# ================================
# 6. TRAIN-TEST SPLIT
# ================================
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)


# ================================
# 7. TRAIN MODEL
# ================================
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)


# ================================
# 8. EVALUATION
# ================================
y_pred = model.predict(X_test)

accuracy = accuracy_score(y_test, y_pred)
print("\nModel Accuracy:", accuracy)


# ================================
# 9. SAMPLE PREDICTION (NEW FORMAT)
# ================================
sample = pd.DataFrame(
    [[
        le_airline.transform(['DL'])[0],
        le_origin.transform(['MSP'])[0],
        le_dest.transform(['RDU'])[0],
        150
    ]],
    columns=['MARKETING_AIRLINE_NETWORK', 'ORIGIN', 'DEST', 'CRSELAPSEDTIME']
)

prediction = model.predict(sample)

print("\nSample Prediction (1=Delayed, 0=On-time):", prediction[0])


# ================================
# 10. SAVE MODEL + ENCODERS
# ================================
joblib.dump(model, "model.pkl")
joblib.dump(le_airline, "le_airline.pkl")
joblib.dump(le_origin, "le_origin.pkl")
joblib.dump(le_dest, "le_dest.pkl")

print("\nModel and encoders saved successfully ✅")