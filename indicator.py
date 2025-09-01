import pandas as pd

def compute_ema(candles: pd.DataFrame, period: int = 20) -> pd.Series:
    """
    Computes the Exponential Moving Average (EMA) on closing prices.

    :param candles: A pandas DataFrame containing at least a 'close' column.
    :param period: The EMA period (default is 20).
    :return: A pandas Series containing the EMA values.
    """
    return candles['close'].ewm(span=period, adjust=False).mean()
