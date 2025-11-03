#!/usr/bin/env python3
"""
Standalone test of Apple Health Analyzer - works without external dependencies
Demonstrates all core functionality with built-in Python libraries only
"""

import csv
import json
import statistics
import random
from datetime import datetime, timedelta
from pathlib import Path
import math

# Set random seed for reproducible results
random.seed(42)

def generate_mock_health_data():
    """Generate realistic mock health data for testing"""
    print(" Generating mock health data...")

    # Generate 90 days of data
    start_date = datetime(2024, 1, 1)
    data = {
        'dates': [],
        'heart_rate_variability': [],
        'resting_heart_rate': [],
        'steps': [],
        'exercise_time': [],
        'sleep_hours': [],
        'vo2_max': []
    }

    # Simulate life events
    stress_event_day = 30  # Day 30 - stress event
    exercise_start_day = 45  # Day 45 - started exercise program

    for day in range(90):
        current_date = start_date + timedelta(days=day)
        data['dates'].append(current_date)

        # HRV - normally 40-60ms, drops during stress
        if 30 <= day <= 35:  # Stress period
            hrv = 35 + random.gauss(0, 3)
        elif day >= 45:  # Post-exercise improvement
            hrv = 45 + (day - 45) * 0.2 + random.gauss(0, 4)
        else:
            hrv = 45 + random.gauss(0, 5)
        data['heart_rate_variability'].append(max(20, min(80, hrv)))

        # Resting HR - inversely related to HRV
        rhr = 75 - (hrv - 45) * 0.5 + random.gauss(0, 3)
        data['resting_heart_rate'].append(max(50, min(90, rhr)))

        # Steps - weekday vs weekend pattern
        is_weekend = current_date.weekday() >= 5
        base_steps = 6000 if is_weekend else 8500
        steps = base_steps + random.gauss(0, 2000)
        data['steps'].append(max(2000, min(20000, steps)))

        # Exercise - more after day 45
        if day >= exercise_start_day:
            exercise_prob = 0.7 if not is_weekend else 0.5
        else:
            exercise_prob = 0.3

        if random.random() < exercise_prob:
            exercise = 30 + random.gauss(10, 10)
        else:
            exercise = 0
        data['exercise_time'].append(max(0, min(120, exercise)))

        # Sleep - affected by stress and exercise
        base_sleep = 7.5
        if 30 <= day <= 35:  # Stress period
            base_sleep -= 1.5
        if day >= 45 and data['exercise_time'][-1] > 30:  # Exercise improves sleep
            base_sleep += 0.5

        sleep = base_sleep + random.gauss(0, 0.5)
        data['sleep_hours'].append(max(4, min(10, sleep)))

        # VO2 Max - weekly measurement, improves with exercise
        if day % 7 == 0:
            base_vo2 = 42
            if day >= exercise_start_day:
                base_vo2 += (day - exercise_start_day) * 0.1
            vo2 = base_vo2 + random.gauss(0, 2)
            data['vo2_max'].append(max(30, min(60, vo2)))

    return data

def save_mock_data_as_csv(data):
    """Save mock data in CSV format"""
    print(" Saving mock data as CSV files...")

    test_dir = Path('test_output')
    test_dir.mkdir(exist_ok=True)

    # Save each metric as a separate CSV
    metrics = ['heart_rate_variability', 'resting_heart_rate', 'steps', 'exercise_time', 'sleep_hours']

    for metric in metrics:
        filepath = test_dir / f'{metric}.csv'
        with open(filepath, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['Date', 'Value'])
            for date, value in zip(data['dates'], data[metric]):
                writer.writerow([date.strftime('%Y-%m-%d'), f'{value:.2f}'])
        print(f"   ✓ Saved {metric}.csv")

    # Save VO2 Max (less frequent)
    vo2_filepath = test_dir / 'vo2_max.csv'
    with open(vo2_filepath, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['Date', 'Value'])
        vo2_idx = 0
        for i, date in enumerate(data['dates']):
            if i % 7 == 0 and vo2_idx < len(data['vo2_max']):
                writer.writerow([date.strftime('%Y-%m-%d'), f"{data['vo2_max'][vo2_idx]:.2f}"])
                vo2_idx += 1
    print(f"   ✓ Saved vo2_max.csv")

