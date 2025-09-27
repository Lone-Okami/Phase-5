# Weather Data Analysis Project Phase 4 (Generators, Iterators, error handling, and logger Refactor)

This project is a Python script that loads a weather dataset from a CSV file, retrieves and displays some descriptive stats.

## New additions

- Iterator: WeatherStatCalculator is iterable using a separate iterator class (WeatherStatIterator).
- Generator: row_generator() yields one value at a time from the selected column.
- Robust error and file handling: checks file existence/extension and handles empty/bad CSVs and bad column types/values.
- Logging: simple logger setup in main.py writes to console and weather_app.log.

## Installation

This project requires the pandas module and the pytest module. Use the package manager pip to install it.

```bash
pip install pandas
pip install pytest

```
You will also need to download a Weather dataset of your choice on a website like kaggle.com
## Usage

There are 5 files in this project:

-weather_loader.py (class to load CSV data)
-weather_stat_calculator.py (class to calculate statistics with generator and iterator implementation)
-weather_stat_reporter.py (class to print results)
-main.py (driver script that sets up logging and ties everything together)
-weather_test.py


weather_loader.py
```python
import pandas as pd
import os
import logging

logger = logging.getLogger(__name__)

# doctest inside the docstring
class WeatherLoader:
    """ Loads weather data CSV file.

        Example:
        >>> import pandas as pd
        >>> import tempfile
        >>> from weather_loader import WeatherLoader
        >>> tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".csv")
        >>> _ = tmp.write(b"Temp\\n25\\n30\\n")
        >>> tmp.close()
        >>> df = WeatherLoader(tmp.name).file_load()
        >>> int(df['Temp'].mean())
        27
        """

    def __init__(self, file_name):
        self.file_name = file_name

    def file_load(self):
        logger.info(f"Attempting to load file: {self.file_name}")

        if not os.path.exists(self.file_name):
            logger.error(f"File not found: {self.file_name}")
            raise FileNotFoundError(f"File not found: {self.file_name}")

        if not self.file_name.endswith(".csv"):
            logger.error("File must be a CSV file")
            raise ValueError("File must be a CSV file")

        try:
            df = pd.read_csv(self.file_name)
            logger.info(f"Successfully loaded file: {self.file_name}")
            return df
        except pd.errors.EmptyDataError:
            logger.error("The CSV file is empty")
            raise ValueError("The CSV file is empty")
        except pd.errors.ParserError:
            logger.error("The CSV file is not formatted correctly")
            raise ValueError("The CSV file is not formatted correctly")
        except PermissionError:
            logger.error("Permission denied while reading the file")
            raise PermissionError("Permission denied while reading the file")


```

weather_stat_calculator.py
```python
import pandas as pd
import logging

logger = logging.getLogger(__name__)

# doctest inside the docstring
class WeatherStatCalculator:
    """ Calculates stats using pandas module.

    Example:
    >>> import pandas as pd
    >>> from weather_stat_calculator import WeatherStatCalculator
    >>> s = pd.Series([1, 2, 3])
    >>> calc = WeatherStatCalculator(s)
    >>> calc.mean()
    2.0
    """

    def __init__(self, series):
        if series is None or series.dropna().empty:
            logger.error("No valid data provided for calculation")
            raise ValueError("No valid data provided for calculation")

        if not pd.api.types.is_numeric_dtype(series):
            logger.error("Series must contain numeric data")
            raise TypeError("Series must contain numeric data")

        self.series = series.dropna()
        logger.info("WeatherStatCalculator initialized successfully")

    # Methods
    def mean(self):
        return self.series.mean()

    def median(self):
        return self.series.median()

    def mode(self):
        return self.series.mode()

    def std_dev(self):
        return self.series.std()

    def data_range(self):
        return self.series.max() - self.series.min()

    # Iterator
    def __iter__(self):
        return WeatherStatIterator(self)

    # Generator
    def row_generator(self):
        for value in self.series:
            yield value


class WeatherStatIterator:
    """ WeatherStatCalculator Iterator """

    def __init__(self, calculator):
        self.stats = [
            ("mean", calculator.mean()),
            ("median", calculator.median()),
            ("mode", calculator.mode().tolist()),
            ("range", calculator.data_range()),
            ("std_dev", calculator.std_dev())
        ]
        self._index = 0
        logger.info("WeatherStatIterator created")

    def __iter__(self):  # <-- add this
        return self

    def __next__(self):
        if self._index >= len(self.stats):
            raise StopIteration
        value = self.stats[self._index]
        self._index += 1
        return value


```

weather_stat_reporter.py
```python
import logging
logger = logging.getLogger(__name__)

# doctest inside the docstring
class WeatherStatReporter:
    """ Prints stats.

    Example:
    >>> import pandas as pd
    >>> from weather_stat_calculator import WeatherStatCalculator
    >>> from weather_stat_reporter import WeatherStatReporter
    >>> s = pd.Series([1, 2, 3])
    >>> calc = WeatherStatCalculator(s)
    >>> rep = WeatherStatReporter("Temp", calc)
    >>> isinstance(rep, WeatherStatReporter)
    True
    """

    def __init__(self, column_name, calculator):
        self.column_name = column_name
        self.calculator = calculator

    def report(self):
        print("Column:", self.column_name)

        try:
            for stat_name, value in self.calculator:
                print(stat_name.capitalize(), value)
        except Exception as e:
            logger.exception("Error while generating report")
            print(f"Error generating report: {e}")





```

main.py
```python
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

```

