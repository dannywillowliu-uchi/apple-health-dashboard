#!/usr/bin/env python3
"""
Simple HTTP Server Dashboard for Apple Health Analytics
Works with Python standard library only - no external dependencies!
"""

import http.server
import socketserver
import json
import csv
import statistics
from pathlib import Path
from datetime import datetime
from urllib.parse import urlparse, parse_qs
import random

PORT = 8000

class HealthDashboardHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        """Handle GET requests"""
        url = urlparse(self.path)

        if url.path == '/':
            self.serve_dashboard()
        elif url.path == '/api/data':
            self.serve_api_data()
        elif url.path == '/api/generate':
            self.generate_test_data()
        else:
            super().do_GET()

    def serve_dashboard(self):
        """Serve the main dashboard HTML"""
        html = """<!DOCTYPE html>
<html>
<head>
    <title>Health Analytics Dashboard</title>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
        }
        h1 {
            color: white;
            text-align: center;
            margin-bottom: 30px;
            font-size: 2.5em;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        }
        .dashboard {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 30px;
        }
        .card {
            background: white;
            border-radius: 10px;
            padding: 20px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            transition: transform 0.2s, box-shadow 0.2s;
            cursor: pointer;
        }
        .card:hover {
            transform: translateY(-5px);
            box-shadow: 0 8px 12px rgba(0,0,0,0.2);
        }
        .metric-title {
            color: #666;
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 10px;
        }
        .metric-value {
            font-size: 2.5em;
            font-weight: bold;
            color: #333;
            margin-bottom: 10px;
        }
        .metric-trend {
            font-size: 0.9em;
            padding: 5px 10px;
            border-radius: 20px;
            display: inline-block;
        }
        .trend-up { background: #d4f4dd; color: #22c55e; }
        .trend-down { background: #fee2e2; color: #ef4444; }
        .trend-stable { background: #e5e7eb; color: #6b7280; }
        .chart-container {
            background: white;
            border-radius: 10px;
            padding: 20px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
            margin-bottom: 20px;
        }
        .chart {
            width: 100%;
            height: 300px;
            position: relative;
        }
        .bar {
            display: inline-block;
            background: #667eea;
            margin: 0 2px;
            vertical-align: bottom;
            transition: background 0.3s;
        }
        .bar:hover {
            background: #764ba2;
        }
        .insights {
            background: white;
            border-radius: 10px;
            padding: 20px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }
        .insight {
            padding: 15px;
            margin: 10px 0;
            border-radius: 8px;
            border-left: 4px solid;
        }
        .insight-critical {
            background: #fee2e2;
            border-color: #ef4444;
        }
        .insight-warning {
            background: #fef3c7;
            border-color: #f59e0b;
        }
        .insight-positive {
            background: #d4f4dd;
            border-color: #22c55e;
        }
        .loading {
            text-align: center;
            padding: 50px;
            color: white;
            font-size: 1.2em;
        }
        .btn {
            background: white;
            color: #667eea;
            padding: 10px 20px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 1em;
            margin: 10px;
            transition: transform 0.2s;
        }
        .btn:hover {
            transform: scale(1.05);
        }
        .controls {
            text-align: center;
            margin-bottom: 20px;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 20px;
        }
        th, td {
            padding: 10px;
            text-align: left;
            border-bottom: 1px solid #e5e7eb;
        }
        th {
            background: #f9fafb;
            font-weight: bold;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1> Health Analytics Dashboard</h1>

        <div class="controls">
            <button class="btn" onclick="refreshData()"> Refresh</button>
            <button class="btn" onclick="generateTestData()"> Generate Test Data</button>
            <button class="btn" onclick="exportData()"> Export Data</button>
        </div>

        <div class="dashboard" id="metrics">
            <div class="loading">Loading health metrics...</div>
        </div>

        <div class="chart-container">
            <h2>Trend Analysis</h2>
            <div class="chart" id="trendChart"></div>
        </div>

        <div class="insights">
            <h2>Health Insights</h2>
            <div id="insights-container">
                <div class="loading">Analyzing your health data...</div>
            </div>
        </div>

        <div class="chart-container">
            <h2>Statistical Summary</h2>
            <table id="stats-table">
                <thead>
                    <tr>
                        <th>Metric</th>
                        <th>Mean</th>
                        <th>Median</th>
                        <th>Std Dev</th>
                        <th>Trend</th>
                    </tr>
                </thead>
                <tbody id="stats-body">
                </tbody>
            </table>
        </div>
    </div>

    <script>
        let healthData = {};

        async function refreshData() {
            try {
                const response = await fetch('/api/data');
                const data = await response.json();
                healthData = data;
                updateDashboard(data);
            } catch (error) {
                console.error('Error fetching data:', error);
            }
        }

        function updateDashboard(data) {
            // Update metric cards
            const metricsDiv = document.getElementById('metrics');
            metricsDiv.innerHTML = '';

            Object.entries(data.metrics).forEach(([key, metric]) => {
                const card = createMetricCard(key, metric);
                metricsDiv.appendChild(card);
            });

            // Update chart
            updateTrendChart(data);

            // Update insights
            updateInsights(data.insights);

            // Update stats table
            updateStatsTable(data.metrics);
        }

        function createMetricCard(name, data) {
            const card = document.createElement('div');
            card.className = 'card';

            const trendClass = data.trend === 'increasing' ? 'trend-up' :
                              data.trend === 'decreasing' ? 'trend-down' : 'trend-stable';
            const trendIcon = data.trend === 'increasing' ? '↗' :
                             data.trend === 'decreasing' ? '↘' : '→';

            card.innerHTML = `
                <div class="metric-title">${name.replace(/_/g, ' ').toUpperCase()}</div>
                <div class="metric-value">${data.current.toFixed(1)}</div>
                <div class="metric-trend ${trendClass}">${trendIcon} ${data.trend}</div>
                <div style="margin-top: 10px; color: #666; font-size: 0.8em;">
                    Avg: ${data.mean.toFixed(1)} | Range: ${data.min.toFixed(1)}-${data.max.toFixed(1)}
                </div>
            `;

            return card;
        }

        function updateTrendChart(data) {
            const chart = document.getElementById('trendChart');
            chart.innerHTML = '';

            // Simple bar chart
            if (data.chart_data && data.chart_data.length > 0) {
                const maxValue = Math.max(...data.chart_data.map(d => d.value));
                const barWidth = 100 / data.chart_data.length;

                data.chart_data.forEach((point, index) => {
                    const bar = document.createElement('div');
                    bar.className = 'bar';
                    bar.style.width = `calc(${barWidth}% - 4px)`;
                    bar.style.height = `${(point.value / maxValue) * 280}px`;
                    bar.title = `${point.date}: ${point.value.toFixed(1)}`;
                    chart.appendChild(bar);
                });
            }
        }

        function updateInsights(insights) {
            const container = document.getElementById('insights-container');
            container.innerHTML = '';

            insights.forEach(insight => {
                const div = document.createElement('div');
                div.className = `insight insight-${insight.type}`;
                div.innerHTML = `
                    <strong>${insight.title}</strong><br>
                    ${insight.message}<br>
                    <small style="opacity: 0.8"> ${insight.recommendation}</small>
                `;
                container.appendChild(div);
            });
        }

        function updateStatsTable(metrics) {
            const tbody = document.getElementById('stats-body');
            tbody.innerHTML = '';

            Object.entries(metrics).forEach(([key, data]) => {
                const row = tbody.insertRow();
                row.innerHTML = `
                    <td>${key.replace(/_/g, ' ')}</td>
                    <td>${data.mean.toFixed(2)}</td>
                    <td>${data.median.toFixed(2)}</td>
                    <td>${data.std.toFixed(2)}</td>
                    <td>${data.trend}</td>
                `;
            });
        }

        async function generateTestData() {
            const response = await fetch('/api/generate');
            await refreshData();
        }

        function exportData() {
            const dataStr = JSON.stringify(healthData, null, 2);
            const dataUri = 'data:application/json;charset=utf-8,'+ encodeURIComponent(dataStr);

            const exportFileDefaultName = 'health_data.json';

            const linkElement = document.createElement('a');
            linkElement.setAttribute('href', dataUri);
            linkElement.setAttribute('download', exportFileDefaultName);
            linkElement.click();
        }

        // Load data on page load
        refreshData();
    </script>
</body>
</html>"""

        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(html.encode())

    def serve_api_data(self):
        """Serve health data as JSON API"""
        # Load data from CSV files
        data = self.load_health_data()

        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def load_health_data(self):
        """Load and analyze health data from CSV files"""
        metrics = {}
        chart_data = []

        # Try to load from test_output directory
        data_dir = Path('test_output')
        if data_dir.exists():
            for csv_file in data_dir.glob('*.csv'):
                if csv_file.stem != 'health_report':
                    metric_data = self.analyze_csv(csv_file)
                    if metric_data:
                        metrics[csv_file.stem] = metric_data

                        # Add to chart data (last 30 points)
                        if csv_file.stem == 'heart_rate_variability':
                            with open(csv_file, 'r') as f:
                                reader = csv.DictReader(f)
                                for row in list(reader)[-30:]:
                                    chart_data.append({
                                        'date': row['Date'],
                                        'value': float(row['Value'])
                                    })

        # Generate insights
        insights = self.generate_insights(metrics)

        return {
            'metrics': metrics,
            'insights': insights,
            'chart_data': chart_data
        }

    def analyze_csv(self, filepath):
        """Analyze a CSV file and return statistics"""
        try:
            values = []
            with open(filepath, 'r') as f:
                reader = csv.DictReader(f)
                for row in reader:
                    values.append(float(row['Value']))

            if len(values) < 2:
                return None

            # Calculate statistics
            mean_val = statistics.mean(values)
            median_val = statistics.median(values)
            std_val = statistics.stdev(values)
            min_val = min(values)
            max_val = max(values)

            # Simple trend calculation
            first_half = statistics.mean(values[:len(values)//2])
            second_half = statistics.mean(values[len(values)//2:])
            trend = 'increasing' if second_half > first_half * 1.05 else \
                   'decreasing' if second_half < first_half * 0.95 else 'stable'

            return {
                'current': values[-1],
                'mean': mean_val,
                'median': median_val,
                'std': std_val,
                'min': min_val,
                'max': max_val,
                'trend': trend,
                'count': len(values)
            }
        except:
            return None

    def generate_insights(self, metrics):
        """Generate health insights based on metrics"""
        insights = []

        # HRV insights
        if 'heart_rate_variability' in metrics:
            hrv = metrics['heart_rate_variability']
            if hrv['mean'] < 40:
                insights.append({
                    'type': 'critical',
                    'title': 'Low HRV',
                    'message': f"Your average HRV ({hrv['mean']:.1f}ms) is below healthy levels",
                    'recommendation': 'Consider stress reduction techniques and improved sleep'
                })
            elif hrv['mean'] > 50:
                insights.append({
                    'type': 'positive',
                    'title': 'Good HRV',
                    'message': f"Your HRV ({hrv['mean']:.1f}ms) indicates good stress resilience",
                    'recommendation': 'Keep up your current wellness routine'
                })

        # Exercise insights
        if 'exercise_time' in metrics:
            exercise = metrics['exercise_time']
            weekly = exercise['mean'] * 7
            if weekly < 150:
                insights.append({
                    'type': 'warning',
                    'title': 'Low Exercise',
                    'message': f"Weekly exercise ({weekly:.0f}min) below WHO guidelines",
                    'recommendation': 'Aim for 150+ minutes of moderate activity per week'
                })

        # Sleep insights
        if 'sleep_hours' in metrics:
            sleep = metrics['sleep_hours']
            if sleep['mean'] < 7:
                insights.append({
                    'type': 'warning',
                    'title': 'Insufficient Sleep',
                    'message': f"Average sleep ({sleep['mean']:.1f}hrs) below recommended",
                    'recommendation': 'Target 7-9 hours of sleep per night'
                })

        if not insights:
            insights.append({
                'type': 'positive',
                'title': 'Overall Health',
                'message': 'Your health metrics look generally good',
                'recommendation': 'Continue monitoring and maintaining healthy habits'
            })

        return insights

    def generate_test_data(self):
        """Generate test data endpoint"""
        # This would normally generate test data
        # For now, just return success
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps({'status': 'success'}).encode())

# Start the server
if __name__ == '__main__':
    print(" Apple Health Analytics Dashboard")
    print("=" * 40)
    print(f" Starting server at http://localhost:{PORT}")
    print(" Dashboard URL: http://localhost:8000/")
    print("\n Features:")
    print("  • Real-time health metrics")
    print("  • Statistical analysis")
    print("  • Health insights")
    print("  • No external dependencies!")
    print("\nPress Ctrl+C to stop the server")

    with socketserver.TCPServer(("", PORT), HealthDashboardHandler) as httpd:
        httpd.serve_forever()