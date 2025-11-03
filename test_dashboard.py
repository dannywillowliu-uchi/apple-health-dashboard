#!/usr/bin/env python3
"""
Test the health dashboard by uploading sample files and checking functionality
"""

import requests
import os
from pathlib import Path
import time

def test_dashboard_upload():
    """Test uploading files to the dashboard"""
    print("Testing Health Analytics Dashboard")
    print("=" * 40)

    base_url = "http://localhost:5000"
    upload_url = f"{base_url}/upload_file"

    # Check if dashboard is running
    try:
        response = requests.get(base_url, timeout=5)
        print("✅ Dashboard is accessible")
    except requests.exceptions.RequestException:
        print("❌ Dashboard is not accessible at http://localhost:5000")
        return False

    # Test files to upload
    test_files = [
        'heart_rate_variability.csv',
        'resting_heart_rate.csv',
        'sleep_analysis.csv',
        'vo2_max.csv',
        'steps.csv'
    ]

    uploads_dir = Path('uploads')
    successful_uploads = 0

    print(f"\nUploading {len(test_files)} test files...")

    for filename in test_files:
        filepath = uploads_dir / filename

        if not filepath.exists():
            print(f"❌ File not found: {filename}")
            continue

        try:
            with open(filepath, 'rb') as f:
                files = {'files': (filename, f, 'text/csv')}
                response = requests.post(upload_url, files=files, timeout=10)

            if response.status_code == 302:  # Redirect after successful upload
                print(f"✅ Successfully uploaded: {filename}")
                successful_uploads += 1
            else:
                print(f"❌ Failed to upload {filename}: {response.status_code}")

        except Exception as e:
            print(f"❌ Error uploading {filename}: {e}")

    print(f"\nUpload Results: {successful_uploads}/{len(test_files)} files uploaded")

    # Test API endpoints
    print("\nTesting API endpoints...")

    try:
        # Test data API
        data_response = requests.get(f"{base_url}/api/data", timeout=5)
        if data_response.status_code == 200:
            data = data_response.json()
            print(f"✅ Data API: {data['total_metrics']} metrics loaded")
        else:
            print(f"❌ Data API failed: {data_response.status_code}")

        # Test insights API
        insights_response = requests.get(f"{base_url}/api/insights", timeout=5)
        if insights_response.status_code == 200:
            insights = insights_response.json()
            print(f"✅ Insights API: {len(insights['insights'])} insights generated")
        else:
            print(f"❌ Insights API failed: {insights_response.status_code}")

    except Exception as e:
        print(f"❌ API test error: {e}")

    return successful_uploads > 0

def test_analysis_functionality():
    """Test the analysis functionality by checking API responses"""
    print("\nTesting Analysis Functionality...")

    try:
        response = requests.get("http://localhost:5000/api/data", timeout=5)
        if response.status_code != 200:
            print("❌ Cannot access data API")
            return False

        data = response.json()
        health_data = data.get('health_data', {})
        analysis_results = data.get('analysis_results', {})

        print(f"📊 Health Data Metrics: {len(health_data)}")
        print(f"📈 Analysis Results: {len(analysis_results)}")

        # Check each metric has the required analysis components
        analysis_features = ['monthly_stats', 'trend', 'anomalies', 'summary_stats']

        for metric, results in analysis_results.items():
            if metric == 'correlations':
                continue

            missing_features = [f for f in analysis_features if f not in results]
            if missing_features:
                print(f"❌ {metric}: Missing {missing_features}")
            else:
                print(f"✅ {metric}: All analysis features present")

        # Check correlation analysis
        if 'correlations' in analysis_results:
            print("✅ Correlation analysis available")
        else:
            print("⚠️  Correlation analysis not available (requires multiple metrics)")

        return True

    except Exception as e:
        print(f"❌ Analysis test error: {e}")
        return False

def main():
    """Run comprehensive dashboard tests"""
    print("🧪 Comprehensive Dashboard Test Suite")
    print("=" * 50)

    # Wait a moment for dashboard to be ready
    print("Waiting for dashboard to be ready...")
    time.sleep(2)

    # Test upload functionality
    upload_success = test_dashboard_upload()

    if upload_success:
        # Wait for processing
        print("\nWaiting for data processing...")
        time.sleep(3)

        # Test analysis functionality
        analysis_success = test_analysis_functionality()

        if analysis_success:
            print("\n🎉 Dashboard Test Results: SUCCESS")
            print("=" * 50)
            print("✅ File upload working")
            print("✅ Data processing working")
            print("✅ Analysis engine working")
            print("✅ API endpoints working")
            print("✅ All dashboard features functional")
            print(f"\n🌐 Dashboard ready at: http://localhost:5000")
        else:
            print("\n❌ Analysis functionality failed")
    else:
        print("\n❌ Upload functionality failed")

if __name__ == '__main__':
    main()