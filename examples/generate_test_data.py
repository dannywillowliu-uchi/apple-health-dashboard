#!/usr/bin/env python3
"""
Generate synthetic test data for the Apple Health Analyzer
This creates realistic sample data for testing purposes.
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
from pathlib import Path

np.random.seed(42)

def generate_realistic_test_data():
    """Generate 6 months of realistic health data"""

    # Date range: 6 months of data
    start_date = datetime(2024, 1, 1)
    end_date = datetime(2024, 6, 30)
    dates = pd.date_range(start_date, end_date, freq='D')

    data = {}

    # Heart Rate Variability (HRV) - realistic patterns
    print("Generating HRV data...")
    hrv_base = 45  # Base HRV
    hrv_trend = np.linspace(0, 10, len(dates))  # Gradual improvement
    hrv_weekly = 5 * np.sin(2 * np.pi * np.arange(len(dates)) / 7)  # Weekly pattern
    hrv_noise = np.random.normal(0, 8, len(dates))
    hrv_values = hrv_base + hrv_trend + hrv_weekly + hrv_noise
    hrv_values = np.clip(hrv_values, 20, 80)  # Realistic bounds

    # Add some anomalies (stress events)
    stress_days = [30, 45, 120, 150]  # Simulate stress events
    for day in stress_days:
        if day < len(hrv_values):
            hrv_values[day:day+3] *= 0.7  # Lower HRV during stress

    data['heart_rate_variability'] = pd.DataFrame({
        'value': hrv_values
    }, index=dates)

    # Resting Heart Rate - inversely correlated with HRV
    print("Generating RHR data...")
    rhr_base = 65
    rhr_values = rhr_base - (hrv_values - hrv_base) * 0.3 + np.random.normal(0, 3, len(dates))
    rhr_values = np.clip(rhr_values, 50, 85)

    data['resting_heart_rate'] = pd.DataFrame({
        'value': rhr_values
    }, index=dates)

    # VO2 Max - gradual improvement with exercise
    print("Generating VO2 Max data...")
    vo2_dates = dates[::7]  # Weekly measurements
    vo2_base = 42
    vo2_trend = np.linspace(0, 6, len(vo2_dates))  # Fitness improvement
    vo2_values = vo2_base + vo2_trend + np.random.normal(0, 2, len(vo2_dates))
    vo2_values = np.clip(vo2_values, 35, 55)

    data['vo2_max'] = pd.DataFrame({
        'value': vo2_values
    }, index=vo2_dates)

    # Exercise Time - realistic weekly patterns
    print("Generating Exercise data...")
    exercise_values = []
    for i, date in enumerate(dates):
        if date.weekday() < 5:  # Weekdays
            base_exercise = 30 if np.random.random() > 0.3 else 0
        else:  # Weekends
            base_exercise = 60 if np.random.random() > 0.2 else 0

        # Add seasonal variation
        seasonal = 15 * np.sin(2 * np.pi * i / 365.25)
        exercise_values.append(max(0, base_exercise + seasonal + np.random.normal(0, 10)))

    data['exercise_time'] = pd.DataFrame({
        'value': exercise_values
    }, index=dates)

    # Steps - realistic daily patterns
    print("Generating Steps data...")
    steps_base = 8000
    steps_values = []
    for i, date in enumerate(dates):
        if date.weekday() < 5:  # Weekdays
            daily_steps = steps_base + np.random.normal(0, 2000)
        else:  # Weekends
            daily_steps = steps_base * 0.8 + np.random.normal(0, 3000)

        # Exercise days have more steps
        if exercise_values[i] > 30:
            daily_steps += 3000

        steps_values.append(max(1000, daily_steps))

    data['steps'] = pd.DataFrame({
        'value': steps_values
    }, index=dates)

    # Sleep Analysis - realistic sleep patterns
    print("Generating Sleep data...")
    sleep_base = 7.5  # 7.5 hours base
    sleep_values = []
    for i, date in enumerate(dates):
        if date.weekday() == 5 or date.weekday() == 6:  # Weekends
            sleep_time = sleep_base + 0.5 + np.random.normal(0, 0.8)
        else:  # Weekdays
            sleep_time = sleep_base + np.random.normal(0, 0.6)

        # Stress affects sleep
        if i in stress_days:
            sleep_time -= 1.5

        sleep_values.append(max(4, min(10, sleep_time)))

    data['sleep_analysis'] = pd.DataFrame({
        'value': sleep_values
    }, index=dates)

    # Blood Oxygen - mostly stable with occasional variations
    print("Generating Blood Oxygen data...")
    spo2_dates = dates[::3]  # Every 3 days
    spo2_base = 97
    spo2_values = spo2_base + np.random.normal(0, 1.5, len(spo2_dates))
    spo2_values = np.clip(spo2_values, 92, 100)

    data['blood_oxygen'] = pd.DataFrame({
        'value': spo2_values
    }, index=spo2_dates)

    return data

def save_test_data_as_csv(data, output_dir):
    """Save test data as CSV files"""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    for metric, df in data.items():
        filename = f"{metric}_test_data.csv"
        df_copy = df.reset_index()
        df_copy.columns = ['Date', 'Value']
        df_copy.to_csv(output_dir / filename, index=False)
        print(f"Saved {filename} with {len(df)} records")

def create_test_life_events():
    """Create test life events that correspond to the stress periods in our data"""
    events = [
        {
            "date": "2024-01-30",
            "name": "Work Deadline Stress",
            "category": "stress",
            "description": "Major project deadline causing high stress"
        },
        {
            "date": "2024-02-14",
            "name": "Started Exercise Program",
            "category": "exercise",
            "description": "Began regular fitness routine"
        },
        {
            "date": "2024-04-29",
            "name": "Family Emergency",
            "category": "stress",
            "description": "Family health emergency requiring travel"
        },
        {
            "date": "2024-05-28",
            "name": "Vacation",
            "category": "lifestyle",
            "description": "Week-long relaxing vacation"
        }
    ]

    with open('examples/test_life_events.json', 'w') as f:
        json.dump(events, f, indent=2)

    print("Created test life events file")
    return events

if __name__ == '__main__':
    print("🧪 Generating Test Data for Apple Health Analyzer")
    print("=" * 50)

    # Generate synthetic health data
    test_data = generate_realistic_test_data()

    # Save as CSV files (simulating Health Auto Export format)
    save_test_data_as_csv(test_data, 'examples/test_data')

    # Create test life events
    create_test_life_events()

    print("\n✅ Test data generation complete!")
    print("📁 Files created:")
    print("   - examples/test_data/*.csv (health metrics)")
    print("   - examples/test_life_events.json (life events)")
    print("\n🚀 You can now test the analyzer with:")
    print("   python main.py --csv examples/test_data --life-events examples/test_life_events.json --output test_report.html")