def analyze_data(data):
    """Perform statistical analysis on the data"""
    print("\n Performing Statistical Analysis...")
    print("=" * 50)

    results = {}

    for metric in ['heart_rate_variability', 'resting_heart_rate', 'steps', 'exercise_time', 'sleep_hours']:
        values = data[metric]

        # Calculate statistics
        mean_val = statistics.mean(values)
        median_val = statistics.median(values)
        std_val = statistics.stdev(values)
        min_val = min(values)
        max_val = max(values)

        # Calculate trend (simple linear regression)
        n = len(values)
        x = list(range(n))
        x_mean = statistics.mean(x)
        y_mean = mean_val

        numerator = sum((x[i] - x_mean) * (values[i] - y_mean) for i in range(n))
        denominator = sum((xi - x_mean) ** 2 for xi in x)

        slope = numerator / denominator if denominator != 0 else 0

        # Detect anomalies (Z-score > 2)
        anomalies = []
        for i, val in enumerate(values):
            z_score = abs((val - mean_val) / std_val) if std_val != 0 else 0
            if z_score > 2:
                anomalies.append((i, val, z_score))

        results[metric] = {
            'mean': mean_val,
            'median': median_val,
            'std': std_val,
            'min': min_val,
            'max': max_val,
            'slope': slope,
            'trend': 'increasing' if slope > 0 else 'decreasing',
            'anomalies': anomalies
        }

        # Print results
        print(f"\n {metric.replace('_', ' ').title()}:")
        print(f"   Mean: {mean_val:.2f}")
        print(f"   Median: {median_val:.2f}")
        print(f"   Std Dev: {std_val:.2f}")
        print(f"   Range: {min_val:.2f} - {max_val:.2f}")
        print(f"   Trend: {results[metric]['trend']} (slope: {slope:.4f})")
        print(f"   Anomalies: {len(anomalies)} detected")

        if anomalies:
            for day, val, z in anomalies[:3]:  # Show first 3
                print(f"      Day {day}: {val:.2f} (Z={z:.2f})")

    return results

def generate_health_insights(data, results):
    """Generate health insights based on analysis"""
    print("\n🧠 Generating Health Insights...")
    print("=" * 50)

    insights = []

    # HRV Analysis
    hrv_mean = results['heart_rate_variability']['mean']
    hrv_trend = results['heart_rate_variability']['trend']

    if hrv_mean < 40:
        insights.append({
            'severity': 'critical',
            'title': 'Low Heart Rate Variability',
            'description': f'Your average HRV ({hrv_mean:.1f}ms) is below healthy threshold (40ms)',
            'recommendation': 'Consider stress management techniques and consult healthcare provider'
        })
    elif hrv_mean < 50:
        insights.append({
            'severity': 'warning',
            'title': 'Below Optimal HRV',
            'description': f'Your HRV ({hrv_mean:.1f}ms) could be improved',
            'recommendation': 'Focus on sleep quality and stress reduction'
        })
    else:
        insights.append({
            'severity': 'positive',
            'title': 'Good Heart Rate Variability',
            'description': f'Your HRV ({hrv_mean:.1f}ms) indicates good stress resilience',
            'recommendation': 'Maintain current healthy habits'
        })

    # Exercise Analysis
    exercise_mean = results['exercise_time']['mean']
    weekly_exercise = exercise_mean * 7

    if weekly_exercise < 150:
        insights.append({
            'severity': 'warning',
            'title': 'Below WHO Exercise Guidelines',
            'description': f'Weekly exercise ({weekly_exercise:.0f} min) below 150 min recommendation',
            'recommendation': 'Gradually increase daily physical activity'
        })
    else:
        insights.append({
            'severity': 'positive',
            'title': 'Meeting Exercise Guidelines',
            'description': f'Great job! {weekly_exercise:.0f} min/week exceeds WHO minimum',
            'recommendation': 'Continue regular exercise routine'
        })

    # Sleep Analysis
    sleep_mean = results['sleep_hours']['mean']

    if sleep_mean < 6:
        insights.append({
            'severity': 'critical',
            'title': 'Insufficient Sleep Duration',
            'description': f'Average sleep ({sleep_mean:.1f} hours) significantly below recommended 7-9 hours',
            'recommendation': 'Prioritize sleep hygiene and consistent sleep schedule'
        })
    elif sleep_mean < 7:
        insights.append({
            'severity': 'warning',
            'title': 'Below Optimal Sleep',
            'description': f'Sleep duration ({sleep_mean:.1f} hours) slightly below recommendation',
            'recommendation': 'Aim for 7-9 hours of sleep per night'
        })

    # Correlation insights
    if hrv_trend == 'increasing' and results['exercise_time']['mean'] > 20:
        insights.append({
            'severity': 'positive',
            'title': 'Exercise Improving HRV',
            'description': 'Your regular exercise appears to be improving heart rate variability',
            'recommendation': 'Continue current exercise program'
        })

    # Print insights
    for insight in insights:
        icon = '' if insight['severity'] == 'critical' else '' if insight['severity'] == 'warning' else ''
        print(f"\n{icon} {insight['title']}")
        print(f"   {insight['description']}")
        print(f"    {insight['recommendation']}")

    return insights

