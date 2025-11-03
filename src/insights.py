import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional
from datetime import datetime, timedelta


class HealthInsightsEngine:

    def __init__(self, language: str = 'en'):
        self.language = language
        self.thresholds = self._load_thresholds()
        self.insights = []
        self.recommendations = []

    def _load_thresholds(self) -> Dict:
        return {
            'heart_rate_variability': {
                'low': 40,
                'moderate': 50,
                'good': 60,
                'excellent': 70
            },
            'resting_heart_rate': {
                'athletic': 60,
                'normal': 70,
                'elevated': 80,
                'high': 90
            },
            'vo2_max': {
                'male': {
                    '20-29': {'poor': 35, 'fair': 40, 'good': 45, 'excellent': 50},
                    '30-39': {'poor': 33, 'fair': 38, 'good': 43, 'excellent': 48},
                    '40-49': {'poor': 31, 'fair': 36, 'good': 41, 'excellent': 46},
                    '50-59': {'poor': 29, 'fair': 34, 'good': 39, 'excellent': 44},
                    '60+': {'poor': 27, 'fair': 32, 'good': 37, 'excellent': 42}
                },
                'female': {
                    '20-29': {'poor': 30, 'fair': 35, 'good': 40, 'excellent': 45},
                    '30-39': {'poor': 28, 'fair': 33, 'good': 38, 'excellent': 43},
                    '40-49': {'poor': 26, 'fair': 31, 'good': 36, 'excellent': 41},
                    '50-59': {'poor': 24, 'fair': 29, 'good': 34, 'excellent': 39},
                    '60+': {'poor': 22, 'fair': 27, 'good': 32, 'excellent': 37}
                }
            },
            'blood_oxygen': {
                'normal': 95,
                'low': 90,
                'critical': 85
            },
            'exercise_time': {
                'weekly_minimum': 150,
                'weekly_optimal': 300
            },
            'steps': {
                'sedentary': 5000,
                'low_active': 7500,
                'active': 10000,
                'very_active': 12500
            }
        }

    def generate_insights(self, data: Dict[str, pd.DataFrame],
                         analysis_results: Dict[str, Any],
                         user_metadata: Optional[Dict] = None) -> List[Dict]:
        self.insights = []

        self._analyze_hrv_insights(data, analysis_results)
        self._analyze_resting_hr_insights(data, analysis_results)
        self._analyze_vo2max_insights(data, analysis_results, user_metadata)
        self._analyze_exercise_insights(data, analysis_results)
        self._analyze_sleep_insights(data, analysis_results)
        self._analyze_trend_insights(analysis_results)
        self._analyze_correlation_insights(analysis_results)
        self._analyze_anomaly_insights(analysis_results)

        return self.insights

    def generate_recommendations(self) -> List[Dict]:
        self.recommendations = []

        for insight in self.insights:
            if insight['severity'] in ['warning', 'critical']:
                recommendations = self._get_recommendations_for_insight(insight)
                self.recommendations.extend(recommendations)

        self.recommendations = self._prioritize_recommendations(self.recommendations)

        return self.recommendations

    def _analyze_hrv_insights(self, data: Dict[str, pd.DataFrame],
                             analysis_results: Dict[str, Any]) -> None:
        if 'heart_rate_variability' not in data:
            return

        hrv_data = data['heart_rate_variability']
        current_hrv = hrv_data['value'].tail(30).mean()
        overall_mean = hrv_data['value'].mean()

        thresholds = self.thresholds['heart_rate_variability']

        if current_hrv < thresholds['low']:
            self.insights.append({
                'metric': 'HRV',
                'type': 'health_status',
                'severity': 'critical',
                'title': 'Low Heart Rate Variability',
                'description': f'Your recent HRV average ({current_hrv:.1f}ms) is below the healthy threshold of {thresholds["low"]}ms, indicating potential stress or poor recovery.',
                'evidence': 'Low HRV is associated with increased stress, poor sleep quality, and reduced cardiovascular fitness.',
                'action_required': True
            })
        elif current_hrv < thresholds['moderate']:
            self.insights.append({
                'metric': 'HRV',
                'type': 'health_status',
                'severity': 'warning',
                'title': 'Below Average Heart Rate Variability',
                'description': f'Your recent HRV average ({current_hrv:.1f}ms) is below the optimal range.',
                'evidence': 'Moderate HRV suggests room for improvement in stress management and recovery.',
                'action_required': True
            })
        elif current_hrv > thresholds['excellent']:
            self.insights.append({
                'metric': 'HRV',
                'type': 'health_status',
                'severity': 'positive',
                'title': 'Excellent Heart Rate Variability',
                'description': f'Your recent HRV average ({current_hrv:.1f}ms) is excellent, indicating good cardiovascular health and stress resilience.',
                'evidence': 'High HRV is associated with better cardiovascular fitness and stress adaptation.',
                'action_required': False
            })

        if 'trends' in analysis_results and 'heart_rate_variability' in analysis_results['trends']:
            trend = analysis_results['trends']['heart_rate_variability']
            if trend['percent_change'] < -10:
                self.insights.append({
                    'metric': 'HRV',
                    'type': 'trend',
                    'severity': 'warning',
                    'title': 'Declining HRV Trend',
                    'description': f'Your HRV has decreased by {abs(trend["percent_change"]):.1f}% over the analysis period.',
                    'evidence': 'Declining HRV may indicate increasing stress or decreasing fitness.',
                    'action_required': True
                })

    def _analyze_resting_hr_insights(self, data: Dict[str, pd.DataFrame],
                                    analysis_results: Dict[str, Any]) -> None:
        if 'resting_heart_rate' not in data:
            return

        rhr_data = data['resting_heart_rate']
        current_rhr = rhr_data['value'].tail(30).mean()

        thresholds = self.thresholds['resting_heart_rate']

        if current_rhr < thresholds['athletic']:
            self.insights.append({
                'metric': 'RHR',
                'type': 'health_status',
                'severity': 'positive',
                'title': 'Athletic Resting Heart Rate',
                'description': f'Your resting heart rate ({current_rhr:.0f} bpm) is in the athletic range, indicating excellent cardiovascular fitness.',
                'evidence': 'Lower resting heart rate is associated with better cardiovascular efficiency.',
                'action_required': False
            })
        elif current_rhr > thresholds['elevated']:
            self.insights.append({
                'metric': 'RHR',
                'type': 'health_status',
                'severity': 'warning',
                'title': 'Elevated Resting Heart Rate',
                'description': f'Your resting heart rate ({current_rhr:.0f} bpm) is above normal range.',
                'evidence': 'Elevated RHR may indicate stress, dehydration, or reduced fitness.',
                'action_required': True
            })

    def _analyze_vo2max_insights(self, data: Dict[str, pd.DataFrame],
                                analysis_results: Dict[str, Any],
                                user_metadata: Optional[Dict]) -> None:
        if 'vo2_max' not in data:
            return

        vo2_data = data['vo2_max']
        current_vo2 = vo2_data['value'].tail(10).mean()

        age = 35
        gender = 'male'
        if user_metadata:
            if 'date_of_birth' in user_metadata.get('user', {}):
                try:
                    dob = pd.to_datetime(user_metadata['user']['date_of_birth'])
                    age = (datetime.now() - dob).days // 365
                except:
                    pass
            if 'biological_sex' in user_metadata.get('user', {}):
                gender = 'female' if 'female' in user_metadata['user']['biological_sex'].lower() else 'male'

        age_group = self._get_age_group(age)
        vo2_thresholds = self.thresholds['vo2_max'][gender].get(age_group, self.thresholds['vo2_max'][gender]['30-39'])

        if current_vo2 < vo2_thresholds['fair']:
            self.insights.append({
                'metric': 'VO2 Max',
                'type': 'fitness',
                'severity': 'warning',
                'title': 'Below Average VO2 Max',
                'description': f'Your VO2 Max ({current_vo2:.1f} mL/kg/min) is below average for your age and gender.',
                'evidence': 'VO2 Max is a key indicator of cardiovascular fitness and endurance capacity.',
                'action_required': True
            })
        elif current_vo2 > vo2_thresholds['excellent']:
            self.insights.append({
                'metric': 'VO2 Max',
                'type': 'fitness',
                'severity': 'positive',
                'title': 'Excellent VO2 Max',
                'description': f'Your VO2 Max ({current_vo2:.1f} mL/kg/min) is excellent for your age and gender.',
                'evidence': 'High VO2 Max indicates superior cardiovascular fitness.',
                'action_required': False
            })

    def _analyze_exercise_insights(self, data: Dict[str, pd.DataFrame],
                                  analysis_results: Dict[str, Any]) -> None:
        if 'exercise_time' not in data:
            return

        exercise_data = data['exercise_time']
        weekly_avg = exercise_data.resample('W').sum()['value'].mean()

        thresholds = self.thresholds['exercise_time']

        if weekly_avg < thresholds['weekly_minimum']:
            self.insights.append({
                'metric': 'Exercise',
                'type': 'activity',
                'severity': 'warning',
                'title': 'Insufficient Weekly Exercise',
                'description': f'Your average weekly exercise ({weekly_avg:.0f} minutes) is below the WHO recommended minimum of {thresholds["weekly_minimum"]} minutes.',
                'evidence': 'WHO recommends at least 150 minutes of moderate-intensity exercise per week.',
                'action_required': True
            })
        elif weekly_avg > thresholds['weekly_optimal']:
            self.insights.append({
                'metric': 'Exercise',
                'type': 'activity',
                'severity': 'positive',
                'title': 'Optimal Exercise Level',
                'description': f'Your average weekly exercise ({weekly_avg:.0f} minutes) exceeds optimal recommendations.',
                'evidence': 'Regular exercise above 300 minutes per week provides additional health benefits.',
                'action_required': False
            })

    def _analyze_sleep_insights(self, data: Dict[str, pd.DataFrame],
                              analysis_results: Dict[str, Any]) -> None:
        if 'sleep_analysis' not in data:
            return

        sleep_data = data['sleep_analysis']
        daily_sleep = sleep_data.resample('D').sum()['value']
        avg_sleep = daily_sleep.mean()

        if avg_sleep < 6:
            self.insights.append({
                'metric': 'Sleep',
                'type': 'recovery',
                'severity': 'critical',
                'title': 'Insufficient Sleep Duration',
                'description': f'Your average sleep duration ({avg_sleep:.1f} hours) is significantly below recommended levels.',
                'evidence': 'Adults need 7-9 hours of sleep for optimal health and recovery.',
                'action_required': True
            })
        elif avg_sleep > 9:
            self.insights.append({
                'metric': 'Sleep',
                'type': 'recovery',
                'severity': 'info',
                'title': 'Extended Sleep Duration',
                'description': f'Your average sleep duration ({avg_sleep:.1f} hours) is above typical recommendations.',
                'evidence': 'While individual needs vary, excessive sleep may indicate health issues.',
                'action_required': False
            })

    def _analyze_trend_insights(self, analysis_results: Dict[str, Any]) -> None:
        if 'trends' not in analysis_results:
            return

        for metric, trend_data in analysis_results['trends'].items():
            if trend_data['significance'] in ['moderate', 'strong']:
                direction = trend_data['direction']
                pct_change = trend_data['percent_change']

                positive_trends = ['heart_rate_variability', 'vo2_max', 'exercise_time']
                negative_trends = ['resting_heart_rate']

                is_positive = (metric in positive_trends and direction == 'increasing') or \
                            (metric in negative_trends and direction == 'decreasing')

                self.insights.append({
                    'metric': metric,
                    'type': 'trend',
                    'severity': 'positive' if is_positive else 'warning',
                    'title': f'{direction.capitalize()} {self._format_metric_name(metric)} Trend',
                    'description': f'{self._format_metric_name(metric)} has {direction} by {abs(pct_change):.1f}% with {trend_data["significance"]} significance.',
                    'evidence': f'Trend analysis shows R² = {trend_data["r_squared"]:.2f}',
                    'action_required': not is_positive
                })

    def _analyze_correlation_insights(self, analysis_results: Dict[str, Any]) -> None:
        if 'correlations' not in analysis_results or analysis_results['correlations'] is None:
            return

        correlations = analysis_results['correlations']

        strong_correlations = []
        for i in range(len(correlations)):
            for j in range(i+1, len(correlations)):
                corr_value = correlations.iloc[i, j]
                if abs(corr_value) > 0.7:
                    metric1 = correlations.index[i]
                    metric2 = correlations.columns[j]
                    strong_correlations.append((metric1, metric2, corr_value))

        for metric1, metric2, corr in strong_correlations[:3]:
            self.insights.append({
                'metric': 'Correlation',
                'type': 'pattern',
                'severity': 'info',
                'title': f'Strong Correlation: {self._format_metric_name(metric1)} & {self._format_metric_name(metric2)}',
                'description': f'There is a {"positive" if corr > 0 else "negative"} correlation ({corr:.2f}) between these metrics.',
                'evidence': 'Strong correlations may indicate linked physiological responses.',
                'action_required': False
            })

    def _analyze_anomaly_insights(self, analysis_results: Dict[str, Any]) -> None:
        if 'anomalies' not in analysis_results:
            return

        for metric, anomaly_df in analysis_results['anomalies'].items():
            if len(anomaly_df) > 0:
                recent_anomalies = anomaly_df[anomaly_df.index > (datetime.now() - timedelta(days=30))]

                if len(recent_anomalies) > 0:
                    self.insights.append({
                        'metric': metric,
                        'type': 'anomaly',
                        'severity': 'warning',
                        'title': f'Recent Anomalies in {self._format_metric_name(metric)}',
                        'description': f'{len(recent_anomalies)} anomalies detected in the past 30 days with average severity {recent_anomalies["severity"].mean():.1f}.',
                        'evidence': 'Anomalies are values that deviate significantly from normal patterns.',
                        'action_required': True
                    })

    def _get_recommendations_for_insight(self, insight: Dict) -> List[Dict]:
        recommendations = []

        if insight['metric'] == 'HRV' and insight['severity'] in ['warning', 'critical']:
            recommendations.extend([
                {
                    'category': 'stress_management',
                    'priority': 'high',
                    'title': 'Implement Stress Reduction Techniques',
                    'description': 'Practice daily meditation, deep breathing exercises, or yoga for 10-15 minutes.',
                    'expected_impact': 'Can improve HRV by 10-20% within 4-6 weeks.'
                },
                {
                    'category': 'sleep',
                    'priority': 'high',
                    'title': 'Optimize Sleep Quality',
                    'description': 'Maintain consistent sleep schedule, avoid screens 1 hour before bed, keep bedroom cool and dark.',
                    'expected_impact': 'Better sleep can improve HRV by 15-25%.'
                }
            ])

        if insight['metric'] == 'RHR' and insight['severity'] == 'warning':
            recommendations.extend([
                {
                    'category': 'exercise',
                    'priority': 'high',
                    'title': 'Increase Cardiovascular Exercise',
                    'description': 'Add 30 minutes of moderate cardio exercise 3-4 times per week.',
                    'expected_impact': 'Can reduce RHR by 5-10 bpm within 8-12 weeks.'
                },
                {
                    'category': 'hydration',
                    'priority': 'medium',
                    'title': 'Improve Hydration',
                    'description': 'Drink 8-10 glasses of water daily, monitor urine color for hydration status.',
                    'expected_impact': 'Proper hydration can reduce RHR by 3-5 bpm.'
                }
            ])

        if insight['metric'] == 'Exercise' and insight['severity'] == 'warning':
            recommendations.append({
                'category': 'exercise',
                'priority': 'high',
                'title': 'Gradually Increase Activity Level',
                'description': 'Start with 15-minute daily walks, increase by 5 minutes each week until reaching 150 minutes weekly.',
                'expected_impact': 'Will meet WHO minimum exercise recommendations within 6-8 weeks.'
            })

        if insight['metric'] == 'Sleep' and insight['severity'] == 'critical':
            recommendations.extend([
                {
                    'category': 'sleep',
                    'priority': 'critical',
                    'title': 'Establish Sleep Routine',
                    'description': 'Set fixed bedtime and wake time, create 30-minute wind-down routine, avoid caffeine after 2pm.',
                    'expected_impact': 'Can increase sleep duration by 1-2 hours within 2-3 weeks.'
                },
                {
                    'category': 'medical',
                    'priority': 'high',
                    'title': 'Consult Sleep Specialist',
                    'description': 'Consider sleep study to rule out sleep disorders like apnea or insomnia.',
                    'expected_impact': 'Professional evaluation can identify and treat underlying sleep issues.'
                }
            ])

        return recommendations

    def _prioritize_recommendations(self, recommendations: List[Dict]) -> List[Dict]:
        priority_order = {'critical': 0, 'high': 1, 'medium': 2, 'low': 3}

        sorted_recommendations = sorted(recommendations,
                                      key=lambda x: priority_order.get(x['priority'], 4))

        seen = set()
        unique_recommendations = []
        for rec in sorted_recommendations:
            if rec['title'] not in seen:
                seen.add(rec['title'])
                unique_recommendations.append(rec)

        return unique_recommendations[:10]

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

    def _get_age_group(self, age: int) -> str:
        if age < 30:
            return '20-29'
        elif age < 40:
            return '30-39'
        elif age < 50:
            return '40-49'
        elif age < 60:
            return '50-59'
        else:
            return '60+'

    def get_summary_statistics(self, insights: List[Dict]) -> Dict:
        summary = {
            'total_insights': len(insights),
            'critical_issues': len([i for i in insights if i['severity'] == 'critical']),
            'warnings': len([i for i in insights if i['severity'] == 'warning']),
            'positive_findings': len([i for i in insights if i['severity'] == 'positive']),
            'action_items': len([i for i in insights if i.get('action_required', False)])
        }
        return summary