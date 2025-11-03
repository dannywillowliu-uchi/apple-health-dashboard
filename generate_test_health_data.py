#!/usr/bin/env python3
"""
Generate comprehensive test health data for the general health analytics dashboard
Creates realistic data for all 14 supported health metrics
"""

import random
import pandas as pd
from datetime import datetime, timedelta
import os
from pathlib import Path
import json

# Set random seed for reproducible results
random.seed(42)

def generate_comprehensive_health_data():
    """Generate realistic health data for all supported metrics"""
    print("Generating comprehensive health data...")

    # Generate 90 days of data
    start_date = datetime(2024, 7, 1)
    dates = [start_date + timedelta(days=i) for i in range(90)]

    data = {}

    # Heart Rate Variability (ms) - 30-70ms range
    print("  • Heart Rate Variability")
    hrv_base = 45
    data['heart_rate_variability'] = []
    for i, date in enumerate(dates):
        # Add weekly patterns and some stress events
        weekly_variation = 5 * abs(((i % 7) - 3) / 3)
        stress_event = -15 if 30 <= i <= 35 else 0  # Stress event days 30-35
        noise = random.gauss(0, 3)
        hrv = max(25, hrv_base + weekly_variation + stress_event + noise)
        data['heart_rate_variability'].append({'date': date, 'value': hrv})

    # Resting Heart Rate (bpm) - 50-80 range
    print("  • Resting Heart Rate")
    rhr_base = 65
    data['resting_heart_rate'] = []
    for i, date in enumerate(dates):
        fitness_improvement = -0.1 * i  # Gradual fitness improvement
        stress_effect = 10 if 30 <= i <= 35 else 0
        noise = random.gauss(0, 2)
        rhr = max(45, rhr_base + fitness_improvement + stress_effect + noise)
        data['resting_heart_rate'].append({'date': date, 'value': rhr})

    # Walking Heart Rate (bpm) - 90-140 range
    print("  • Walking Heart Rate")
    data['walking_heart_rate'] = []
    for i, date in enumerate(dates):
        base_whr = 110
        fitness_effect = -0.2 * i  # Improving fitness
        daily_variation = random.gauss(0, 5)
        whr = max(85, base_whr + fitness_effect + daily_variation)
        data['walking_heart_rate'].append({'date': date, 'value': whr})

    # Respiratory Rate (breaths/min) - 12-20 range
    print("  • Respiratory Rate")
    data['respiratory_rate'] = []
    for i, date in enumerate(dates):
        base_rr = 16
        stress_effect = 2 if 30 <= i <= 35 else 0
        noise = random.gauss(0, 1)
        rr = max(10, min(22, base_rr + stress_effect + noise))
        data['respiratory_rate'].append({'date': date, 'value': rr})

    # Sleep Analysis (hours) - 6-9 range
    print("  • Sleep Analysis")
    data['sleep_analysis'] = []
    for i, date in enumerate(dates):
        base_sleep = 7.5
        weekend_bonus = 0.5 if i % 7 in [5, 6] else 0  # Better sleep on weekends
        stress_penalty = -1 if 30 <= i <= 35 else 0
        noise = random.gauss(0, 0.3)
        sleep = max(5, min(10, base_sleep + weekend_bonus + stress_penalty + noise))
        data['sleep_analysis'].append({'date': date, 'value': sleep})

    # VO2 Max (mL/kg/min) - 30-60 range (weekly measurements)
    print("  • VO2 Max")
    data['vo2_max'] = []
    vo2_base = 42
    for i in range(0, 90, 7):  # Weekly measurements
        date = dates[i]
        improvement = 0.1 * (i // 7)  # Gradual improvement
        noise = random.gauss(0, 2)
        vo2 = max(25, min(65, vo2_base + improvement + noise))
        data['vo2_max'].append({'date': date, 'value': vo2})

    # Exercise Time (minutes) - 0-120 range
    print("  • Exercise Time")
    data['exercise_time'] = []
    for i, date in enumerate(dates):
        # More exercise on weekends, less during stress period
        is_weekend = i % 7 in [5, 6]
        base_exercise = 45 if is_weekend else 30
        stress_reduction = -15 if 30 <= i <= 35 else 0
        motivation = random.choice([0, 0, 0, 15, 30])  # Some days with extra motivation
        exercise = max(0, base_exercise + stress_reduction + motivation)
        data['exercise_time'].append({'date': date, 'value': exercise})

    # Distance Walking (km) - 2-12 range
    print("  • Distance Walking")
    data['distance_walking'] = []
    for i, date in enumerate(dates):
        base_distance = 5
        weekend_boost = 2 if i % 7 in [5, 6] else 0
        weather_factor = random.choice([0.8, 1.0, 1.0, 1.2])  # Weather variation
        distance = max(1, (base_distance + weekend_boost) * weather_factor)
        data['distance_walking'].append({'date': date, 'value': distance})

    # Active Energy (kcal) - 200-800 range
    print("  • Active Energy")
    data['active_energy'] = []
    for i, date in enumerate(dates):
        base_energy = 400
        exercise_correlation = data['exercise_time'][i]['value'] * 3  # Correlate with exercise
        noise = random.gauss(0, 50)
        energy = max(100, base_energy + exercise_correlation + noise)
        data['active_energy'].append({'date': date, 'value': energy})

    # Basal Energy (kcal) - 1400-1800 range
    print("  • Basal Energy")
    data['basal_energy'] = []
    for i, date in enumerate(dates):
        base_basal = 1600
        metabolic_variation = random.gauss(0, 50)
        basal = max(1200, min(2000, base_basal + metabolic_variation))
        data['basal_energy'].append({'date': date, 'value': basal})

    # Time in Daylight (minutes) - 30-180 range
    print("  • Time in Daylight")
    data['time_in_daylight'] = []
    for i, date in enumerate(dates):
        season_effect = 30 * (1 + 0.5 * ((i % 90) / 90))  # Seasonal variation
        weekend_bonus = 40 if i % 7 in [5, 6] else 0
        base_daylight = 60 + season_effect + weekend_bonus
        noise = random.gauss(0, 15)
        daylight = max(20, min(200, base_daylight + noise))
        data['time_in_daylight'].append({'date': date, 'value': daylight})

    # Environmental Noise (dB) - 45-85 range
    print("  • Environmental Noise")
    data['environmental_noise'] = []
    for i, date in enumerate(dates):
        base_noise = 55
        city_variation = random.choice([0, 5, 10, 15])  # Urban noise variation
        weekend_reduction = -5 if i % 7 in [5, 6] else 0
        noise_level = max(40, min(90, base_noise + city_variation + weekend_reduction))
        data['environmental_noise'].append({'date': date, 'value': noise_level})

    # Steps (count) - 3000-15000 range
    print("  • Steps")
    data['steps'] = []
    for i, date in enumerate(dates):
        base_steps = 8000
        weekend_variation = random.choice([-2000, 3000])  # Weekend variability
        motivation = random.gauss(0, 1500)
        steps = max(2000, base_steps + (weekend_variation if i % 7 in [5, 6] else 0) + motivation)
        data['steps'].append({'date': date, 'value': int(steps)})

    # Blood Oxygen (%) - 95-100 range
    print("  • Blood Oxygen")
    data['blood_oxygen'] = []
    for i, date in enumerate(dates):
        base_spo2 = 98
        altitude_effect = random.choice([0, 0, 0, -1, -2])  # Occasional altitude effects
        health_variation = random.gauss(0, 0.5)
        spo2 = max(92, min(100, base_spo2 + altitude_effect + health_variation))
        data['blood_oxygen'].append({'date': date, 'value': spo2})

    return data

def save_as_csv_files(data):
    """Save all health metrics as separate CSV files"""
    print("\nSaving health data as CSV files...")

    upload_dir = Path('uploads')
    upload_dir.mkdir(exist_ok=True)

    for metric, records in data.items():
        filename = f"{metric}.csv"
        filepath = upload_dir / filename

        # Convert to DataFrame and save
        df = pd.DataFrame(records)
        df['date'] = df['date'].dt.strftime('%Y-%m-%d')
        df.to_csv(filepath, index=False)
        print(f"  ✓ Saved {filename} ({len(records)} records)")

def create_summary_statistics(data):
    """Create a summary of the generated data"""
    print("\nData Summary:")
    print("=" * 50)

    total_records = 0
    for metric, records in data.items():
        values = [r['value'] for r in records]
        total_records += len(values)

        print(f"\n{metric.replace('_', ' ').title()}:")
        print(f"  Records: {len(values)}")
        print(f"  Range: {min(values):.1f} - {max(values):.1f}")
        print(f"  Mean: {sum(values)/len(values):.1f}")

    print(f"\nTotal Records: {total_records}")
    print(f"Date Range: 90 days (July 1 - September 28, 2024)")

    return total_records

def main():
    """Generate comprehensive test health data"""
    print("Comprehensive Health Data Generator")
    print("=" * 50)

    # Generate the data
    health_data = generate_comprehensive_health_data()

    # Save as CSV files
    save_as_csv_files(health_data)

    # Show summary
    total_records = create_summary_statistics(health_data)

    print(f"\n✅ Test data generation complete!")
    print(f"📁 Files saved in uploads/ directory")
    print(f"📊 {total_records} total health records created")
    print(f"🌐 Ready to upload to dashboard at http://localhost:5000/upload")

if __name__ == '__main__':
    main()