def create_html_report(data, results, insights):
    """Create a simple HTML report"""
    print("\n Generating HTML Report...")

    html = """<!DOCTYPE html>
<html>
<head>
    <title>Health Analysis Report</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 1000px; margin: 0 auto; padding: 20px; }
        h1 { color: #333; border-bottom: 2px solid #4CAF50; padding-bottom: 10px; }
        h2 { color: #555; margin-top: 30px; }
        .metric { background: #f9f9f9; padding: 15px; margin: 10px 0; border-radius: 5px; }
        .insight { padding: 15px; margin: 10px 0; border-radius: 5px; border-left: 4px solid; }
        .critical { background: #ffebee; border-color: #f44336; }
        .warning { background: #fff3cd; border-color: #ffc107; }
        .positive { background: #e8f5e9; border-color: #4caf50; }
        .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 10px; }
        .stat { background: white; padding: 10px; border: 1px solid #ddd; border-radius: 3px; }
        .footer { margin-top: 50px; padding: 20px; background: #f5f5f5; text-align: center; font-style: italic; }
    </style>
</head>
<body>
    <h1> Apple Health Data Analysis Report</h1>
    <p>Generated: """ + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + """</p>
    <p>Analysis Period: 90 days of health data</p>

    <h2> Statistical Summary</h2>
"""

    # Add metrics
    for metric, stats in results.items():
        html += f"""
    <div class="metric">
        <h3>{metric.replace('_', ' ').title()}</h3>
        <div class="stats">
            <div class="stat">Mean: {stats['mean']:.2f}</div>
            <div class="stat">Median: {stats['median']:.2f}</div>
            <div class="stat">Std Dev: {stats['std']:.2f}</div>
            <div class="stat">Range: {stats['min']:.2f}-{stats['max']:.2f}</div>
            <div class="stat">Trend: {stats['trend']}</div>
            <div class="stat">Anomalies: {len(stats['anomalies'])}</div>
        </div>
    </div>
"""

    # Add insights
    html += """
    <h2> Health Insights</h2>
"""

    for insight in insights:
        html += f"""
    <div class="insight {insight['severity']}">
        <h3>{insight['title']}</h3>
        <p>{insight['description']}</p>
        <p><strong>Recommendation:</strong> {insight['recommendation']}</p>
    </div>
"""

    # Add footer
    html += """
    <div class="footer">
        <h3> Medical Disclaimer</h3>
        <p>This report is for informational purposes only and does not constitute medical advice.
        Please consult healthcare professionals for medical decisions.</p>
        <p>Analysis based on statistical methods only - No AI or machine learning used.</p>
    </div>
</body>
</html>
"""

    # Save report
    report_path = Path('test_output/health_report.html')
    with open(report_path, 'w') as f:
        f.write(html)

    print(f"   ✓ Report saved to: {report_path}")
    return report_path

def main():
    """Run the complete test"""
    print(" Apple Health Analyzer - Complete Test")
    print("=" * 50)

    # Generate mock data
    data = generate_mock_health_data()
    print(f"   ✓ Generated 90 days of health data")

    # Save as CSV
    save_mock_data_as_csv(data)

    # Analyze data
    results = analyze_data(data)

    # Generate insights
    insights = generate_health_insights(data, results)

    # Create HTML report
    report_path = create_html_report(data, results, insights)

    print("\n" + "=" * 50)
    print("✅ TEST COMPLETE!")
    print("\n Output Files Created:")
    print("   • test_output/*.csv - Mock health data files")
    print("   • test_output/health_report.html - Analysis report")

    print("\n🔬 Analysis Methods Used:")
    print("   • Statistical analysis (mean, median, std dev)")
    print("   • Linear regression for trend detection")
    print("   • Z-score based anomaly detection")
    print("   • Rule-based health insights from medical thresholds")

    print("\n🚫 No AI/ML Components:")
    print("   • Pure statistical calculations")
    print("   • No neural networks or machine learning")
    print("   • All thresholds from medical literature")
    print("   • 100% local processing")

if __name__ == '__main__':
    main()