weather_stat_reporter.py
```python
import pandas as pd
import pytest
from weather_loader import WeatherLoader
from weather_stat_calculator import WeatherStatCalculator
from weather_stat_reporter import WeatherStatReporter

# LOADER TESTS

# check that a normal csv is loaded into a DataFrame
def test_load_csv_ok(tmp_path):
    p = tmp_path / "ok.csv"
    p.write_text("MaxTemp,MinTemp\n10,2\n11,3\n", encoding="utf-8")
    df = WeatherLoader(str(p)).file_load()
    assert list(df.columns) == ["MaxTemp", "MinTemp"]
    assert len(df) == 2

# makes sure missing file raises the FileNotFoundError
def test_file_missing(tmp_path):
    missing = tmp_path / "nope.csv"
    with pytest.raises(FileNotFoundError):
        WeatherLoader(str(missing)).file_load()

# makes sure non-csv files are rejected
def test_wrong_type(tmp_path):
    p = tmp_path / "data.txt"
    p.write_text("a,b\n1,2\n", encoding="utf-8")
    with pytest.raises(ValueError):
        WeatherLoader(str(p)).file_load()

# makes sure empty csv files raise ValueError
def test_empty_csv(tmp_path):
    p = tmp_path / "empty.csv"
    p.write_text("", encoding="utf-8")
    with pytest.raises(ValueError):
        WeatherLoader(str(p)).file_load()

# check that a poorly formatted csv triggers  parse error
def test_bad_csv(tmp_path):
    p = tmp_path / "bad.csv"
    p.write_text('a,b\n1,"2\n3,4\n', encoding="utf-8")
    with pytest.raises(ValueError):
        WeatherLoader(str(p)).file_load()

# CALCULATOR TESTS

# raises ValueError if series is None
def test_none_series():
    with pytest.raises(ValueError):
        WeatherStatCalculator(None)

# raises TypeError if series is non numeric value
def test_non_numeric_series():
    with pytest.raises(TypeError):
        WeatherStatCalculator(pd.Series(["a", "b"]))

# ensures that NaN/missing values are dropped
def test_nan_handling():
    s = pd.Series([1.0, None, 2.0, 3.0])
    calc = WeatherStatCalculator(s)
    assert list(calc.series) == [1.0, 2.0, 3.0]
    assert calc.mean() == pytest.approx(2.0)
    assert calc.median() == 2.0
    assert calc.data_range() == 2.0

# tests the mode and std_dev functions
def test_mode_std():
    s = pd.Series([1, 2, 2, 4])
    calc = WeatherStatCalculator(s)
    assert 2 in calc.mode().tolist()
    assert calc.std_dev() == pytest.approx(pd.Series([1, 2, 2, 4]).std())

# tests that iterator returns the expected keys
def test_iter_keys():
    s = pd.Series([1, 2, 2, 4])
    calc = WeatherStatCalculator(s)
    items = list(iter(calc))
    keys = {k for (k, _v) in items}
    assert {"mean", "median", "mode", "range", "std_dev"}.issubset(keys)

# test that generator yields the values in order
def test_gen_values():
    s = pd.Series([10, 20, 30])
    calc = WeatherStatCalculator(s)
    assert list(calc.row_generator()) == [10, 20, 30]

# REPORTER TESTS

# checks that reporter prints column name and stats
def test_report_output(capsys):
    s = pd.Series([1, 2, 2, 4])
    calc = WeatherStatCalculator(s)
    rep = WeatherStatReporter("MaxTemp", calc)
    rep.report()
    out = capsys.readouterr().out
    assert "Column: MaxTemp" in out
    assert "Mean" in out  # light check

# makes sure reporter handles errors iterator errors
def test_report_error(capsys):
    class BadCalc:
        def __iter__(self):
            raise RuntimeError("error")
    WeatherStatReporter("Any", BadCalc()).report()
    out = capsys.readouterr().out
    assert "Error generating report:" in out

```
## Sample Output

```
C:\Users\youss\Desktop\PycharmProjects\CS3270_Fall2025_Module4\.venv\Scripts\python.exe C:\Users\youss\Desktop\PycharmProjects\CS3270_Fall2025_Module4\main.py 
INFO - Attempting to load file: AustraliaWeatherData/Weather Training Data.csv
INFO - Successfully loaded file: AustraliaWeatherData/Weather Training Data.csv
INFO - WeatherStatCalculator initialized successfully
INFO - WeatherStatIterator created
INFO - Report generated successfully
Column: MaxTemp
Mean 23.21851318413472
Median 22.6
Mode [20.0]
Range 52.2
Std_dev 7.115072398372777

First 5 values from generator:
22.9
25.1
32.3
29.7
26.7

Process finished with exit code 0

```

## Tests

I wrote automated tests using pytest (with doctests in the class docstrings). These cover both normal cases and error cases:

 - WeatherLoader tests → check that valid CSV files load, and errors are raised for missing, empty, wrong type, or badly formatted files.

 - WeatherStatCalculator tests → verify mean/median/mode/std_dev, make sure NaN values are dropped, and confirm that both the iterator and generator work correctly.

 - WeatherStatReporter tests → check that the reporter prints expected output and also handles errors from a bad calculator.

To run all tests with doctests:

```bash

python -m pytest --doctest-modules -q

```

## OOP Design + Iterator and Generator implementation

WeatherLoader handles reading the CSV file.
WeatherStatCalculator computes descriptive statistics (iterator + generator in this module)
WeatherStatReporter prints the results from the iterator.
main.py (driver script) sets up the logger and coordinates the three classes by tying everything together. 

This application uses the OOP design from Phase 3 and supplements it with an iterator, generator, and logger. This makes the code cleaner and easier to modify.

## Contributing

Contributions Welcome

## License

[MIT](https://choosealicense.com/licenses/mit/)