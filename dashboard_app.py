#!/usr/bin/env python3
"""
Apple Health Analytics Dashboard
Interactive web dashboard for viewing and analyzing health data
"""

from flask import Flask, render_template, jsonify, request, redirect, url_for
from flask_cors import CORS
import json
import csv
import statistics
from datetime import datetime, timedelta
from pathlib import Path
import random
import os

app = Flask(__name__, template_folder='dashboard_templates', static_folder='dashboard_static')
CORS(app)

# Global data storage
health_data = {}
analysis_results = {}

def load_csv_data(directory='test_output'):
    """Load health data from CSV files"""
    global health_data
    health_data = {}

    data_dir = Path(directory)
    if not data_dir.exists():
        return False

    # Load each CSV file
    csv_files = data_dir.glob('*.csv')
    for csv_file in csv_files:
        if csv_file.stem == 'health_report':
            continue

        metric = csv_file.stem
        with open(csv_file, 'r') as f:
            reader = csv.DictReader(f)
            data = []
            for row in reader:
                data.append({
                    'date': row['Date'],
                    'value': float(row['Value'])
                })
            health_data[metric] = data

    return True

def analyze_metric(metric_data):
    """Analyze a single metric"""
    if not metric_data:
        return {}

    values = [d['value'] for d in metric_data]

    # Calculate statistics
    mean_val = statistics.mean(values)
    median_val = statistics.median(values)
    std_val = statistics.stdev(values) if len(values) > 1 else 0
    min_val = min(values)
    max_val = max(values)

    # Calculate trend
    n = len(values)
    if n > 1:
        x = list(range(n))
        x_mean = statistics.mean(x)
        y_mean = mean_val

        numerator = sum((x[i] - x_mean) * (values[i] - y_mean) for i in range(n))
        denominator = sum((xi - x_mean) ** 2 for xi in x)

        slope = numerator / denominator if denominator != 0 else 0
    else:
        slope = 0

    # Detect anomalies
    anomalies = []
    if std_val > 0:
        for i, val in enumerate(values):
            z_score = abs((val - mean_val) / std_val)
            if z_score > 2:
                anomalies.append({
                    'index': i,
                    'date': metric_data[i]['date'],
                    'value': val,
                    'z_score': z_score
                })

    # Calculate 7-day moving average
    moving_avg = []
    window_size = min(7, len(values))
    for i in range(len(values)):
        start = max(0, i - window_size + 1)
        window = values[start:i + 1]
        moving_avg.append(statistics.mean(window))

    return {
        'mean': round(mean_val, 2),
        'median': round(median_val, 2),
        'std': round(std_val, 2),
        'min': round(min_val, 2),
        'max': round(max_val, 2),
        'slope': round(slope, 4),
        'trend': 'increasing' if slope > 0.01 else 'decreasing' if slope < -0.01 else 'stable',
        'anomalies': anomalies,
        'moving_average': moving_avg,
        'current': round(values[-1], 2) if values else 0,
        'change_7d': round(values[-1] - values[-min(7, len(values))], 2) if len(values) > 1 else 0
    }

