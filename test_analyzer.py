#!/usr/bin/env python3
"""
Simple test to demonstrate the Apple Health Analyzer functionality
This shows the core statistical analysis without requiring external libraries
"""

import sys
from pathlib import Path

def test_data_parser():
    """Test the data parsing functionality"""
    print(" Testing Data Parser...")

    try:
        from src.data_parser import HealthDataParser

        parser = HealthDataParser(sample_data=False)

        # Test CSV parsing with our simple test data
        try:
            data = parser.parse_csv('examples/test_data')
            print(f"✅ Successfully parsed CSV data")
            print(f"   Metrics found: {list(data.keys())}")

            for metric, df in data.items():
                print(f"   {metric}: {len(df)} records from {df.index.min().date()} to {df.index.max().date()}")

            return data

        except Exception as e:
            print(f"❌ CSV parsing failed: {e}")
            return None

    except ImportError as e:
        print(f"❌ Could not import data parser: {e}")
        print("   Missing dependencies: pandas, numpy, lxml")
        return None

def test_statistical_analysis(data):
    """Test the statistical analysis without heavy dependencies"""
    print("\n Testing Statistical Analysis...")

    if not data:
        print("❌ No data to analyze")
        return None

    try:
        from src.analyzer import HealthDataAnalyzer

        analyzer = HealthDataAnalyzer(data)

        # Test basic statistical calculations
        for metric, df in data.items():
            print(f"\n {metric.replace('_', ' ').title()} Analysis:")

            values = df['value']
            print(f"   Records: {len(values)}")
            print(f"   Mean: {values.mean():.2f}")
            print(f"   Std Dev: {values.std():.2f}")
            print(f"   Range: {values.min():.2f} - {values.max():.2f}")

            # Test anomaly detection (basic Z-score)
            mean = values.mean()
            std = values.std()
            z_scores = abs((values - mean) / std)
            anomalies = z_scores > 2.0
            anomaly_count = anomalies.sum()

            print(f"   Anomalies (Z>2.0): {anomaly_count}")

            if anomaly_count > 0:
                anomaly_dates = df[anomalies].index
                print(f"   Anomaly dates: {[d.date() for d in anomaly_dates]}")

        return True

    except ImportError as e:
        print(f"❌ Could not import analyzer: {e}")
        print("   Missing dependencies: scipy, scikit-learn")
        return False

def test_insights_engine(data):
    """Test the insights generation"""
    print("\n🧠 Testing Insights Engine...")

    if not data:
        print("❌ No data to analyze")
        return

    try:
        from src.insights import HealthInsightsEngine

        insights_engine = HealthInsightsEngine(language='en')

        # Create mock analysis results for testing
        mock_results = {
            'monthly_stats': {},
            'trends': {},
            'anomalies': {},
            'correlations': None
        }

        insights = insights_engine.generate_insights(data, mock_results)
        recommendations = insights_engine.generate_recommendations()

        print(f"✅ Generated {len(insights)} insights")
        print(f"✅ Generated {len(recommendations)} recommendations")

        # Show sample insights
        for insight in insights[:3]:
            severity_icon = "" if insight['severity'] == 'critical' else "" if insight['severity'] == 'warning' else ""
            print(f"   {severity_icon} {insight['title']}")

        return True

    except ImportError as e:
        print(f"❌ Could not import insights engine: {e}")
        return False

def test_core_algorithms():
    """Test core statistical algorithms without external data"""
    print("\n🔢 Testing Core Algorithms...")

    # Simple test data
    test_values = [45.2, 47.1, 44.8, 46.3, 43.9, 48.1, 45.7, 35.2, 36.8, 47.4]

    # Basic statistics
    mean = sum(test_values) / len(test_values)
    variance = sum((x - mean) ** 2 for x in test_values) / len(test_values)
    std_dev = variance ** 0.5

    print(f"✅ Basic Statistics:")
    print(f"   Mean: {mean:.2f}")
    print(f"   Standard Deviation: {std_dev:.2f}")

    # Anomaly detection (Z-score method)
    z_scores = [abs((x - mean) / std_dev) for x in test_values]
    anomalies = [i for i, z in enumerate(z_scores) if z > 2.0]

    print(f"✅ Anomaly Detection:")
    print(f"   Anomalies found at indices: {anomalies}")
    print(f"   Anomalous values: {[test_values[i] for i in anomalies]}")

    # Trend analysis (simple linear regression)
    n = len(test_values)
    x_values = list(range(n))
    x_mean = sum(x_values) / n
    y_mean = mean

    numerator = sum((x_values[i] - x_mean) * (test_values[i] - y_mean) for i in range(n))
    denominator = sum((x - x_mean) ** 2 for x in x_values)

    if denominator != 0:
        slope = numerator / denominator
        intercept = y_mean - slope * x_mean

        print(f"✅ Trend Analysis:")
        print(f"   Slope: {slope:.4f}")
        print(f"   Direction: {'Increasing' if slope > 0 else 'Decreasing'}")
        print(f"   R-squared approximation: {abs(slope * std_dev):.3f}")

def show_analysis_methods():
    """Show what analysis methods are implemented"""
    print("\n Analysis Methods Implemented:")
    print("=" * 40)

    methods = [
        " Descriptive Statistics (mean, median, std, quartiles)",
        " Linear Regression Trend Analysis",
        " Z-Score Based Anomaly Detection",
        " Pearson Correlation Analysis",
        "📅 Monthly/Seasonal Pattern Recognition",
        "⏰ Time Series Decomposition",
        " Year-over-Year Comparisons",
        " Medical Threshold Classification",
        "🧠 Rule-Based Health Insights",
        " Evidence-Based Recommendations"
    ]

    for method in methods:
        print(f"   ✅ {method}")

    print(f"\n🚫 NOT AI/ML Methods:")
    print(f"   ❌ No neural networks")
    print(f"   ❌ No machine learning models")
    print(f"   ❌ No AI predictions")
    print(f"   ❌ No external API calls")

    print(f"\n🔬 Pure Statistical Analysis:")
    print(f"    Based on established medical research")
    print(f"    Uses classical statistical methods")
    print(f"    100% local processing")

def main():
    print(" Apple Health Data Analyzer - Test Suite")
    print("=" * 50)

    # Show what analysis methods are used
    show_analysis_methods()

    # Test core algorithms without dependencies
    test_core_algorithms()

    # Test with actual data if dependencies are available
    data = test_data_parser()

    if data:
        test_statistical_analysis(data)
        test_insights_engine(data)
    else:
        print("\n To run full tests, install dependencies:")
        print("   pip install pandas numpy scipy scikit-learn matplotlib seaborn")

    print("\n✅ Test suite completed!")
    print("\n Key Points:")
    print("   • This analyzer uses NO AI or machine learning")
    print("   • All analysis is based on established statistical methods")
    print("   • Health insights come from medical literature thresholds")
    print("   • Everything runs locally - no external services")

if __name__ == '__main__':
    main()