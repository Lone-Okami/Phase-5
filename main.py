import logging
from weather_loader import WeatherLoader
from weather_stat_calculator import WeatherStatCalculator
from weather_stat_reporter import WeatherStatReporter

# Setup for logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    filename="weather_app.log",
    filemode="a"
)

# Also log to the console
console = logging.StreamHandler()
console.setLevel(logging.INFO)
console.setFormatter(logging.Formatter("%(levelname)s - %(message)s"))
logging.getLogger().addHandler(console)

# Logger for this module
logger = logging.getLogger(__name__)


def main():
    file_name = "AustraliaWeatherData/Weather Training Data.csv"
    column = "MaxTemp"

    try:
        # Load CSV
        loader = WeatherLoader(file_name)
        df = loader.file_load()

        # Column Validation
        if column not in df.columns:
            logger.error(f"Column '{column}' not found in dataset")
            raise ValueError(f"Column '{column}' not found in dataset")

        # Stats
        calculator = WeatherStatCalculator(df[column])
        reporter = WeatherStatReporter(column, calculator)
        reporter.report()

        logger.info("Report successfully generated")


        print("\nFirst 5 values from generator:")
        gen = calculator.row_generator()
        for _ in range(5):
            print(next(gen))

    except Exception as e:
        logger.exception("An error occurred")
        print(f"An error occurred: {e}")


if __name__ == "__main__":
    main()
