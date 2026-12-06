import pandas as pd
import logging

from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logger.propagate = False
handler = logging.FileHandler('regression_model.log', encoding='utf-8')
handler.setFormatter(logging.Formatter('%(asctime)s : %(levelname)s - %(message)s'))
logger.addHandler(handler)


def prepare_data(df):
    X = df.drop(columns=[
        'date_time', 'holiday', 'traffic_volume',
        'congestion_category', 'high_risk', 'weather_description',
        'rain_1h', 'snow_1h'
    ])
    y = df['traffic_volume']
    logger.info('Input features: %d rows, %d columns.', *X.shape)

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=1)
    logger.info('Training dataset: %d rows.', len(X_train))
    logger.info('Testing dataset: %d rows.', len(X_test))
    return X_train, X_test, y_train, y_test


def linear_regression_model(X_train, X_test, y_train, y_test):
    model = LinearRegression()
    model.fit(X_train, y_train)
    logger.info('Linear Regression training completed.')
    y_pred = model.predict(X_test)
    results = {
        'Model': 'Linear Regression',
        'MAE': mean_absolute_error(y_test, y_pred),
        'R-squared': r2_score(y_test, y_pred)
    }
    logger.info('Linear Regression evaluation completed.')
    return results


def random_forest_model(X_train, X_test, y_train, y_test):
    model = RandomForestRegressor(n_estimators=100, random_state=1)
    model.fit(X_train, y_train)
    logger.info('Random Forest Regressor training completed.')
    y_pred = model.predict(X_test)
    results = {
        'Model': 'Random Forest Regressor',
        'MAE': mean_absolute_error(y_test, y_pred),
        'R-squared': r2_score(y_test, y_pred)
    }
    logger.info('Random Forest Regressor evaluation completed.')
    return results


if __name__ == '__main__':
    try:
        df = pd.read_csv('engineered_traffic.csv')
        logger.info('Engineered dataset loaded: %d rows, %d columns.', *df.shape)
        X_train, X_test, y_train, y_test = prepare_data(df)
        lr_results = linear_regression_model(X_train, X_test, y_train, y_test)
        rf_results = random_forest_model(X_train, X_test, y_train, y_test)
        results_df = pd.DataFrame([lr_results, rf_results])
        print('\nRegression Model Comparison')
        print(results_df.round(2).to_string(index=False))
        logger.info('Regression model comparison completed.')
    except Exception as e:
        logger.error('Regression model failed: %s', e, exc_info=True)
