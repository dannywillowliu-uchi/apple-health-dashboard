#!/usr/bin/env python3
"""
Create sample Apple Health + Oura data for testing the early warning stress dashboard
This simulates realistic data including stress events and recovery periods
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
from pathlib import Path

# Set random seed for reproducible results
np.random.seed(42)
random.seed(42)

def create_sample_data():
    """Create 90 days of realistic health data with stress events"""

    # Date range: last 90 days
    end_date = datetime.now().date()
    start_date = end_date - timedelta(days=90)
    dates = pd.date_range(start_date, end_date, freq='D')

    print(f"Creating sample data from {start_date} to {end_date}")

    # Initialize data storage
    data = {}

    # Stress events (simulate illness, overtraining, work stress)
    stress_events = [
        {'start': 15, 'duration': 5, 'type': 'illness', 'severity': 0.7},
        {'start': 45, 'duration': 3, 'type': 'work_stress', 'severity': 0.5},
        {'start': 75, 'duration': 4, 'type': 'overtraining', 'severity': 0.6}
    ]

    # Generate HRV data (Apple Health format)
    print("Generating HRV data...")
    hrv_data = []
    base_hrv = 48  # Baseline HRV

    for i, date in enumerate(dates):
        # Apply stress events
        stress_factor = 1.0
        for event in stress_events:
            if event['start'] <= i <= event['start'] + event['duration']:
                stress_factor = 1 - event['severity']

        # Natural variation + weekly pattern + stress
        weekly_variation = 3 * np.sin(2 * np.pi * i / 7)
        daily_noise = np.random.normal(0, 4)

        hrv_value = base_hrv * stress_factor + weekly_variation + daily_noise
        hrv_value = max(20, min(70, hrv_value))  # Realistic bounds

        hrv_data.append({
            'date': date.date(),
            'value': hrv_value
        })

    data['hrv'] = pd.DataFrame(hrv_data)

    # Generate Resting Heart Rate (inverse correlation with HRV)
    print("Generating Resting Heart Rate data...")
    rhr_data = []
    base_rhr = 62

    for i, row in data['hrv'].iterrows():
        # Inverse relationship with HRV + stress effects
        hrv_effect = (48 - row['value']) * 0.3  # When HRV drops, RHR rises
        stress_factor = 1.0

        for event in stress_events:
            if event['start'] <= i <= event['start'] + event['duration']:
                stress_factor = 1 + (event['severity'] * 0.15)  # RHR increases during stress

        rhr_value = base_rhr * stress_factor + hrv_effect + np.random.normal(0, 2)
        rhr_value = max(45, min(85, rhr_value))

        rhr_data.append({
            'date': row['date'],
            'value': rhr_value
        })

    data['resting_heart_rate'] = pd.DataFrame(rhr_data)

    # Generate Oura Temperature Deviation data
    print("Generating Oura temperature deviation data...")
    temp_data = []

    for i, date in enumerate(dates):
        # Temperature rises before/during illness
        temp_deviation = 0.0

        for event in stress_events:
            if event['type'] == 'illness':
                # Temperature starts rising 1-2 days before illness
                if (event['start'] - 2) <= i <= event['start'] + event['duration']:
                    temp_deviation += 0.4 * event['severity']
            elif event['type'] == 'overtraining':
                # Slight temperature rise during overtraining
                if event['start'] <= i <= event['start'] + event['duration']:
                    temp_deviation += 0.2 * event['severity']

        # Add noise
        temp_deviation += np.random.normal(0, 0.1)
        temp_deviation = max(-0.5, min(0.8, temp_deviation))

        temp_data.append({
            'date': date.date(),
            'temp_deviation': temp_deviation
        })

    data['oura'] = pd.DataFrame(temp_data)

    # Generate Sleep Efficiency (Oura format)
    print("Generating sleep efficiency data...")
    sleep_data = []

    for i, date in enumerate(dates):
        base_efficiency = 85  # Good baseline sleep efficiency

        # Stress reduces sleep efficiency
        stress_factor = 1.0
        for event in stress_events:
            if event['start'] <= i <= event['start'] + event['duration']:
                stress_factor = 1 - (event['severity'] * 0.2)

        # Weekend vs weekday pattern
        if date.weekday() >= 5:  # Weekend
            weekend_bonus = 1.05
        else:
            weekend_bonus = 1.0

        efficiency = base_efficiency * stress_factor * weekend_bonus + np.random.normal(0, 5)
        efficiency = max(60, min(95, efficiency))

        sleep_data.append({
            'date': date.date(),
            'sleep_efficiency': efficiency
        })

    # Add sleep efficiency to Oura data
    for i, row in enumerate(sleep_data):
        data['oura'].loc[i, 'sleep_efficiency'] = row['sleep_efficiency']

    return data

def save_as_csv_files(data):
    """Save data in the format expected by the dashboard"""

    # Create uploads directory
    upload_dir = Path('uploads')
    upload_dir.mkdir(exist_ok=True)

    # Save Apple Health HRV data
    hrv_file = upload_dir / 'HeartRateVariability.csv'
    data['hrv'].to_csv(hrv_file, index=False, columns=['date', 'value'])
    print(f"Saved HRV data: {hrv_file}")

    # Save Apple Health Resting Heart Rate data
    rhr_file = upload_dir / 'RestingHeartRate.csv'
    data['resting_heart_rate'].to_csv(rhr_file, index=False, columns=['date', 'value'])
    print(f"Saved RHR data: {rhr_file}")

    # Save Oura daily summary data
    oura_file = upload_dir / 'oura_daily_summary.csv'
    oura_df = data['oura'].copy()
    oura_df = oura_df.rename(columns={
        'date': 'summary_date',
        'temp_deviation': 'temperature_deviation'
    })
    oura_df.to_csv(oura_file, index=False)
    print(f"Saved Oura data: {oura_file}")

    print(f"\nSample files created in {upload_dir}/")
    print("You can now test the stress dashboard!")

def create_stress_event_summary(data):
    """Create a summary of the stress events for verification"""

    print("\n" + "="*50)
    print("SAMPLE DATA STRESS EVENTS SUMMARY")
    print("="*50)

    stress_events = [
        {'start': 15, 'duration': 5, 'type': 'illness', 'severity': 0.7},
        {'start': 45, 'duration': 3, 'type': 'work_stress', 'severity': 0.5},
        {'start': 75, 'duration': 4, 'type': 'overtraining', 'severity': 0.6}
    ]

    for i, event in enumerate(stress_events, 1):
        start_date = (datetime.now().date() - timedelta(days=90-event['start']))
        end_date = start_date + timedelta(days=event['duration'])

        print(f"\n{i}. {event['type'].upper()} EVENT:")
        print(f"   Dates: {start_date} to {end_date}")
        print(f"   Severity: {event['severity']*100:.0f}%")

        if event['type'] == 'illness':
            print(f"   Expected: HRV drop ~{event['severity']*100:.0f}%, temp rise +0.4°C")
        elif event['type'] == 'work_stress':
            print(f"   Expected: HRV drop ~{event['severity']*100:.0f}%, RHR increase")
        elif event['type'] == 'overtraining':
            print(f"   Expected: HRV drop ~{event['severity']*100:.0f}%, slight temp rise")

    # Show some sample data points
    print(f"\nSAMPLE DATA POINTS:")
    print(f"Baseline HRV: ~48ms")
    print(f"Baseline RHR: ~62bpm")
    print(f"Baseline Temp Deviation: ~0.0°C")

    # Check actual values during stress events
    hrv_during_illness = data['hrv'][15:20]['value'].mean()
    temp_during_illness = data['oura'][15:20]['temp_deviation'].mean()

    print(f"\nDuring illness event (days 15-20):")
    print(f"Average HRV: {hrv_during_illness:.1f}ms (should be ~{48*0.3:.1f}ms)")
    print(f"Average temp deviation: {temp_during_illness:.2f}°C (should be ~+0.3°C)")

if __name__ == '__main__':
    print(" Creating Sample Stress Detection Data")
    print("=" * 45)

    # Generate the data
    health_data = create_sample_data()

    # Save as CSV files
    save_as_csv_files(health_data)

    # Show stress event summary
    create_stress_event_summary(health_data)

    print(f"\n✅ Sample data created successfully!")
    print(f" Files saved in uploads/ directory")
    print(f" Now run: source health_dashboard_env/bin/activate && python stress_dashboard.py")
    print(f" Then visit: http://localhost:5000")