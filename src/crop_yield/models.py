"""Regression baselines and fixed model specifications."""
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import BaggingRegressor, GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.neighbors import KNeighborsRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.tree import DecisionTreeRegressor
from xgboost import XGBRegressor
from .data import NUM, TARGET


def models(seed=42):
    return {
        "Linear Regression": LinearRegression(),
        "Random Forest": RandomForestRegressor(random_state=seed, n_jobs=2),
        "Gradient Boosting": GradientBoostingRegressor(random_state=seed),
        "XGBoost": XGBRegressor(random_state=seed, n_jobs=2),
        "KNN": KNeighborsRegressor(n_neighbors=5),
        "Decision Tree": DecisionTreeRegressor(random_state=seed),
        "Bagging Regressor": BaggingRegressor(n_estimators=150, random_state=seed, n_jobs=2),
    }


def predict(label, model, train, test, numeric=NUM):
    features = ColumnTransformer([
        ("numeric", StandardScaler() if label == "KNN" else "passthrough", numeric),
        ("crop", OneHotEncoder(handle_unknown="ignore", sparse_output=False), ["Item"]),
    ])
    pipe = make_pipeline(features, model)
    cols = list(numeric) + ["Item"]
    pipe.fit(train[cols], train[TARGET])
    return pipe.predict(test[cols])


def crop_mean(train, test):
    """Training crop mean; previously unseen crops use the training global mean."""
    by_crop = train.groupby("Item")[TARGET].mean()
    return test.Item.map(by_crop).fillna(train[TARGET].mean()).to_numpy()
