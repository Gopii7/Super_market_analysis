"""Time-series sales forecasting module with train/test validation (MAE & RMSE)."""

from typing import Any, Dict

import numpy as np
import pandas as pd


def _build_design_matrix(dates: pd.Series, origin_date: pd.Timestamp) -> np.ndarray:
    """Build feature matrix: intercept + linear day trend + day-of-week one-hot (6 cols)."""
    day_idx = (pd.to_datetime(dates) - origin_date).dt.days.to_numpy(dtype=float)
    dow = pd.to_datetime(dates).dt.dayofweek.to_numpy()
    cols = [np.ones(len(day_idx)), day_idx]
    for d in range(1, 7):
        cols.append((dow == d).astype(float))
    return np.column_stack(cols)


def evaluate_and_forecast(
    daily_df: pd.DataFrame,
    forecast_days: int = 30,
    test_days: int = 30,
) -> Dict[str, Any]:
    """Perform chronological train/test split, evaluate MAE/RMSE, and forecast future sales.

    Compares a Seasonal Trend OLS model (linear trend + day-of-week effects) against
    a 7-day moving average baseline on the held-out test window.
    """
    if daily_df.empty or len(daily_df) < max(21, test_days + 14):
        return {
            "sufficient_data": False,
            "message": "Need at least 44 daily observations for a reliable train/test split and forecast.",
        }

    df = daily_df[["date", "revenue"]].sort_values("date").reset_index(drop=True)
    df["date"] = pd.to_datetime(df["date"])

    train_df = df.iloc[:-test_days].copy()
    test_df = df.iloc[-test_days:].copy()

    origin = train_df["date"].min()
    X_train = _build_design_matrix(train_df["date"], origin)
    y_train = train_df["revenue"].to_numpy(dtype=float)

    X_test = _build_design_matrix(test_df["date"], origin)
    y_test = test_df["revenue"].to_numpy(dtype=float)

    # Model 1: Trend + Day-of-Week OLS
    beta, _, _, _ = np.linalg.lstsq(X_train, y_train, rcond=None)
    pred_ols = np.maximum(X_test @ beta, 0.0)

    # Model 2: 7-Day Trailing Mean Baseline (from end of train set)
    baseline_val = float(train_df["revenue"].tail(7).mean())
    pred_base = np.full(len(y_test), baseline_val)

    mae_ols = float(np.mean(np.abs(y_test - pred_ols)))
    rmse_ols = float(np.sqrt(np.mean((y_test - pred_ols) ** 2)))
    mape_ols = float(np.mean(np.abs((y_test - pred_ols) / np.maximum(y_test, 1.0))) * 100.0)

    mae_base = float(np.mean(np.abs(y_test - pred_base)))
    rmse_base = float(np.sqrt(np.mean((y_test - pred_base) ** 2)))

    test_eval_df = test_df.copy()
    test_eval_df["predicted_ols"] = pred_ols
    test_eval_df["predicted_baseline"] = pred_base

    # Refit OLS on full historical window for forward forecast
    X_full = _build_design_matrix(df["date"], origin)
    y_full = df["revenue"].to_numpy(dtype=float)
    beta_full, _, _, _ = np.linalg.lstsq(X_full, y_full, rcond=None)

    last_date = df["date"].max()
    future_dates = pd.date_range(last_date + pd.Timedelta(days=1), periods=forecast_days, freq="D")
    X_future = _build_design_matrix(pd.Series(future_dates), origin)
    y_future = np.maximum(X_future @ beta_full, 0.0)

    # Approximate 95% prediction interval using test residual std
    resid_std = float(np.std(y_test - pred_ols))
    forecast_df = pd.DataFrame(
        {
            "date": future_dates,
            "forecast_revenue": np.round(y_future, 2),
            "lower_ci": np.round(np.maximum(y_future - 1.96 * resid_std, 0.0), 2),
            "upper_ci": np.round(y_future + 1.96 * resid_std, 2),
        }
    )

    return {
        "sufficient_data": True,
        "train_size": len(train_df),
        "test_size": len(test_df),
        "mae_ols": mae_ols,
        "rmse_ols": rmse_ols,
        "mape_ols": mape_ols,
        "mae_baseline": mae_base,
        "rmse_baseline": rmse_base,
        "historical_df": df,
        "test_eval_df": test_eval_df,
        "forecast_df": forecast_df,
    }
