import argparse
import logging
from datetime import datetime
import pandas as pd

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logger.propagate = False
handler = logging.FileHandler('pipeline.log', encoding='utf-8')
handler.setFormatter(logging.Formatter(
    '%(asctime)s : %(levelname)s - %(message)s'
))
logger.addHandler(handler)


class TrafficParser(argparse.ArgumentParser):
    def error(self, message):
        logger.error('Invalid command or arguments: %s', message)
        super().error(message)


def guide():
    print("Welcome to the Mini Traffic Analytics Application!")
    print("Available commands:")
    print("  traffic <date_time>     - Query a specific timestamp")
    print("       Follow date format: YYYY-MM-DD HH:MM:SS")
    print("  high-traffic            - Identify high-traffic periods")
    print("  medium-traffic          - Identify medium-traffic periods")
    print("  low-traffic             - Identify low-traffic periods")
    print("  compare                 - Compare weekday and weekend traffic")
    print()


def main():
    guide()
    # Set up argument parser and subcommands
    parser = TrafficParser(description='Mini Traffic Analytics Application')
    commands = parser.add_subparsers(dest='command', required=True)
    traffic = commands.add_parser('traffic', help='Query a specific timestamp')
    traffic.add_argument('date_time', help='YYYY-MM-DD HH:MM:SS')
    commands.add_parser('high-traffic', help='Identify high-traffic periods')
    commands.add_parser('medium-traffic', help='Identify medium-traffic periods')
    commands.add_parser('low-traffic', help='Identify low-traffic periods')
    commands.add_parser('compare', help='Compare weekday and weekend traffic')
    args = parser.parse_args()

    logger.info('Command: %s, Arguments: %s', args.command, vars(args))

    # execute the command based on user input
    try:
        if args.command == 'traffic':
            timestamp = datetime.strptime(args.date_time, '%Y-%m-%d %H:%M:%S')          #parse the input date-time string into a datetime object
            if timestamp.strftime('%Y-%m-%d %H:%M:%S') != args.date_time:               #cross-check if the output of strftime matches the input string to ensure correct format
                raise ValueError('Date-time format must use YYYY-MM-DD HH:MM:SS.')

        df = pd.read_csv('engineered_traffic.csv', parse_dates=['date_time'])

        if args.command == 'traffic':
            result = df.loc[df['date_time'] == timestamp,
                            ['date_time', 'traffic_volume', 'congestion_category']]
            if result.empty:
                print('No traffic records found for this timestamp.')
            else:
                print(result.to_string(index=False))

        elif args.command == 'high-traffic':
            result = df.loc[df['traffic_volume'] > 5500,
                            ['date_time', 'traffic_volume']]
            print(result.to_string(index=False))
            print(f'Total high-traffic records: {len(result)}')

        elif args.command == 'medium-traffic':
            result = df.loc[(df['traffic_volume'] >= 4500) & (df['traffic_volume'] <= 5500),
                            ['date_time', 'traffic_volume']]
            print(result.to_string(index=False))
            print(f'Total medium-traffic records: {len(result)}')

        elif args.command == 'low-traffic':
            result = df.loc[df['traffic_volume'] < 4500,
                            ['date_time', 'traffic_volume']]
            print(result.to_string(index=False))
            print(f'Total low-traffic records: {len(result)}')

        elif args.command == 'compare':
            averages = df.groupby('is_weekend')['traffic_volume'].mean()
            averages = averages.rename(index={0: 'Weekday', 1: 'Weekend'})
            print(averages.round(2).to_string())

    except (ValueError, OSError, KeyError, pd.errors.ParserError) as e:
        logger.error('Command failed: %s', e)
        print(f'Error: {e}')
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
