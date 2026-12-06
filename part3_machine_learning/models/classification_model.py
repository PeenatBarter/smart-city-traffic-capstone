import pandas as pd
import logging

from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score, accuracy_score, precision_score, recall_score, f1_score

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logger.propagate = False
handler = logging.FileHandler('classification_model.log', encoding='utf-8')
handler.setFormatter(logging.Formatter('%(asctime)s : %(levelname)s - %(message)s'))
logger.addHandler(handler)


def prepare_data(df):
    X = df.drop(columns=[
        'date_time', 'holiday', 'traffic_volume',
        'congestion_category', 'high_risk', 'temp',
        'weather_description', 'is_holiday'
    ])
    y = df['high_risk']
    logger.info('Input features: %d rows, %d columns.', *X.shape)
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=1)
    logger.info('Training dataset: %d rows.', len(X_train))
    logger.info('Testing dataset: %d rows.', len(X_test))
    return X_train, X_test, y_train, y_test


def logistic_regression_model(X_train, X_test, y_train, y_test):
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    model = LogisticRegression(random_state=1 , penalty='l2' , solver= 'newton-cg')
    model.fit(X_train_scaled, y_train)
    logger.info('Logistic Regression training completed.')
    y_pred = model.predict(X_test_scaled)
    y_prob = model.predict_proba(X_test_scaled)[:, 1]
    results = {
        'Model': 'Logistic Regression',
        'Accuracy': accuracy_score(y_test, y_pred),
        'Precision': precision_score(y_test, y_pred),
        'Recall': recall_score(y_test, y_pred),
        'F1-score': f1_score(y_test, y_pred),
        'ROC AUC': roc_auc_score(y_test, y_prob)
    }
    logger.info('Logistic Regression evaluation completed.')
    return results


def random_forest_model(X_train, X_test, y_train, y_test):
    model = RandomForestClassifier(n_estimators=50, random_state=1)
    model.fit(X_train, y_train)
    logger.info('Random Forest Classifier training completed.')
    y_pred = model.predict(X_test)
    y_prob = model.predict_proba(X_test)[:, 1]
    results = {
        'Model': 'Random Forest Classifier',
        'Accuracy': accuracy_score(y_test, y_pred),
        'Precision': precision_score(y_test, y_pred),
        'Recall': recall_score(y_test, y_pred),
        'F1-score': f1_score(y_test, y_pred),
        'ROC AUC': roc_auc_score(y_test, y_prob)
    }
    logger.info('Random Forest Classifier evaluation completed.')
    return results


if __name__ == '__main__':
    try:
        df = pd.read_csv('engineered_traffic.csv')
        logger.info('Engineered dataset loaded: %d rows, %d columns.', *df.shape)
        X_train, X_test, y_train, y_test = prepare_data(df)
        lr_results = logistic_regression_model(X_train, X_test, y_train, y_test)
        rf_results = random_forest_model(X_train, X_test, y_train, y_test)
        results_df = pd.DataFrame([lr_results, rf_results])
        print('\nClassification Model Comparison')
        print(results_df.round(2).to_string(index=False))
        logger.info('Classification model comparison completed.')
    except Exception as e:
        logger.error('Classification model failed: %s', e, exc_info=True)
