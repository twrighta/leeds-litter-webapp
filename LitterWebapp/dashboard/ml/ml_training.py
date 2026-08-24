# Training the SGD Regressor model using the defined pipeline
import polars as pl
import pandas as pd
import joblib
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import SGDRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from pathlib import Path
from dotenv import load_dotenv
import os

load_dotenv()

base_dir_string = os.getenv("BASE_DIR")
training_csv_string = os.getenv("TRAINING_CSV")

# Define explicit absolute path for your project target directory
BASE_DIR = Path(
    base_dir_string
)


# Create the directory if it doesn't already exist
BASE_DIR.mkdir(parents=True, exist_ok=True)

# Load data
df2 = pd.read_csv(
    training_csv_string
)

X = df2[["description", "quantity"]]
y = df2["urgency_score"]

# Pipeline setup
tfidf_vectorizer = TfidfVectorizer(
    stop_words="english",
    lowercase=True,
    max_features=5000,
    ngram_range=(1, 3),
    norm="l2",
    sublinear_tf=True,
)

standard_scaler = StandardScaler()

preprocessor = ColumnTransformer(
    transformers=[
        ("tfidf", tfidf_vectorizer, "description"),
        ("scale", standard_scaler, ["quantity"]),
    ],
    remainder="drop",
)

sgd = SGDRegressor(
    loss="squared_error", penalty="l2", max_iter=1000, tol=1e-3, random_state=23489
)

# Fit
X_transformed = preprocessor.fit_transform(X)
sgd.fit(X_transformed, y)

# Save artifacts directly into dashboard/ml/
joblib.dump(sgd, BASE_DIR / "sgd_model.joblib")
joblib.dump(preprocessor, BASE_DIR / "preprocessor.joblib")
