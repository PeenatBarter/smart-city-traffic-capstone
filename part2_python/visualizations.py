import logging
import pandas as pd
import matplotlib.pyplot as plt

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logger.propagate = False
handler = logging.FileHandler('pipeline.log', encoding='utf-8')
handler.setFormatter(logging.Formatter(
    '%(asctime)s : %(levelname)s - %(message)s'
))
logger.addHandler(handler)


def visualize_traffic(df):
    # 1. Average traffic demand by hour
    hourly = df.groupby('hour')['traffic_volume'].mean()
    plt.figure(figsize=(10, 5))
    plt.plot(hourly.index, hourly.values, marker='o')
    plt.title('Average Traffic Volume by Hour')
    plt.xlabel('Hour of day')
    plt.ylabel('Average vehicles per hour')
    plt.xticks(range(24))
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig('traffic_by_hour.png', dpi=200)
    logger.info('Figure saved: %s', 'traffic_by_hour.png')
    plt.close()
    # Interpretation: Traffic peaks at 16:00 and is lowest at 03:00.

    # 2. Weekday vs. weekend average traffic
    plt.figure(figsize=(10, 5))
    for weekend, label in [(0, 'Weekday'), (1, 'Weekend')]:
        hourly = df[df['is_weekend'] == weekend].groupby('hour')['traffic_volume'].mean()
        plt.plot(hourly.index, hourly.values, marker='o', label=label)
    plt.title('Weekday vs. Weekend Average Traffic')
    plt.xlabel('Hour of day')
    plt.ylabel('Average vehicles per hour')
    plt.xticks(range(24))
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig('weekday_weekend_average_traffic.png', dpi=200)
    logger.info('Figure saved: %s', 'weekday_weekend_average_traffic.png')
    plt.close()
    # Interpretation: Weekdays have higher average traffic and stronger rush-hour peaks.

    # 3. Temperature vs. traffic volume
    plt.figure(figsize=(10, 5))
    plt.scatter(df['temp'] - 273.15, df['traffic_volume'], alpha=0.15, s=7)
    plt.title('Temperature vs. Traffic Volume')
    plt.xlabel('Temperature (°C)')
    plt.ylabel('Vehicles per hour')
    plt.tight_layout()
    plt.savefig('temperature_vs_traffic.png', dpi=200)
    logger.info('Figure saved: %s', 'temperature_vs_traffic.png')
    plt.close()
    # Interpretation: Traffic varies widely at similar temperatures;
    # the linear relationship is weak and positive (correlation about 0.13).


if __name__ == '__main__':
    try:
        df = pd.read_csv('engineered_traffic.csv')
        visualize_traffic(df)
    except Exception as e:
        logger.error('Visualisation failed: %s', e, exc_info=True)
