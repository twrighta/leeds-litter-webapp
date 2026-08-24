# Scikit learn pipeline for preprocessing data for sentiment analysis (regression output) of litter descriptions

"""
from sklearn.linear_model import SGDRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer

# vectorizer for text data
tfidf_vectorizer = TfidfVectorizer(stop_words='english',
                                  lowercase=True,
                                  max_features=5000,
                                  ngram_range=(1, 3),
                                  norm='l2')

standard_scaler = StandardScaler()

# column transformer to apply the vectorizer to the 'description' column
preprocessor = ColumnTransformer(
    transformers=[
        ('tfidf', tfidf_vectorizer, 'description'),
        ('scale', standard_scaler, 'quantity')
    ],
    remainder='passthrough'  # pass through other columns (quantity)
)


# SGD model for estimating urgency based on description and quantity of litter.
sgd = SGDRegressor(loss='squared_error', penalty='l2', max_iter=1000, tol=1e-3, random_state=23489)
"""
# Ended up doing in a Jupyter notebook for ease of iteration, but this is the code to train the model and save it for later use.
# https://www.kaggle.com/code/thomaswrightanderson/create-description-sentiment-predictor