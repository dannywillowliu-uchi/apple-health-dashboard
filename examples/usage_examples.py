#!/usr/bin/env python3
"""
Usage examples for the Apple Health Data Analyzer
These examples demonstrate how to use the different components programmatically.
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from src.data_parser import HealthDataParser
from src.analyzer import HealthDataAnalyzer
from src.visualizer import HealthDataVisualizer
from src.insights import HealthInsightsEngine
from src.report_generator import HealthReportGenerator


def example_basic_analysis():
    """Basic example of parsing and analyzing health data"""
    print("=== Basic Analysis Example ===")

    parser = HealthDataParser(sample_data=True)

    try:
        data = parser.parse_xml('path/to/export.xml')
        print(f"Loaded {len(data)} metrics")

        analyzer = HealthDataAnalyzer(data)
        results = analyzer.analyze_all()

        print("Analysis complete!")
        print(f"Found trends for {len(results['trends'])} metrics")
        print(f"Detected anomalies in {len(results['anomalies'])} metrics")

    except FileNotFoundError:
        print("Example file not found - this is just a demonstration")


def example_csv_parsing():
    """Example of parsing CSV files from Health Auto Export app"""
    print("=== CSV Parsing Example ===")

    parser = HealthDataParser(sample_data=False)

    try:
        data = parser.parse_csv('path/to/csv/directory')

        summary = parser.get_summary()
        print("Data Summary:")
        print(summary.to_string())

    except FileNotFoundError:
        print("Example directory not found - this is just a demonstration")


def example_custom_analysis():
    """Example of customizing the analysis process"""
    print("=== Custom Analysis Example ===")

    parser = HealthDataParser()

    try:
        data = parser.parse_xml('path/to/export.xml')

        analyzer = HealthDataAnalyzer(data)

        monthly_stats = analyzer.calculate_monthly_statistics()
        trends = analyzer.calculate_trends()
        anomalies = analyzer.detect_anomalies(z_threshold=2.5)  # Custom threshold
        correlations = analyzer.calculate_correlations()

        print("Custom analysis components completed")

        for metric in data.keys():
            summary = analyzer.get_metric_summary(metric)
            print(f"{metric}: {summary}")

    except FileNotFoundError:
        print("Example file not found - this is just a demonstration")


def example_visualization():
    """Example of creating custom visualizations"""
    print("=== Visualization Example ===")

    parser = HealthDataParser()

    try:
        data = parser.parse_xml('path/to/export.xml')

        analyzer = HealthDataAnalyzer(data)
        results = analyzer.analyze_all()

        visualizer = HealthDataVisualizer()

        visualizer.plot_monthly_trends(data, results['monthly_stats'])
        visualizer.plot_correlation_heatmap(results['correlations'])
        visualizer.plot_anomalies(data, results['anomalies'])

        visualizer.save_all_figures(Path('output/visualizations'))

        print("Visualizations saved")

    except FileNotFoundError:
        print("Example file not found - this is just a demonstration")


def example_insights_generation():
    """Example of generating health insights and recommendations"""
    print("=== Insights Generation Example ===")

    parser = HealthDataParser()

    try:
        data = parser.parse_xml('path/to/export.xml')

        analyzer = HealthDataAnalyzer(data)
        results = analyzer.analyze_all()

        insights_engine = HealthInsightsEngine(language='en')
        insights = insights_engine.generate_insights(data, results)
        recommendations = insights_engine.generate_recommendations()

        print(f"Generated {len(insights)} insights")
        print(f"Generated {len(recommendations)} recommendations")

        summary_stats = insights_engine.get_summary_statistics(insights)
        print("Insight Summary:")
        for key, value in summary_stats.items():
            print(f"  {key}: {value}")

    except FileNotFoundError:
        print("Example file not found - this is just a demonstration")


def example_life_events_analysis():
    """Example of analyzing life events impact"""
    print("=== Life Events Analysis Example ===")

    parser = HealthDataParser()

    try:
        data = parser.parse_xml('path/to/export.xml')
        life_events = parser.load_life_events('examples/sample_life_events.json')

        analyzer = HealthDataAnalyzer(data)
        impact_analysis = analyzer.analyze_life_events_impact(life_events, window_days=30)

        print(f"Analyzed impact of {len(life_events)} life events")

        for event_key, event_data in impact_analysis.items():
            print(f"\nEvent: {event_data['name']} ({event_data['date'].date()})")
            for metric, impact in event_data['impacts'].items():
                if impact['significant']:
                    print(f"  {metric}: {impact['percent_change']:.1f}% change (p={impact['p_value']:.3f})")

    except FileNotFoundError:
        print("Sample life events file not found")


def example_report_generation():
    """Example of generating a complete report"""
    print("=== Report Generation Example ===")

    parser = HealthDataParser()

    try:
        data = parser.parse_xml('path/to/export.xml')
        life_events = parser.load_life_events('examples/sample_life_events.json')

        analyzer = HealthDataAnalyzer(data)
        results = analyzer.analyze_all()

        if not life_events.empty:
            results['life_events_impact'] = analyzer.analyze_life_events_impact(life_events)

        insights_engine = HealthInsightsEngine(language='en')
        insights = insights_engine.generate_insights(data, results, parser.metadata)
        recommendations = insights_engine.generate_recommendations()

        visualizer = HealthDataVisualizer()
        visualizations = visualizer.create_all_visualizations(data, results, life_events)

        report_generator = HealthReportGenerator(language='en')

        html_report = report_generator.generate_report(
            data=data,
            analysis_results=results,
            insights=insights,
            recommendations=recommendations,
            visualizations=visualizations,
            metadata=parser.metadata,
            output_format='html'
        )

        report_generator.save_report(html_report, 'example_report.html', 'html')

        print("Complete report generated: example_report.html")

    except FileNotFoundError:
        print("Example files not found - this is just a demonstration")


def example_bilingual_report():
    """Example of generating a Chinese report"""
    print("=== Bilingual Report Example ===")

    parser = HealthDataParser()

    try:
        data = parser.parse_xml('path/to/export.xml')

        analyzer = HealthDataAnalyzer(data)
        results = analyzer.analyze_all()

        insights_engine = HealthInsightsEngine(language='zh')
        insights = insights_engine.generate_insights(data, results)
        recommendations = insights_engine.generate_recommendations()

        visualizer = HealthDataVisualizer()
        visualizations = visualizer.create_all_visualizations(data, results)

        report_generator = HealthReportGenerator(language='zh')

        html_report = report_generator.generate_report(
            data=data,
            analysis_results=results,
            insights=insights,
            recommendations=recommendations,
            visualizations=visualizations,
            output_format='html'
        )

        report_generator.save_report(html_report, 'example_report_zh.html', 'html')

        print("Chinese report generated: example_report_zh.html")

    except FileNotFoundError:
        print("Example file not found - this is just a demonstration")


if __name__ == '__main__':
    print("Apple Health Data Analyzer - Usage Examples")
    print("=" * 50)

    examples = [
        example_basic_analysis,
        example_csv_parsing,
        example_custom_analysis,
        example_visualization,
        example_insights_generation,
        example_life_events_analysis,
        example_report_generation,
        example_bilingual_report
    ]

    for example in examples:
        try:
            example()
            print()
        except Exception as e:
            print(f"Example failed: {e}")
            print()

    print("All examples completed!")
    print("\nNote: Most examples will show 'file not found' messages")
    print("because they reference sample data paths. Replace with your")
    print("actual Apple Health export file paths to run real analyses.")