import logging
import numpy as np
import pandas as pd
from pipeline import load_data, validate_schema, clean_data

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)  # Change to logging.DEBUG to show intermediate values.
logger.propagate = False
handler = logging.FileHandler('pipeline.log', encoding='utf-8')
handler.setFormatter(logging.Formatter('%(asctime)s : %(levelname)s - %(message)s'))
logger.addHandler(handler)


def engineer_features(df):
    logger.info('Before feature engineering: %d rows, %d columns.', *df.shape)
    df = df.copy()                                            #optional: create a copy to avoid modifying the original DataFrame

    # Time features
    df['hour'] = df['date_time'].dt.hour
    df['day_of_week'] = df['date_time'].dt.dayofweek
    df['is_weekend'] = (df['day_of_week'] >= 5).astype(int)
    df['hour_sin'] = np.sin(2 * np.pi * df['hour'] / 24)     #create cyclical features for hour of the day
    df['hour_cos'] = np.cos(2 * np.pi * df['hour'] / 24)     #create cyclical features for hour of the day
    logger.info('Time features created.')

    # Weather features
    df['is_raining'] = (df['rain_1h'] > 0).astype(int)       #create binary indicator for rain
    df['is_snowing'] = (df['snow_1h'] > 0).astype(int)       #create binary indicator for snow
    df = pd.get_dummies(df, columns=['weather_main', 'weather_description'], dtype=int)   #one-hot encode weather categorical features
    logger.info('Weather indicators and one-hot encoded weather features created.')

    # Numerical features: min-max normalisation
    for column in ['temp', 'clouds_all']:
        minimum = df[column].min()
        maximum = df[column].max()
        logger.debug('%s: minimum=%s, maximum=%s', column, minimum, maximum)
        if maximum == minimum:
            df[column + '_scaled'] = 0.0                                                #Create a scaled feature with constant value if all values are the same
        else:
            df[column + '_scaled'] = (df[column] - minimum) / (maximum - minimum)       #Scale the feature to the range [0, 1] using min-max normalization
        logger.info('%s: scaled feature created.', column)

    # Traffic target: fixed threshold congestion categories.
    # 0 = Low (volume < 4500)
    # 1 = Medium (4500 <= volume <= 5500)
    # 2 = High (volume > 5500)
    volume = df['traffic_volume']
    df['congestion_category'] = np.select([volume < 4500, (volume >= 4500) & (volume <= 5500),
                                           volume > 5500],[0, 1, 2],default=np.nan)
    low = (df['congestion_category'] == 0).sum()
    medium = (df['congestion_category'] == 1).sum()
    high = (df['congestion_category'] == 2).sum()
    logger.debug('Traffic volume categories: Low=%s, Medium=%s, High=%s', low, medium, high)
    logger.info('Fixed threshold congestion target created.')
    logger.info('After feature engineering: %d rows, %d columns.', *df.shape)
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