def generate_insights():
    """Generate health insights based on analysis"""
    insights = []

    # HRV insights
    if 'heart_rate_variability' in analysis_results:
        hrv = analysis_results['heart_rate_variability']
        if hrv['mean'] < 40:
            insights.append({
                'type': 'critical',
                'metric': 'HRV',
                'message': f"Low HRV ({hrv['mean']}ms) indicates high stress",
                'recommendation': 'Consider stress management and breathing exercises'
            })
        elif hrv['mean'] > 50:
            insights.append({
                'type': 'positive',
                'metric': 'HRV',
                'message': f"Good HRV ({hrv['mean']}ms) shows strong stress resilience",
                'recommendation': 'Keep up your current wellness routine'
            })

    # Exercise insights
    if 'exercise_time' in analysis_results:
        exercise = analysis_results['exercise_time']
        weekly_exercise = exercise['mean'] * 7
        if weekly_exercise < 150:
            insights.append({
                'type': 'warning',
                'metric': 'Exercise',
                'message': f"Weekly exercise ({weekly_exercise:.0f}min) below WHO guidelines",
                'recommendation': 'Aim for 150+ minutes of moderate activity per week'
            })

    # Sleep insights
    if 'sleep_hours' in analysis_results:
        sleep = analysis_results['sleep_hours']
        if sleep['mean'] < 7:
            insights.append({
                'type': 'warning',
                'metric': 'Sleep',
                'message': f"Average sleep ({sleep['mean']:.1f}hrs) below recommended",
                'recommendation': 'Target 7-9 hours of sleep per night'
            })

    # Trend insights
    for metric, data in analysis_results.items():
        if data.get('trend') == 'increasing':
            if metric in ['heart_rate_variability', 'vo2_max', 'exercise_time']:
                insights.append({
                    'type': 'positive',
                    'metric': metric.replace('_', ' ').title(),
                    'message': f"Improving trend in {metric.replace('_', ' ')}",
                    'recommendation': 'Continue current positive habits'
                })
        elif data.get('trend') == 'decreasing':
            if metric in ['heart_rate_variability', 'vo2_max']:
                insights.append({
                    'type': 'warning',
                    'metric': metric.replace('_', ' ').title(),
                    'message': f"Declining trend in {metric.replace('_', ' ')}",
                    'recommendation': 'Review recent lifestyle changes'
                })

    return insights

@app.route('/')
def dashboard():
    """Main dashboard page"""
    return render_template('dashboard.html')

@app.route('/api/metrics')
def api_metrics():
    """API endpoint for all metrics data"""
    global analysis_results

    # Load data if not loaded
    if not health_data:
        load_csv_data()

    # Analyze all metrics
    analysis_results = {}
    for metric, data in health_data.items():
        analysis_results[metric] = analyze_metric(data)

    return jsonify({
        'metrics': list(health_data.keys()),
        'analysis': analysis_results,
        'last_updated': datetime.now().isoformat()
    })

@app.route('/api/metric/<metric_name>')
def api_metric_detail(metric_name):
    """API endpoint for specific metric data"""
    if metric_name not in health_data:
        return jsonify({'error': 'Metric not found'}), 404

    data = health_data[metric_name]
    analysis = analyze_metric(data)

    return jsonify({
        'metric': metric_name,
        'data': data,
        'analysis': analysis,
        'chart_data': {
            'labels': [d['date'] for d in data],
            'values': [d['value'] for d in data],
            'moving_average': analysis['moving_average']
        }
    })

@app.route('/api/insights')
def api_insights():
    """API endpoint for health insights"""
    if not analysis_results:
        api_metrics()  # Load and analyze data first

    insights = generate_insights()

    # Add summary statistics
    summary = {
        'total_metrics': len(analysis_results),
        'anomalies_detected': sum(len(a['anomalies']) for a in analysis_results.values()),
        'positive_trends': sum(1 for a in analysis_results.values() if a['trend'] == 'increasing'),
        'negative_trends': sum(1 for a in analysis_results.values() if a['trend'] == 'decreasing')
    }

    return jsonify({
        'insights': insights,
        'summary': summary,
        'generated': datetime.now().isoformat()
    })

@app.route('/api/correlations')
def api_correlations():
    """API endpoint for correlation analysis"""
    if not health_data:
        return jsonify({'error': 'No data loaded'}), 404

    correlations = []
    metrics = list(health_data.keys())

    # Simple correlation calculation between metrics
    for i, metric1 in enumerate(metrics):
        for metric2 in metrics[i+1:]:
            # Get overlapping dates
            dates1 = {d['date'] for d in health_data[metric1]}
            dates2 = {d['date'] for d in health_data[metric2]}
            common_dates = sorted(dates1 & dates2)

            if len(common_dates) > 10:
                # Get values for common dates
                values1 = [d['value'] for d in health_data[metric1] if d['date'] in common_dates]
                values2 = [d['value'] for d in health_data[metric2] if d['date'] in common_dates]

                # Calculate correlation coefficient
                if len(values1) > 1 and len(values2) > 1:
                    mean1 = statistics.mean(values1)
                    mean2 = statistics.mean(values2)
                    std1 = statistics.stdev(values1)
                    std2 = statistics.stdev(values2)

                    if std1 > 0 and std2 > 0:
                        covariance = sum((values1[i] - mean1) * (values2[i] - mean2)
                                       for i in range(len(values1))) / len(values1)
                        correlation = covariance / (std1 * std2)

                        correlations.append({
                            'metric1': metric1,
                            'metric2': metric2,
                            'correlation': round(correlation, 3),
                            'strength': 'strong' if abs(correlation) > 0.7 else 'moderate' if abs(correlation) > 0.4 else 'weak'
                        })

    # Sort by absolute correlation
    correlations.sort(key=lambda x: abs(x['correlation']), reverse=True)

    return jsonify({
        'correlations': correlations[:10],  # Top 10 correlations
        'total_pairs': len(correlations)
    })

