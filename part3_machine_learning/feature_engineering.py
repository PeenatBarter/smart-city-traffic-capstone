import pandas as pd
import numpy as np
import logging
from pipeline import load_data, validate_schema, clean_data

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logger.propagate = False
handler = logging.FileHandler('feature_engineering.log', encoding='utf-8')
handler.setFormatter(logging.Formatter(
    '%(asctime)s : %(levelname)s - %(message)s'
))
logger.addHandler(handler)


def engineer_features(df):
    logger.info('Before feature engineering: %d rows, %d columns.', *df.shape)
    df = df.copy()

    # Congestion category (data-driven quartiles of traffic_volume)
    q1, q2, q3 = df["traffic_volume"].quantile([0.25, 0.5, 0.75]).values

    def bucket(v):
        if v <= q1:
            return "Low"
        if v <= q2:
            return "Medium"
        if v <= q3:
            return "High"
        return "Severe"
    df["congestion_category"] = df["traffic_volume"].apply(bucket)
    logger.debug('Congestion thresholds: Q1=%s, Q2=%s, Q3=%s', q1, q2, q3)
    logger.info('Congestion category created.')

    # Proxy accident-risk label
    # High risk = severe/low-visibility weather conditions occurring
    # together with High/Severe congestion.
    high_congestion = df["congestion_category"].isin(["High", "Severe"])
    severe_weather = ["thunderstorm", "drizzle", "squall"]
    is_low_visibility = ["fog", "haze", "mist", "smoke"]
    risky_weather = df["weather_main"].isin(severe_weather + is_low_visibility)
    df["high_risk"] = (high_congestion & risky_weather).astype(int)
    logger.info('Proxy accident-risk label created.')

    # Time features
    df['hour'] = df['date_time'].dt.hour
    df['day_of_week'] = df['date_time'].dt.dayofweek
    df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
    df['hour_sin'] = np.sin(2 * np.pi * df['hour'] / 24)     #create cyclical features for hour of the day
    df['hour_cos'] = np.cos(2 * np.pi * df['hour'] / 24)     #create cyclical features for hour of the day
    df['day_of_week_sin'] = np.sin(2 * np.pi * df['day_of_week'] / 7)  #create cyclical features for day of the week
    df['day_of_week_cos'] = np.cos(2 * np.pi * df['day_of_week'] / 7)  #create cyclical features for day of the week
    logger.info('Time features created.')

    # Weather features
    df['is_raining'] = (df['rain_1h'] > 0).astype(int)       #create binary indicator for rain
    df['is_snowing'] = (df['snow_1h'] > 0).astype(int)       #create binary indicator for snow
    df = pd.get_dummies(df, columns=['weather_main'], dtype=int)   #one-hot encode weather categorical features
    logger.info('Weather indicators and one-hot encoded weather features created.')

    # Holiday features
    df['is_holiday'] = (df['holiday'] != 'none').astype(int)  #create binary indicator for holidays
    logger.info('Holiday indicator created.')
    return df

if __name__ == '__main__':
    try:
        df = load_data('Metro_Interstate_Traffic_Volume.csv')
        validate_schema(df)
        df = clean_data(df)
        df = engineer_features(df)
        df.to_csv('engineered_traffic.csv', index=False)
        logger.info('Engineered dataset saved successfully.')
    except Exception as e:
        logger.error('Feature engineering failed: %s', e, exc_info=True)
