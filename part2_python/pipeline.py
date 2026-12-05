import pandas as pd
import logging

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logger.propagate = False
handler = logging.FileHandler('pipeline.log', encoding='utf-8')
handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
logger.addHandler(handler)

# Load the CSV file into a DataFrame, handling potential errors
def load_data(file_path):
    try:
        df = pd.read_csv(file_path, keep_default_na=False)
        logger.info('CSV loaded successfully.')
        return df
    except (OSError, UnicodeError, pd.errors.ParserError,
            pd.errors.EmptyDataError) as e:
        logger.error('Error occurred while loading CSV: %s', e)
        raise

# Validate the DataFrame schema
def validate_schema(df):
    created_columns = ['holiday', 'temp', 'rain_1h', 'snow_1h',
                        'clouds_all', 'weather_main', 'weather_description',
                        'date_time', 'traffic_volume']
    for column in created_columns:
        if column not in df.columns:
            raise ValueError(f'Missing column: {column}')
    logger.info('Schema validation successful.')

# Clean Dataframe
def clean_data(df):
    for column in ['holiday', 'weather_main', 'weather_description']:  # selecting categorical columns to standardise
        cleaned = df[column].str.strip().str.lower()                   # remove spaces and convert to lowercase
        affected = (df[column] != cleaned).sum()
        df[column] = cleaned                                           # replace the original column with the cleaned version
        if affected:
            logger.warning('%s: %d rows modified to standardise categorical values.', column, affected)
        else:
            logger.info('%s: no categorical changes required (0 rows).', column)

    # Convert date_time column to datetime format, handling invalid formats
    df['date_time'] = pd.to_datetime(df['date_time'],
                                    format='%Y-%m-%d %H:%M:%S', errors='coerce')  #coerce invalid formats to NaT
    logger.warning('date_time: %d rows converted to datetime format.', len(df))
    invalid_dates = df['date_time'].isna().sum()                                  #count invalid timestamps
    df = df.dropna(subset=['date_time'])                                          #drop rows with invalid timestamps
    if invalid_dates:
        logger.warning('%d rows dropped due to invalid timestamps.', invalid_dates)
    else:
        logger.info('Timestamp validation: no invalid timestamps (0 rows dropped).')

    #Drop duplicate rows and log the number of duplicates dropped
    duplicates = df.duplicated().sum()                                                 #count duplicate rows             
    df = df.drop_duplicates()                                                          #drop duplicate rows
    if duplicates:
        logger.warning('%d rows dropped because they were duplicates.', duplicates)
    else:
        logger.info('Duplicate check: 0 rows dropped.')

    # Remove invalid readings and outliers
    invalid_temp = df['temp'] <= 0                                         #remove invalid temperature readings at or below 0 Kelvin
    invalid_rain = df['rain_1h'] > 9000                                    #remove invalid rainfall readings more than 9000 mm
    for column, invalid, reason in [
        ('temp', invalid_temp, 'temperature at or below 0 Kelvin'),
        ('rain_1h', invalid_rain, 'rainfall beyond 9000 mm')]:
        affected = invalid.sum()
        df.loc[invalid, column] = float('nan')
        if affected:
            logger.warning('%s: %d rows set to NaN due to %s.', column, affected, reason)
        else:
            logger.info('%s: 0 invalid readings detected.', column)

    # Impute missing values in temp and rain_1h with monthly median
    months = df['date_time'].dt.month                                   
    for column in ['temp', 'rain_1h']:
        for month in range(1, 13):
            month_mask = months == month
            missing_mask = month_mask & df[column].isna()
            if missing_mask.any():
                monthly_median = df.loc[month_mask, column].median()
                if pd.isna(monthly_median):
                    logger.warning('%s, month %d: %d rows remain missing because no valid median is available.',
                                   column, month, missing_mask.sum())
                    continue
                df.loc[missing_mask, column] = monthly_median
                logger.warning('%s, month %d: %d rows imputed with median %s to replace missing or invalid readings.',
                               column, month, missing_mask.sum(), monthly_median)
        logger.info('%s: monthly median imputation step completed.', column)
    return df

# Main execution block
if __name__ == "__main__":
    try:
        logger.info("Pipeline started.")
        df = load_data(
            "Metro_Interstate_Traffic_Volume.csv")
        validate_schema(df)
        df = clean_data(df)
        logger.info("Pipeline completed successfully.")
    except Exception as e:
        logger.error(
            f"Pipeline failed: {e}",
            exc_info=True
        )