import pandas as pd
import numpy as np
from jinja2 import Environment, FileSystemLoader, Template
import pdfkit
import base64
from io import BytesIO
from datetime import datetime
from typing import Dict, List, Any, Optional
from pathlib import Path
import json


class HealthReportGenerator:

    def __init__(self, template_dir: str = 'templates', language: str = 'en'):
        self.template_dir = Path(template_dir)
        self.language = language
        self.env = Environment(loader=FileSystemLoader(str(self.template_dir)))
        self.translations = self._load_translations()

    def _load_translations(self) -> Dict:
        translation_file = Path('config/translations.json')
        if translation_file.exists():
            with open(translation_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            return self._get_default_translations()

    def _get_default_translations(self) -> Dict:
        return {
            'en': {
                'title': 'Apple Health Data Analysis Report',
                'executive_summary': 'Executive Summary',
                'key_metrics': 'Key Metrics Dashboard',
                'trend_analysis': 'Trend Analysis',
                'anomaly_detection': 'Anomaly Detection Results',
                'correlation_analysis': 'Correlation Analysis',
                'insights': 'Health Insights',
                'recommendations': 'Recommendations',
                'disclaimer': 'Medical Disclaimer'
            },
            'zh': {
                'title': '苹果健康数据分析报告',
                'executive_summary': '执行摘要',
                'key_metrics': '关键指标仪表板',
                'trend_analysis': '趋势分析',
                'anomaly_detection': '异常检测结果',
                'correlation_analysis': '相关性分析',
                'insights': '健康洞察',
                'recommendations': '建议',
                'disclaimer': '医疗免责声明'
            }
        }

    def generate_report(self, data: Dict[str, pd.DataFrame],
                       analysis_results: Dict[str, Any],
                       insights: List[Dict],
                       recommendations: List[Dict],
                       visualizations: Dict[str, Any],
                       metadata: Optional[Dict] = None,
                       output_format: str = 'html') -> str:
        print(f"Generating {output_format.upper()} report...")

        report_data = self._prepare_report_data(
            data, analysis_results, insights, recommendations, visualizations, metadata
        )

        template_name = f'report_template_{self.language}.html' if self.language == 'zh' else 'report_template.html'

        try:
            template = self.env.get_template(template_name)
        except:
            template = self._create_default_template()

        html_content = template.render(**report_data)

        if output_format == 'html':
            return html_content
        elif output_format == 'pdf':
            return self._convert_to_pdf(html_content)
        else:
            raise ValueError(f"Unsupported output format: {output_format}")

    def _prepare_report_data(self, data: Dict[str, pd.DataFrame],
                           analysis_results: Dict[str, Any],
                           insights: List[Dict],
                           recommendations: List[Dict],
                           visualizations: Dict[str, Any],
                           metadata: Optional[Dict]) -> Dict:
        report_data = {
            'title': self.translations[self.language]['title'],
            'generation_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'language': self.language,
            'translations': self.translations[self.language],
            'executive_summary': self._create_executive_summary(data, insights),
            'key_metrics': self._create_key_metrics_dashboard(data, analysis_results),
            'trends': analysis_results.get('trends', {}),
            'anomalies': analysis_results.get('anomalies', {}),
            'correlations': self._prepare_correlation_data(analysis_results.get('correlations')),
            'insights': self._categorize_insights(insights),
            'recommendations': self._categorize_recommendations(recommendations),
            'visualizations': self._encode_visualizations(visualizations),
            'data_quality': self._assess_data_quality(data),
            'metadata': metadata or {},
            'disclaimer': self._get_medical_disclaimer()
        }

        return report_data

    def _create_executive_summary(self, data: Dict[str, pd.DataFrame], insights: List[Dict]) -> Dict:
        total_records = sum(len(df) for df in data.values())
        date_range = self._get_date_range(data)

        critical_issues = [i for i in insights if i['severity'] == 'critical']
        warnings = [i for i in insights if i['severity'] == 'warning']
        positive_findings = [i for i in insights if i['severity'] == 'positive']

        summary = {
            'total_records': f"{total_records:,}",
            'date_range': date_range,
            'metrics_analyzed': len(data),
            'critical_issues': len(critical_issues),
            'warnings': len(warnings),
            'positive_findings': len(positive_findings),
            'key_findings': self._extract_key_findings(insights)
        }

        return summary

    def _create_key_metrics_dashboard(self, data: Dict[str, pd.DataFrame],
                                    analysis_results: Dict[str, Any]) -> List[Dict]:
        dashboard = []

        priority_metrics = ['heart_rate_variability', 'resting_heart_rate', 'vo2_max',
                          'exercise_time', 'sleep_analysis', 'steps']

        for metric in priority_metrics:
            if metric in data and not data[metric].empty:
                df = data[metric]
                current_value = df['value'].tail(7).mean()
                monthly_avg = df['value'].tail(30).mean()

                trend_info = {}
                if 'trends' in analysis_results and metric in analysis_results['trends']:
                    trend = analysis_results['trends'][metric]
                    trend_info = {
                        'direction': trend['direction'],
                        'percent_change': trend['percent_change'],
                        'significance': trend['significance']
                    }

                dashboard.append({
                    'metric': metric,
                    'display_name': self._format_metric_name(metric),
                    'current_value': f"{current_value:.1f}",
                    'monthly_average': f"{monthly_avg:.1f}",
                    'unit': self._get_metric_unit(metric),
                    'trend': trend_info,
                    'status': self._assess_metric_status(metric, current_value)
                })

        return dashboard

    def _prepare_correlation_data(self, correlations: Optional[pd.DataFrame]) -> Dict:
        if correlations is None or correlations.empty:
            return {}

        strong_correlations = []
        for i in range(len(correlations)):
            for j in range(i+1, len(correlations)):
                corr_value = correlations.iloc[i, j]
                if abs(corr_value) > 0.5:
                    strong_correlations.append({
                        'metric1': self._format_metric_name(correlations.index[i]),
                        'metric2': self._format_metric_name(correlations.columns[j]),
                        'correlation': f"{corr_value:.2f}",
                        'strength': self._classify_correlation_strength(abs(corr_value)),
                        'direction': 'positive' if corr_value > 0 else 'negative'
                    })

        strong_correlations.sort(key=lambda x: abs(float(x['correlation'])), reverse=True)

        return {
            'matrix': correlations.round(2).to_dict(),
            'strong_correlations': strong_correlations[:10]
        }

    def _categorize_insights(self, insights: List[Dict]) -> Dict:
        categorized = {
            'critical': [i for i in insights if i['severity'] == 'critical'],
            'warnings': [i for i in insights if i['severity'] == 'warning'],
            'positive': [i for i in insights if i['severity'] == 'positive'],
            'informational': [i for i in insights if i['severity'] == 'info']
        }
        return categorized

    def _categorize_recommendations(self, recommendations: List[Dict]) -> Dict:
        categorized = {
            'critical': [r for r in recommendations if r['priority'] == 'critical'],
            'high': [r for r in recommendations if r['priority'] == 'high'],
            'medium': [r for r in recommendations if r['priority'] == 'medium'],
            'low': [r for r in recommendations if r['priority'] == 'low']
        }
        return categorized

    def _encode_visualizations(self, visualizations: Dict[str, Any]) -> Dict:
        encoded = {}

        for name, fig in visualizations.items():
            if hasattr(fig, 'savefig'):
                buffer = BytesIO()
                fig.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
                buffer.seek(0)
                image_base64 = base64.b64encode(buffer.getvalue()).decode()
                encoded[name] = f"data:image/png;base64,{image_base64}"
                buffer.close()

        return encoded

    def _assess_data_quality(self, data: Dict[str, pd.DataFrame]) -> Dict:
        quality_metrics = {}

        for metric, df in data.items():
            if not df.empty:
                completeness = (df['value'].notna().sum() / len(df)) * 100
                date_range_days = (df.index.max() - df.index.min()).days
                frequency = len(df) / max(date_range_days, 1)

                quality_metrics[metric] = {
                    'completeness': f"{completeness:.1f}%",
                    'total_records': len(df),
                    'date_range_days': date_range_days,
                    'average_frequency': f"{frequency:.2f} records/day"
                }

        return quality_metrics

    def _get_date_range(self, data: Dict[str, pd.DataFrame]) -> str:
        all_dates = []
        for df in data.values():
            if not df.empty:
                all_dates.extend([df.index.min(), df.index.max()])

        if all_dates:
            min_date = min(all_dates)
            max_date = max(all_dates)
            return f"{min_date.strftime('%Y-%m-%d')} to {max_date.strftime('%Y-%m-%d')}"
        return "No data available"

    def _extract_key_findings(self, insights: List[Dict]) -> List[str]:
        key_findings = []

        critical_insights = [i for i in insights if i['severity'] == 'critical']
        for insight in critical_insights[:3]:
            key_findings.append(insight['title'])

        positive_insights = [i for i in insights if i['severity'] == 'positive']
        for insight in positive_insights[:2]:
            key_findings.append(insight['title'])

        return key_findings

    def _assess_metric_status(self, metric: str, value: float) -> str:
        thresholds = {
            'heart_rate_variability': {'good': 50, 'warning': 40},
            'resting_heart_rate': {'good': 70, 'warning': 80},
            'vo2_max': {'good': 40, 'warning': 30},
            'blood_oxygen': {'good': 95, 'warning': 90}
        }

        if metric in thresholds:
            if value >= thresholds[metric]['good']:
                return 'good'
            elif value >= thresholds[metric]['warning']:
                return 'warning'
            else:
                return 'critical'

        return 'unknown'

    def _classify_correlation_strength(self, abs_corr: float) -> str:
        if abs_corr >= 0.8:
            return 'very strong'
        elif abs_corr >= 0.6:
            return 'strong'
        elif abs_corr >= 0.4:
            return 'moderate'
        else:
            return 'weak'

    def _format_metric_name(self, metric: str) -> str:
        name_mapping = {
            'heart_rate_variability': 'Heart Rate Variability',
            'resting_heart_rate': 'Resting Heart Rate',
            'walking_heart_rate': 'Walking Heart Rate',
            'respiratory_rate': 'Respiratory Rate',
            'vo2_max': 'VO2 Max',
            'exercise_time': 'Exercise Time',
            'distance_walking_running': 'Walking/Running Distance',
            'active_energy': 'Active Energy',
            'basal_energy': 'Basal Energy',
            'time_in_daylight': 'Time in Daylight',
            'environmental_noise': 'Environmental Noise',
            'steps': 'Steps',
            'blood_oxygen': 'Blood Oxygen',
            'sleep_analysis': 'Sleep'
        }
        return name_mapping.get(metric, metric.replace('_', ' ').title())

    def _get_metric_unit(self, metric: str) -> str:
        unit_mapping = {
            'heart_rate_variability': 'ms',
            'resting_heart_rate': 'bpm',
            'walking_heart_rate': 'bpm',
            'respiratory_rate': 'breaths/min',
            'vo2_max': 'mL/kg/min',
            'exercise_time': 'minutes',
            'distance_walking_running': 'km',
            'active_energy': 'kcal',
            'basal_energy': 'kcal',
            'time_in_daylight': 'minutes',
            'environmental_noise': 'dB',
            'steps': 'count',
            'blood_oxygen': '%',
            'sleep_analysis': 'hours'
        }
        return unit_mapping.get(metric, 'value')

    def _get_medical_disclaimer(self) -> str:
        if self.language == 'zh':
            return """
            本报告仅用于信息目的，不构成医疗建议。所有健康数据分析结果应与合格的医疗专业人员讨论。
            如有健康问题或疑虑，请咨询医生。本分析不能替代专业医疗诊断或治疗。
            """
        else:
            return """
            This report is for informational purposes only and does not constitute medical advice.
            All health data analysis results should be discussed with qualified healthcare professionals.
            Please consult a physician for any health concerns or questions. This analysis is not a
            substitute for professional medical diagnosis or treatment.
            """

    def _create_default_template(self) -> Template:
        default_template = """
<!DOCTYPE html>
<html lang="{{ language }}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }}</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; line-height: 1.6; }
        .header { text-align: center; margin-bottom: 40px; }
        .section { margin-bottom: 40px; }
        .metric-card { border: 1px solid #ddd; padding: 20px; margin: 10px 0; border-radius: 5px; }
        .insight { padding: 15px; margin: 10px 0; border-radius: 5px; }
        .critical { background-color: #ffebee; border-left: 5px solid #f44336; }
        .warning { background-color: #fff3e0; border-left: 5px solid #ff9800; }
        .positive { background-color: #e8f5e8; border-left: 5px solid #4caf50; }
        .chart { text-align: center; margin: 20px 0; }
        table { width: 100%; border-collapse: collapse; margin: 20px 0; }
        th, td { border: 1px solid #ddd; padding: 12px; text-align: left; }
        th { background-color: #f5f5f5; }
    </style>
</head>
<body>
    <div class="header">
        <h1>{{ title }}</h1>
        <p>Generated on {{ generation_date }}</p>
    </div>

    <div class="section">
        <h2>{{ translations.executive_summary }}</h2>
        <div class="metric-card">
            <p><strong>Analysis Period:</strong> {{ executive_summary.date_range }}</p>
            <p><strong>Total Records:</strong> {{ executive_summary.total_records }}</p>
            <p><strong>Metrics Analyzed:</strong> {{ executive_summary.metrics_analyzed }}</p>
            <p><strong>Critical Issues:</strong> {{ executive_summary.critical_issues }}</p>
            <p><strong>Warnings:</strong> {{ executive_summary.warnings }}</p>
            <p><strong>Positive Findings:</strong> {{ executive_summary.positive_findings }}</p>
        </div>
    </div>

    <div class="section">
        <h2>{{ translations.insights }}</h2>
        {% for insight in insights.critical %}
        <div class="insight critical">
            <h4>{{ insight.title }}</h4>
            <p>{{ insight.description }}</p>
        </div>
        {% endfor %}

        {% for insight in insights.warnings %}
        <div class="insight warning">
            <h4>{{ insight.title }}</h4>
            <p>{{ insight.description }}</p>
        </div>
        {% endfor %}

        {% for insight in insights.positive %}
        <div class="insight positive">
            <h4>{{ insight.title }}</h4>
            <p>{{ insight.description }}</p>
        </div>
        {% endfor %}
    </div>

    <div class="section">
        <h2>{{ translations.recommendations }}</h2>
        {% for rec in recommendations.critical %}
        <div class="insight critical">
            <h4>{{ rec.title }} (Critical Priority)</h4>
            <p>{{ rec.description }}</p>
            <small><em>Expected Impact: {{ rec.expected_impact }}</em></small>
        </div>
        {% endfor %}

        {% for rec in recommendations.high %}
        <div class="insight warning">
            <h4>{{ rec.title }} (High Priority)</h4>
            <p>{{ rec.description }}</p>
            <small><em>Expected Impact: {{ rec.expected_impact }}</em></small>
        </div>
        {% endfor %}
    </div>

    <div class="section">
        <h2>{{ translations.disclaimer }}</h2>
        <p><em>{{ disclaimer }}</em></p>
    </div>
</body>
</html>
        """
        return Template(default_template)

    def _convert_to_pdf(self, html_content: str) -> str:
        options = {
            'page-size': 'A4',
            'margin-top': '0.75in',
            'margin-right': '0.75in',
            'margin-bottom': '0.75in',
            'margin-left': '0.75in',
            'encoding': "UTF-8",
            'no-outline': None,
            'enable-local-file-access': None
        }

        try:
            pdf = pdfkit.from_string(html_content, False, options=options)
            return pdf
        except Exception as e:
            print(f"PDF conversion failed: {e}")
            print("Returning HTML content instead")
            return html_content

    def save_report(self, content: str, output_path: str, format_type: str = 'html') -> None:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        if format_type == 'pdf' and isinstance(content, bytes):
            with open(output_path, 'wb') as f:
                f.write(content)
        else:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(content)

        print(f"Report saved to: {output_path}")