@app.route('/api/upload', methods=['POST'])
def upload_data():
    """Handle file upload"""
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    # Save uploaded file
    upload_dir = Path('uploads')
    upload_dir.mkdir(exist_ok=True)

    file_path = upload_dir / file.filename
    file.save(str(file_path))

    # Process based on file type
    if file.filename.endswith('.csv'):
        # Process CSV file
        metric_name = file_path.stem
        with open(file_path, 'r') as f:
            reader = csv.DictReader(f)
            data = []
            for row in reader:
                data.append({
                    'date': row.get('Date', row.get('date', '')),
                    'value': float(row.get('Value', row.get('value', 0)))
                })
            health_data[metric_name] = data

    return jsonify({
        'success': True,
        'message': f'File {file.filename} uploaded successfully',
        'metrics_loaded': list(health_data.keys())
    })

@app.route('/api/export/<format>')
def export_data(format):
    """Export analysis results"""
    if not analysis_results:
        api_metrics()  # Analyze first

    if format == 'json':
        return jsonify({
            'data': health_data,
            'analysis': analysis_results,
            'insights': generate_insights(),
            'export_date': datetime.now().isoformat()
        })

    elif format == 'csv':
        # Create CSV summary
        csv_data = "Metric,Mean,Median,Std Dev,Min,Max,Trend,Anomalies\n"
        for metric, analysis in analysis_results.items():
            csv_data += f"{metric},{analysis['mean']},{analysis['median']},{analysis['std']},"
            csv_data += f"{analysis['min']},{analysis['max']},{analysis['trend']},{len(analysis['anomalies'])}\n"

        return csv_data, 200, {
            'Content-Type': 'text/csv',
            'Content-Disposition': 'attachment; filename=health_analysis.csv'
        }

    else:
        return jsonify({'error': 'Invalid format'}), 400

@app.route('/generate_test_data')
def generate_test_data():
    """Generate test data for demo purposes"""
    global health_data

    # Generate 30 days of test data
    start_date = datetime.now() - timedelta(days=30)

    health_data = {
        'heart_rate_variability': [],
        'resting_heart_rate': [],
        'steps': [],
        'exercise_time': [],
        'sleep_hours': []
    }

    for day in range(30):
        current_date = start_date + timedelta(days=day)
        date_str = current_date.strftime('%Y-%m-%d')

        # Generate realistic values
        health_data['heart_rate_variability'].append({
            'date': date_str,
            'value': 45 + random.gauss(0, 5)
        })

        health_data['resting_heart_rate'].append({
            'date': date_str,
            'value': 65 + random.gauss(0, 5)
        })

        health_data['steps'].append({
            'date': date_str,
            'value': 8000 + random.gauss(0, 2000)
        })

        health_data['exercise_time'].append({
            'date': date_str,
            'value': 30 * (1 if random.random() > 0.3 else 0) + random.gauss(0, 10)
        })

        health_data['sleep_hours'].append({
            'date': date_str,
            'value': 7.5 + random.gauss(0, 0.8)
        })

    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    # Load existing data if available
    load_csv_data()

    print(" Apple Health Analytics Dashboard")
    print(" Starting server at http://localhost:5000")
    print(" Data directory: test_output/")
    print("\n Features:")
    print("  • Real-time analytics")
    print("  • Interactive charts")
    print("  • Health insights")
    print("  • Correlation analysis")
    print("  • Data export (JSON/CSV)")

    app.run(debug=True, port=5000)