#!/usr/bin/env python3
"""
Apple Health Analytics Dashboard
Comprehensive health data analysis based on the original template specifications
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os
from pathlib import Path
import logging
import xml.etree.ElementTree as ET
import zipfile
from scipy import stats
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = 'health_dashboard_secret_key'
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max file size

# Global data storage
health_data = {}
analysis_results = {}

UPLOAD_FOLDER = 'uploads'
Path(UPLOAD_FOLDER).mkdir(exist_ok=True)

class HealthDataAnalyzer:
    """Comprehensive health data analyzer based on original template specifications"""

    def __init__(self):
        self.data = {}
        self.supported_metrics = {
            'heart_rate_variability': {'unit': 'ms', 'thresholds': {'low': 40, 'moderate': 50, 'good': 60}},
            'resting_heart_rate': {'unit': 'bpm', 'thresholds': {'athletic': 60, 'normal': 70, 'elevated': 80}},
            'walking_heart_rate': {'unit': 'bpm', 'thresholds': {'low': 90, 'normal': 120, 'high': 150}},
            'respiratory_rate': {'unit': 'breaths/min', 'thresholds': {'low': 12, 'normal': 16, 'high': 20}},
            'sleep_analysis': {'unit': 'hours', 'thresholds': {'insufficient': 6, 'adequate': 7, 'optimal': 8}},
            'vo2_max': {'unit': 'mL/kg/min', 'thresholds': {'poor': 25, 'fair': 35, 'good': 45, 'excellent': 55}},
            'exercise_time': {'unit': 'minutes', 'thresholds': {'sedentary': 30, 'active': 60, 'very_active': 90}},
            'distance_walking': {'unit': 'km', 'thresholds': {'low': 2, 'moderate': 5, 'high': 8}},
            'active_energy': {'unit': 'kcal', 'thresholds': {'low': 200, 'moderate': 400, 'high': 600}},
            'basal_energy': {'unit': 'kcal', 'thresholds': {'low': 1200, 'normal': 1500, 'high': 1800}},
            'time_in_daylight': {'unit': 'minutes', 'thresholds': {'insufficient': 30, 'adequate': 60, 'optimal': 90}},
            'environmental_noise': {'unit': 'dB', 'thresholds': {'quiet': 50, 'moderate': 70, 'loud': 85}},
            'steps': {'unit': 'count', 'thresholds': {'sedentary': 5000, 'active': 8000, 'very_active': 12000}},
            'blood_oxygen': {'unit': '%', 'thresholds': {'low': 95, 'normal': 97, 'high': 99}}
        }

    def parse_apple_health_csv(self, file_path):
        """Parse Apple Health CSV export"""
        try:
            df = pd.read_csv(file_path)

            # Standardize column names
            column_mapping = {
                'Start': 'date', 'startDate': 'date', 'Date': 'date',
                'Value': 'value', 'Type': 'type'
            }

            df = df.rename(columns=column_mapping)

            if 'date' not in df.columns or 'value' not in df.columns:
                logger.warning(f"Required columns not found in {file_path}")
                return None

            # Convert date column
            df['date'] = pd.to_datetime(df['date'], errors='coerce')
            df = df.dropna(subset=['date', 'value'])

            # Convert value to numeric
            df['value'] = pd.to_numeric(df['value'], errors='coerce')
            df = df.dropna(subset=['value'])

            if len(df) == 0:
                logger.warning(f"No valid data found in {file_path}")
                return None

            return df.sort_values('date')

        except Exception as e:
            logger.error(f"Error parsing CSV {file_path}: {e}")
            return None

    def parse_apple_health_xml(self, file_path):
        """Parse Apple Health export.xml or export.zip file"""
        try:
            xml_file_path = file_path

            # Handle ZIP files
            if file_path.lower().endswith('.zip'):
                with zipfile.ZipFile(file_path, 'r') as zip_ref:
                    zip_ref.extract('export.xml', os.path.dirname(file_path))
                    xml_file_path = os.path.join(os.path.dirname(file_path), 'export.xml')

            # Parse XML iteratively for memory efficiency
            health_records = {metric: [] for metric in self.supported_metrics.keys()}

            # Mapping of Apple Health identifiers to our metric names
            apple_health_mapping = {
                'HKQuantityTypeIdentifierHeartRateVariabilitySDNN': 'heart_rate_variability',
                'HKQuantityTypeIdentifierRestingHeartRate': 'resting_heart_rate',
                'HKQuantityTypeIdentifierWalkingHeartRateAverage': 'walking_heart_rate',
                'HKQuantityTypeIdentifierRespiratoryRate': 'respiratory_rate',
                'HKCategoryTypeIdentifierSleepAnalysis': 'sleep_analysis',
                'HKQuantityTypeIdentifierVO2Max': 'vo2_max',
                'HKQuantityTypeIdentifierAppleExerciseTime': 'exercise_time',
                'HKQuantityTypeIdentifierDistanceWalkingRunning': 'distance_walking',
                'HKQuantityTypeIdentifierActiveEnergyBurned': 'active_energy',
                'HKQuantityTypeIdentifierBasalEnergyBurned': 'basal_energy',
                'HKQuantityTypeIdentifierTimeInDaylight': 'time_in_daylight',
                'HKQuantityTypeIdentifierEnvironmentalAudioExposure': 'environmental_noise',
                'HKQuantityTypeIdentifierStepCount': 'steps',
                'HKQuantityTypeIdentifierOxygenSaturation': 'blood_oxygen'
            }

            for event, elem in ET.iterparse(xml_file_path, events=('start', 'end')):
                if event == 'end' and elem.tag == 'Record':
                    record_type = elem.get('type')
                    if record_type in apple_health_mapping:
                        metric_name = apple_health_mapping[record_type]

                        start_date = elem.get('startDate')
                        value = elem.get('value')

                        if start_date and value:
                            try:
                                date_parsed = pd.to_datetime(start_date)
                                value_parsed = float(value)

                                health_records[metric_name].append({
                                    'date': date_parsed,
                                    'value': value_parsed
                                })
                            except (ValueError, TypeError):
                                continue

                    elem.clear()  # Free memory

            # Convert to DataFrames
            parsed_data = {}
            for metric, records in health_records.items():
                if records:
                    df = pd.DataFrame(records)
                    df = df.groupby(df['date'].dt.date).agg({'value': 'mean'}).reset_index()
                    df['date'] = pd.to_datetime(df['date'])
                    parsed_data[metric] = df.sort_values('date')

            return parsed_data

        except Exception as e:
            logger.error(f"Error parsing XML {file_path}: {e}")
            return None

    def calculate_monthly_stats(self, df):
        """Calculate monthly aggregations as per template"""
        if df is None or len(df) == 0:
            return {}

        df_copy = df.copy()
        df_copy['month'] = df_copy['date'].dt.to_period('M')
        monthly = df_copy.groupby('month')['value'].agg(['mean', 'median', 'std', 'min', 'max', 'count'])

        # Convert Period index to strings for JSON serialization
        monthly.index = monthly.index.astype(str)

        return {
            'monthly_mean': monthly['mean'].to_dict(),
            'monthly_median': monthly['median'].to_dict(),
            'monthly_std': monthly['std'].to_dict(),
            'monthly_min': monthly['min'].to_dict(),
            'monthly_max': monthly['max'].to_dict(),
            'monthly_count': monthly['count'].to_dict()
        }

    def trend_analysis(self, df):
        """Linear regression trend analysis"""
        if df is None or len(df) < 2:
            return {}

        # Convert dates to numeric for regression
        df['date_numeric'] = (df['date'] - df['date'].min()).dt.days

        # Linear regression
        slope, intercept, r_value, p_value, std_err = stats.linregress(df['date_numeric'], df['value'])

        return {
            'slope': slope,
            'intercept': intercept,
            'r_squared': r_value**2,
            'p_value': p_value,
            'trend_direction': 'increasing' if slope > 0 else 'decreasing' if slope < 0 else 'stable',
            'trend_strength': abs(r_value)
        }

    def anomaly_detection(self, df, threshold=2.0):
        """Z-score based anomaly detection (>2 SD as per template)"""
        if df is None or len(df) < 3:
            return []

        z_scores = np.abs(stats.zscore(df['value']))
        anomalies = df[z_scores > threshold].copy()
        anomalies['z_score'] = z_scores[z_scores > threshold]

        return anomalies.to_dict('records')

    def correlation_analysis(self, data_dict):
        """Cross-metric correlation analysis"""
        if len(data_dict) < 2:
            return {}

        # Align all metrics by date
        all_dates = set()
        for df in data_dict.values():
            if df is not None and len(df) > 0:
                all_dates.update(df['date'].dt.date)

        if not all_dates:
            return {}

        # Create correlation matrix
        correlation_data = {}
        date_range = pd.date_range(start=min(all_dates), end=max(all_dates), freq='D')

        for metric, df in data_dict.items():
            if df is not None and len(df) > 0:
                # Resample to daily and interpolate
                df_daily = df.set_index('date').reindex(date_range)
                df_daily['value'] = df_daily['value'].interpolate(method='linear')
                correlation_data[metric] = df_daily['value']

        if len(correlation_data) < 2:
            return {}

        corr_df = pd.DataFrame(correlation_data)
        correlation_matrix = corr_df.corr()

        return correlation_matrix.to_dict()

    def generate_insights(self, data_dict, analysis_results):
        """Generate rule-based insights based on medical thresholds"""
        insights = []

        for metric, df in data_dict.items():
            if df is None or len(df) == 0:
                continue

            if metric not in self.supported_metrics:
                continue

            thresholds = self.supported_metrics[metric]['thresholds']
            unit = self.supported_metrics[metric]['unit']

            recent_value = df['value'].iloc[-1] if len(df) > 0 else None
            mean_value = df['value'].mean()

            if recent_value is None:
                continue

            # Generate insights based on thresholds
            if metric == 'heart_rate_variability':
                if recent_value < thresholds['low']:
                    insights.append({
                        'metric': metric,
                        'severity': 'warning',
                        'title': 'Low Heart Rate Variability',
                        'description': f'Recent HRV of {recent_value:.1f}{unit} is below optimal range',
                        'recommendation': 'Consider stress management techniques and adequate recovery'
                    })
                elif recent_value > thresholds['good']:
                    insights.append({
                        'metric': metric,
                        'severity': 'positive',
                        'title': 'Excellent Heart Rate Variability',
                        'description': f'Recent HRV of {recent_value:.1f}{unit} indicates good recovery',
                        'recommendation': 'Maintain current lifestyle and recovery practices'
                    })

            elif metric == 'resting_heart_rate':
                if recent_value > thresholds['elevated']:
                    insights.append({
                        'metric': metric,
                        'severity': 'warning',
                        'title': 'Elevated Resting Heart Rate',
                        'description': f'Recent RHR of {recent_value:.1f}{unit} is above normal range',
                        'recommendation': 'Monitor stress levels and consider cardiovascular fitness improvement'
                    })
                elif recent_value < thresholds['athletic']:
                    insights.append({
                        'metric': metric,
                        'severity': 'positive',
                        'title': 'Athletic Resting Heart Rate',
                        'description': f'Recent RHR of {recent_value:.1f}{unit} indicates excellent fitness',
                        'recommendation': 'Continue current fitness regimen'
                    })

            elif metric == 'sleep_analysis':
                if recent_value < thresholds['insufficient']:
                    insights.append({
                        'metric': metric,
                        'severity': 'critical',
                        'title': 'Insufficient Sleep Duration',
                        'description': f'Recent sleep of {recent_value:.1f}{unit} is below recommended minimum',
                        'recommendation': 'Prioritize sleep hygiene and aim for 7-9 hours nightly'
                    })
                elif recent_value >= thresholds['optimal']:
                    insights.append({
                        'metric': metric,
                        'severity': 'positive',
                        'title': 'Optimal Sleep Duration',
                        'description': f'Recent sleep of {recent_value:.1f}{unit} meets optimal recommendations',
                        'recommendation': 'Maintain consistent sleep schedule'
                    })

            # Add trend-based insights
            if metric in analysis_results and 'trend' in analysis_results[metric]:
                trend = analysis_results[metric]['trend']
                if trend['trend_strength'] > 0.3:  # Significant trend
                    direction = trend['trend_direction']
                    insights.append({
                        'metric': metric,
                        'severity': 'info',
                        'title': f'{metric.replace("_", " ").title()} Trend Detected',
                        'description': f'Significant {direction} trend over time (R² = {trend["r_squared"]:.3f})',
                        'recommendation': f'Monitor {metric.replace("_", " ")} patterns and consider lifestyle factors'
                    })

        return insights

    def analyze_all_metrics(self, data_dict):
        """Perform comprehensive analysis on all metrics"""
        results = {}

        for metric, df in data_dict.items():
            if df is None or len(df) == 0:
                continue

            results[metric] = {
                'monthly_stats': self.calculate_monthly_stats(df),
                'trend': self.trend_analysis(df),
                'anomalies': self.anomaly_detection(df),
                'summary_stats': {
                    'mean': df['value'].mean(),
                    'median': df['value'].median(),
                    'std': df['value'].std(),
                    'min': df['value'].min(),
                    'max': df['value'].max(),
                    'count': len(df),
                    'date_range': {
                        'start': df['date'].min().strftime('%Y-%m-%d'),
                        'end': df['date'].max().strftime('%Y-%m-%d')
                    }
                }
            }

        # Add correlation analysis
        if len(data_dict) > 1:
            results['correlations'] = self.correlation_analysis(data_dict)

        return results

def filter_data_by_timeframe(data_dict, days):
    """Filter health data by specified number of days from most recent data"""
    from datetime import datetime, timedelta

    # Find the most recent date across all metrics
    latest_date = None
    for metric, df in data_dict.items():
        if df is not None and len(df) > 0:
            metric_latest = df['date'].max()
            if latest_date is None or metric_latest > latest_date:
                latest_date = metric_latest

    if latest_date is None:
        return data_dict, {}

    # Calculate cutoff date
    cutoff_date = latest_date - timedelta(days=days)

    # Filter each metric
    filtered_data = {}
    for metric, df in data_dict.items():
        if df is not None and len(df) > 0:
            filtered_df = df[df['date'] >= cutoff_date].copy()
            if len(filtered_df) > 0:
                filtered_data[metric] = filtered_df

    # Re-analyze filtered data
    filtered_results = analyzer.analyze_all_metrics(filtered_data)

    return filtered_data, filtered_results

# Initialize analyzer
analyzer = HealthDataAnalyzer()

@app.route('/')
def index():
    """Main dashboard page with optional timeframe filtering"""
    global health_data, analysis_results

    if not health_data:
        return render_template('health_dashboard.html',
                             no_data=True,
                             supported_metrics=list(analyzer.supported_metrics.keys()))

    # Get timeframe parameter
    days = request.args.get('days', type=int)
    filtered_data = health_data
    filtered_results = analysis_results

    if days:
        filtered_data, filtered_results = filter_data_by_timeframe(health_data, days)

    return render_template('health_dashboard.html',
                         health_data=filtered_data,
                         analysis_results=filtered_results,
                         supported_metrics=analyzer.supported_metrics,
                         selected_days=days)

@app.route('/upload')
def upload_page():
    """File upload page"""
    return render_template('upload.html')

@app.route('/upload_file', methods=['POST'])
def upload_file():
    """Handle file uploads"""
    global health_data, analysis_results

    # Handle both 'files' (web form) and 'file' (API) uploads
    files = []
    if 'files' in request.files:
        files = request.files.getlist('files')
    elif 'file' in request.files:
        files = [request.files['file']]

    if not files:
        flash('No files selected', 'error')
        return redirect(url_for('upload_page'))

    processed_files = 0

    # Get metric from form data if provided
    metric_param = request.form.get('metric', '').lower()

    for file in files:
        if file.filename == '':
            continue

        if file:
            filename = file.filename.lower()
            file_path = os.path.join(UPLOAD_FOLDER, file.filename)
            file.save(file_path)

            try:
                # Determine metric - prioritize form parameter, then filename
                metric_name = None

                # First check if metric provided as parameter
                if metric_param:
                    # Map common metric names to internal keys
                    metric_mapping = {
                        'resting heart rate': 'resting_heart_rate',
                        'heart rate': 'resting_heart_rate',
                        'steps': 'steps',
                        'sleep analysis': 'sleep_analysis',
                        'sleep': 'sleep_analysis',
                        'vo2 max': 'vo2_max',
                        'exercise time': 'exercise_time',
                        'systolic blood pressure': 'blood_pressure_systolic'
                    }
                    metric_name = metric_mapping.get(metric_param, metric_param.replace(' ', '_'))

                # Fallback to filename detection
                if not metric_name:
                    for metric in analyzer.supported_metrics.keys():
                        if metric in filename or metric.replace('_', '') in filename:
                            metric_name = metric
                            break

                # Parse based on file type
                if filename.endswith('.xml') or filename.endswith('.zip'):
                    parsed_data = analyzer.parse_apple_health_xml(file_path)
                    if parsed_data:
                        health_data.update(parsed_data)
                        processed_files += len(parsed_data)
                elif filename.endswith('.csv'):
                    df = analyzer.parse_apple_health_csv(file_path)
                    if df is not None and metric_name:
                        health_data[metric_name] = df
                        processed_files += 1
                        logger.info(f"Processed {metric_name} with {len(df)} data points")

                # Clean up uploaded file
                os.remove(file_path)

            except Exception as e:
                logger.error(f"Error processing file {file.filename}: {e}")
                flash(f'Error processing {file.filename}: {str(e)}', 'error')

    if processed_files > 0:
        # Perform analysis
        analysis_results = analyzer.analyze_all_metrics(health_data)
        flash(f'Successfully processed {processed_files} health metrics', 'success')
        logger.info(f"Total health data keys: {list(health_data.keys())}")
    else:
        flash('No valid health data found in uploaded files', 'warning')

    return redirect(url_for('upload_page'))

@app.route('/api/insights')
def get_insights():
    """API endpoint for health insights"""
    global health_data, analysis_results

    if not health_data or not analysis_results:
        return jsonify({'insights': []})

    # Apply timeframe filtering if requested
    days = request.args.get('days', type=int)
    filtered_data = health_data
    filtered_results = analysis_results

    if days:
        filtered_data, filtered_results = filter_data_by_timeframe(health_data, days)

    insights = analyzer.generate_insights(filtered_data, filtered_results)
    return jsonify({'insights': insights})

def convert_numpy_types(obj):
    """Convert numpy types to Python native types for JSON serialization"""
    import numpy as np
    if isinstance(obj, dict):
        return {key: convert_numpy_types(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [convert_numpy_types(item) for item in obj]
    elif isinstance(obj, (np.integer, np.int64, np.int32)):
        return int(obj)
    elif isinstance(obj, (np.floating, np.float64, np.float32)):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    else:
        return obj

@app.route('/api/data')
def get_data():
    """API endpoint for all health data"""
    global health_data, analysis_results

    # Apply timeframe filtering if requested
    days = request.args.get('days', type=int)
    filtered_data = health_data
    filtered_results = analysis_results

    if days:
        filtered_data, filtered_results = filter_data_by_timeframe(health_data, days)

    # Convert DataFrames to JSON-serializable format
    serializable_data = {}
    for metric, df in filtered_data.items():
        if df is not None:
            serializable_data[metric] = {
                'dates': df['date'].dt.strftime('%Y-%m-%d').tolist(),
                'values': [float(x) for x in df['value'].tolist()]  # Convert to native Python floats
            }

    # Convert analysis results to ensure JSON compatibility
    serializable_analysis = convert_numpy_types(filtered_results)

    return jsonify({
        'health_data': serializable_data,
        'analysis_results': serializable_analysis,
        'total_metrics': len(filtered_data)
    })

@app.route('/clear_data')
def clear_data():
    """Clear all loaded data"""
    global health_data, analysis_results
    health_data = {}
    analysis_results = {}
    flash('All data cleared', 'info')
    return redirect(url_for('index'))

if __name__ == '__main__':
    print("Apple Health Analytics Dashboard")
    print("=" * 40)
    print("Dashboard: http://localhost:5000")
    print("Upload: http://localhost:5000/upload")
    print("\nSupported Health Metrics:")
    for metric, config in analyzer.supported_metrics.items():
        print(f"  • {metric.replace('_', ' ').title()} ({config['unit']})")
    print("\nAnalysis Features:")
    print("  • Monthly aggregations (mean, median, std)")
    print("  • Trend analysis with linear regression")
    print("  • Anomaly detection (Z-score based)")
    print("  • Cross-metric correlation analysis")
    print("  • Evidence-based health insights")
    print("  • Medical threshold classifications")

    app.run(debug=True, host='localhost', port=5000)