# Smart City Traffic Analytics
# Author: Yeap Jiann Ynan
## 1. Project Overview

This capstone project analyses the Metro Interstate Traffic Volume dataset using Python. Its objective is to identify traffic patterns, investigate the relationship between weather and traffic volume, and provide a command-line application for querying processed traffic data.

The project consists of four main components: data pipeline construction, feature engineering, data visualisation and a mini traffic analytics application.

## 2. Project Structure

```text
smart-city-traffic-capstone/
├── README.md
├── Metro_Interstate_Traffic_Volume.csv
├── pipeline.py
├── feature_engineering.py
├── visualizations.py
├── cli_app.py
└── pipeline.log
```

An engineered CSV database, figures and log files are generated during execution. The scripts use relative paths, so run them from the project directory with the raw CSV in that directory.

## 3. Requirements

- Python 3.8 or later
- Pandas
- NumPy
- Matplotlib

## 4. How to Run the Project

Open a terminal or Command Prompt and navigate to the project directory.

```bash
git clone https://github.com/PeenatBarter/smart-city-traffic-capstone.git
cd smart-city-traffic-capstone
```

If the repository is already available locally, skip the clone command. Ensure the raw dataset and all four Python scripts are present.

### Task 1: Data Pipeline Construction

```bash
python pipeline.py
```

The pipeline loads the raw CSV, validates the expected columns, standardises categorical values, converts timestamps, removes invalid timestamps and duplicate rows, and identifies impossible temperature and rainfall readings. Invalid readings are replaced with missing values and imputed using the median for the corresponding calendar month across years, where a valid median exists.

The standalone pipeline cleans the data in memory. Its functions are reused by the feature engineering script.

### Task 2: Feature Engineering

```bash
python feature_engineering.py
```

This script imports and executes the data-cleaning functions, then creates:

- Time features: hour, day of week, weekend indicator and sine/cosine encoding of hour.
- Weather features: rain and snow indicators and one-hot encoded weather categories.
- Normalised features: temperature and cloud coverage using min-max scaling.
- Congestion target: numerical traffic categories.

The current script assigns congestion categories using low, medium and high of traffic volume
| Category | Definition |
| --- | --- |
| 0 — Low | volume < 4500 |
| 1 — Medium | 4500 <= volume <= 5500 |
| 2 — High | volume >= 5500 |

The processed dataset is saved as `engineered_traffic.csv`. Running this script also performs Task 1, so a separate pipeline run is optional.

### Task 3: Data Visualisation

```bash
python visualizations.py
```

The script reads the engineered dataset and saves three Matplotlib figures:

| Output file | Purpose |
| --- | --- |
| `traffic_by_hour.png` | Identify hourly traffic patterns and peak periods. |
| `weekday_weekend_traffic.png` | Compare hourly traffic on weekdays and weekends. |
| `temperature_vs_traffic.png` | Investigate the relationship between temperature and traffic volume. |

### Task 4: Mini Traffic Analytics Application

The command-line application reads `engineered_traffic.csv` and supports three queries.

Display the available commands:

```bash
python cli_app.py --help
```

Query traffic for a specific timestamp:

```bash
python cli_app.py traffic "2016-01-01 08:00:00"
```

The expected date format is `YYYY-MM-DD HH:MM:SS`. The application displays matching timestamps, traffic volumes and congestion categories, or a message if no records are found.

Identify high-traffic periods:

```bash
python cli_app.py high-traffic
```

This command displays all records with traffic volume above 5,500 vehicles per hour and the total number of matching records. This fixed query threshold is independent of the quartile-based target in the current feature engineering script.

Compare weekday and weekend traffic:

```bash
python cli_app.py compare
```

This command calculates and displays the average traffic volume for weekdays and weekends.

## 5. Logging Configuration

Each Python script uses a named logger created with `logging.getLogger(__name__)` rather than using the root logger directly. The default logging level is `INFO`. Log propagation is disabled, and a UTF-8 encoded `FileHandler` writes messages to a separate log file for each module. Logs are appended on subsequent runs.

The log message format is:

```python
'%(asctime)s - %(levelname)s - %(message)s'
```

Each entry contains a timestamp, logging level and descriptive message.

### Log File Locations

All information is recorded in the `pipeline.log` and written to the current working directory (the project directory when following the instructions above).

### Logging Levels

| Level | Meaning and use in this project |
| --- | --- |
| DEBUG | Detailed intermediate values for troubleshooting, such as min/max values and traffic categories. Suppressed at the default INFO level. |
| INFO | Normal execution events, such as successful data loading, completed processing steps, saved figures and CLI commands. |
| WARNING | Data-quality issues or modifications that do not stop execution, such as removed duplicates, invalid readings and median imputation. |
| ERROR | Failed operations, such as missing files, invalid schemas or incorrect command-line input. |

To enable intermediate debug messages in `feature_engineering.py`, change:

```python
logger.setLevel(logging.INFO)
```

to:

```python
logger.setLevel(logging.DEBUG)
```

### Error Handling

The pipeline, feature engineering and visualisation scripts log execution failures with `exc_info=True` to preserve diagnostic traceback information in their log files.

The CLI application logs clear error messages without raw tracebacks for handled input and query errors. Its customised argument parser also logs invalid commands and missing arguments.

To test invalid date handling:

```bash
python cli_app.py traffic "invalid-date"
```

Example log messages (timestamps omitted):

```text
INFO : Command: traffic, Arguments: {'command': 'traffic', 'date_time': 'invalid-date'}
ERROR : Command failed: time data 'invalid-date' does not match format '%Y-%m-%d %H:%M:%S'
```
