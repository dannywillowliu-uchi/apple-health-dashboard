#!/usr/bin/env python3
"""
Apple Health Data Analyzer
Main entry point for analyzing Apple Health export data and generating professional reports.
"""

import argparse
import sys
from pathlib import Path
from datetime import datetime
import json

from src.data_parser import HealthDataParser
from src.analyzer import HealthDataAnalyzer
from src.visualizer import HealthDataVisualizer
from src.insights import HealthInsightsEngine
from src.report_generator import HealthReportGenerator


def main():
    parser = argparse.ArgumentParser(
        description='Analyze Apple Health data and generate professional health reports',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --xml export.xml --output report.html
  python main.py --csv csv_directory/ --output report.pdf --language zh
  python main.py --xml export.xml --life-events events.json --no-sample
        """
    )

    parser.add_argument('--xml', type=str, help='Path to Apple Health XML export file')
    parser.add_argument('--csv', type=str, help='Path to directory containing CSV files from Health Auto Export app')
    parser.add_argument('--output', type=str, default='health_report.html',
                       help='Output file path (default: health_report.html)')
    parser.add_argument('--format', choices=['html', 'pdf'], default='html',
                       help='Output format (default: html)')
    parser.add_argument('--language', choices=['en', 'zh'], default='en',
                       help='Report language (default: en)')
    parser.add_argument('--life-events', type=str,
                       help='Path to JSON file containing life events')
    parser.add_argument('--no-sample', action='store_true',
                       help='Disable data sampling (use full dataset)')
    parser.add_argument('--z-threshold', type=float, default=2.0,
                       help='Z-score threshold for anomaly detection (default: 2.0)')
    parser.add_argument('--save-processed', type=str,
                       help='Directory to save processed data as CSV files')
    parser.add_argument('--save-visualizations', type=str,
                       help='Directory to save visualization images')

    args = parser.parse_args()

    if not args.xml and not args.csv:
        print("Error: Must specify either --xml or --csv input")
        parser.print_help()
        sys.exit(1)

    try:
        print(" Apple Health Data Analyzer")
        print("=" * 40)

        print(" Parsing health data...")
        parser_instance = HealthDataParser(sample_data=not args.no_sample)

        if args.xml:
            data = parser_instance.parse_xml(args.xml)
        else:
            data = parser_instance.parse_csv(args.csv)

        if not data:
            print("❌ No data found in the specified input")
            sys.exit(1)

        print(f"✅ Successfully parsed {len(data)} metrics")

        life_events = None
        if args.life_events:
            print("📅 Loading life events...")
            life_events = parser_instance.load_life_events(args.life_events)

        print(" Analyzing health data...")
        analyzer = HealthDataAnalyzer(data)
        analysis_results = analyzer.analyze_all()

        if life_events is not None and not life_events.empty:
            print(" Analyzing life events impact...")
            impact_analysis = analyzer.analyze_life_events_impact(life_events)
            analysis_results['life_events_impact'] = impact_analysis

        print("🧠 Generating health insights...")
        insights_engine = HealthInsightsEngine(language=args.language)
        insights = insights_engine.generate_insights(
            data, analysis_results, parser_instance.metadata
        )
        recommendations = insights_engine.generate_recommendations()

        print(" Creating visualizations...")
        visualizer = HealthDataVisualizer()
        visualizations = visualizer.create_all_visualizations(
            data, analysis_results, life_events
        )

        if args.save_visualizations:
            print(f" Saving visualizations to {args.save_visualizations}...")
            visualizer.save_all_figures(Path(args.save_visualizations))

        print(f" Generating {args.format.upper()} report...")
        report_generator = HealthReportGenerator(language=args.language)

        report_content = report_generator.generate_report(
            data=data,
            analysis_results=analysis_results,
            insights=insights,
            recommendations=recommendations,
            visualizations=visualizations,
            metadata=parser_instance.metadata,
            output_format=args.format
        )

        print(f" Saving report to {args.output}...")
        report_generator.save_report(report_content, args.output, args.format)

        if args.save_processed:
            print(f" Saving processed data to {args.save_processed}...")
            parser_instance.save_processed_data(args.save_processed)

        print("\n Analysis Summary:")
        print("-" * 20)
        summary_stats = insights_engine.get_summary_statistics(insights)
        print(f"Total Insights: {summary_stats['total_insights']}")
        print(f"Critical Issues: {summary_stats['critical_issues']}")
        print(f"Warnings: {summary_stats['warnings']}")
        print(f"Positive Findings: {summary_stats['positive_findings']}")
        print(f"Action Items: {summary_stats['action_items']}")
        print(f"Recommendations: {len(recommendations)}")

        print(f"\n✅ Analysis complete! Report saved to: {args.output}")

        if insights:
            print("\n Key Insights Preview:")
            print("-" * 25)
            for insight in insights[:3]:
                icon = "" if insight['severity'] == 'critical' else "" if insight['severity'] == 'warning' else ""
                print(f"{icon} {insight['title']}")

        if recommendations:
            print("\n Top Recommendations:")
            print("-" * 23)
            for rec in recommendations[:3]:
                priority_icon = "" if rec['priority'] == 'critical' else "" if rec['priority'] == 'high' else "ℹ"
                print(f"{priority_icon} {rec['title']}")

        print(f"\n For detailed analysis, open: {args.output}")

    except FileNotFoundError as e:
        print(f"❌ File not found: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error during analysis: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


def create_sample_life_events():
    """Create a sample life events JSON file for demonstration"""
    sample_events = [
        {
            "date": "2023-03-15",
            "name": "Started New Job",
            "category": "stress",
            "description": "Changed careers to a more demanding position"
        },
        {
            "date": "2023-06-01",
            "name": "Vacation in Europe",
            "category": "lifestyle",
            "description": "Two-week relaxing vacation"
        },
        {
            "date": "2023-08-10",
            "name": "Marathon Training Start",
            "category": "exercise",
            "description": "Began intensive marathon training program"
        },
        {
            "date": "2023-10-15",
            "name": "Flu Illness",
            "category": "medical",
            "description": "Had flu for one week"
        },
        {
            "date": "2023-12-01",
            "name": "Moved House",
            "category": "stress",
            "description": "Relocated to new city"
        }
    ]

    with open('examples/sample_life_events.json', 'w') as f:
        json.dump(sample_events, f, indent=2)

    print(" Sample life events file created at: examples/sample_life_events.json")


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--create-sample-events':
        Path('examples').mkdir(exist_ok=True)
        create_sample_life_events()
    else:
        main()