import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import seaborn as sns
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
import plotly.graph_objs as go
import plotly.offline as pyo
from pathlib import Path


class HealthDataVisualizer:

    def __init__(self, style: str = 'seaborn'):
        plt.style.use(style)
        sns.set_palette("husl")
        self.figures = {}
        self.interactive_plots = {}

    def create_all_visualizations(self, data: Dict[str, pd.DataFrame],
                                 analysis_results: Dict[str, Any],
                                 life_events: Optional[pd.DataFrame] = None) -> Dict[str, plt.Figure]:
        print("Creating visualizations...")

        self.plot_monthly_trends(data, analysis_results.get('monthly_stats', {}))
        self.plot_correlation_heatmap(analysis_results.get('correlations'))
        self.plot_year_comparisons(analysis_results.get('year_comparisons', {}))
        self.plot_anomalies(data, analysis_results.get('anomalies', {}))
        self.plot_hrv_analysis(data, analysis_results)

        if life_events is not None and not life_events.empty:
            self.plot_life_events_timeline(data, life_events)

        self.create_interactive_dashboard(data, analysis_results)

        return self.figures

    def plot_monthly_trends(self, data: Dict[str, pd.DataFrame],
                           monthly_stats: Dict[str, pd.DataFrame]) -> None:
        metrics_to_plot = ['heart_rate_variability', 'resting_heart_rate',
                          'vo2_max', 'steps', 'exercise_time']

        fig, axes = plt.subplots(3, 2, figsize=(15, 12))
        fig.suptitle('Monthly Health Metrics Trends', fontsize=16, fontweight='bold')
        axes = axes.flatten()

        plot_idx = 0
        for metric in metrics_to_plot:
            if metric in monthly_stats and not monthly_stats[metric].empty:
                ax = axes[plot_idx]
                df = monthly_stats[metric]

                ax.plot(df.index, df['mean'], 'b-', label='Mean', linewidth=2)
                ax.fill_between(df.index, df['q25'], df['q75'],
                               alpha=0.3, label='25th-75th Percentile')

                if metric in data:
                    raw_monthly = data[metric].resample('M').mean()
                    ax.scatter(raw_monthly.index, raw_monthly['value'],
                             alpha=0.5, s=30, color='red', label='Monthly Average')

                ax.set_title(self._format_metric_name(metric), fontweight='bold')
                ax.set_xlabel('Date')
                ax.set_ylabel(self._get_metric_unit(metric))
                ax.legend(loc='best', fontsize=8)
                ax.grid(True, alpha=0.3)

                ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
                ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
                plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)

                plot_idx += 1

        for i in range(plot_idx, len(axes)):
            axes[i].set_visible(False)

        plt.tight_layout()
        self.figures['monthly_trends'] = fig

    def plot_correlation_heatmap(self, correlations: Optional[pd.DataFrame]) -> None:
        if correlations is None or correlations.empty:
            return

        fig, ax = plt.subplots(figsize=(12, 10))

        mask = np.triu(np.ones_like(correlations, dtype=bool))
        sns.heatmap(correlations, mask=mask, annot=True, fmt='.2f',
                   cmap='coolwarm', center=0, square=True,
                   linewidths=1, cbar_kws={"shrink": 0.8},
                   vmin=-1, vmax=1, ax=ax)

        ax.set_title('Health Metrics Correlation Matrix', fontsize=14, fontweight='bold')

        labels = [self._format_metric_name(col) for col in correlations.columns]
        ax.set_xticklabels(labels, rotation=45, ha='right')
        ax.set_yticklabels(labels, rotation=0)

        plt.tight_layout()
        self.figures['correlation_heatmap'] = fig

    def plot_year_comparisons(self, year_comparisons: Dict[str, pd.DataFrame]) -> None:
        if not year_comparisons:
            return

        metrics_to_plot = ['heart_rate_variability', 'resting_heart_rate',
                          'vo2_max', 'exercise_time']

        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle('Year-over-Year Comparisons', fontsize=16, fontweight='bold')
        axes = axes.flatten()

        plot_idx = 0
        for metric in metrics_to_plot:
            if metric in year_comparisons and plot_idx < len(axes):
                ax = axes[plot_idx]
                df = year_comparisons[metric]

                x = np.arange(len(df))
                width = 0.35

                bars1 = ax.bar(x - width/2, df['mean'], width, label='Mean', alpha=0.8)
                bars2 = ax.bar(x + width/2, df['median'], width, label='Median', alpha=0.8)

                ax.set_xlabel('Year')
                ax.set_ylabel(self._get_metric_unit(metric))
                ax.set_title(self._format_metric_name(metric), fontweight='bold')
                ax.set_xticks(x)
                ax.set_xticklabels(df.index.astype(str))
                ax.legend()

                ax2 = ax.twinx()
                ax2.plot(x, df['pct_change'].fillna(0), 'r-o', label='% Change', linewidth=2)
                ax2.set_ylabel('Percent Change (%)', color='r')
                ax2.tick_params(axis='y', labelcolor='r')
                ax2.axhline(y=0, color='gray', linestyle='--', alpha=0.5)

                ax.grid(True, alpha=0.3)
                plot_idx += 1

        for i in range(plot_idx, len(axes)):
            axes[i].set_visible(False)

        plt.tight_layout()
        self.figures['year_comparisons'] = fig

    def plot_anomalies(self, data: Dict[str, pd.DataFrame],
                      anomalies: Dict[str, pd.DataFrame]) -> None:
        if not anomalies:
            return

        metrics_with_anomalies = list(anomalies.keys())[:4]

        if not metrics_with_anomalies:
            return

        fig, axes = plt.subplots(len(metrics_with_anomalies), 1,
                                 figsize=(14, 4 * len(metrics_with_anomalies)))

        if len(metrics_with_anomalies) == 1:
            axes = [axes]

        for idx, metric in enumerate(metrics_with_anomalies):
            ax = axes[idx]

            if metric in data:
                df = data[metric]
                ax.plot(df.index, df['value'], 'b-', alpha=0.6, label='Normal', linewidth=1)

                if metric in anomalies:
                    anom_df = anomalies[metric]
                    ax.scatter(anom_df.index, anom_df['value'],
                             color='red', s=50, label='Anomaly',
                             marker='o', edgecolors='darkred', linewidth=2)

                    for _, point in anom_df.iterrows():
                        ax.annotate(f'Z={point["z_score"]:.1f}',
                                  xy=(point.name, point['value']),
                                  xytext=(10, 10), textcoords='offset points',
                                  fontsize=8, color='red',
                                  bbox=dict(boxstyle='round,pad=0.3',
                                          facecolor='yellow', alpha=0.3))

            ax.set_title(f'{self._format_metric_name(metric)} - Anomaly Detection',
                        fontweight='bold')
            ax.set_xlabel('Date')
            ax.set_ylabel(self._get_metric_unit(metric))
            ax.legend()
            ax.grid(True, alpha=0.3)

            ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m'))
            ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)

        plt.tight_layout()
        self.figures['anomalies'] = fig

    def plot_hrv_analysis(self, data: Dict[str, pd.DataFrame],
                         analysis_results: Dict[str, Any]) -> None:
        if 'heart_rate_variability' not in data:
            return

        hrv_data = data['heart_rate_variability']
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle('Heart Rate Variability (HRV) Analysis', fontsize=16, fontweight='bold')

        ax = axes[0, 0]
        ax.plot(hrv_data.index, hrv_data['value'], 'b-', alpha=0.6, linewidth=1)
        ma_30 = hrv_data['value'].rolling(window=30, min_periods=1).mean()
        ma_90 = hrv_data['value'].rolling(window=90, min_periods=1).mean()
        ax.plot(hrv_data.index, ma_30, 'r-', label='30-day MA', linewidth=2)
        ax.plot(hrv_data.index, ma_90, 'g-', label='90-day MA', linewidth=2)

        ax.axhline(y=40, color='orange', linestyle='--', label='Low Threshold (40ms)')
        ax.axhline(y=50, color='green', linestyle='--', label='Good Threshold (50ms)')

        ax.set_title('HRV Trend with Moving Averages')
        ax.set_xlabel('Date')
        ax.set_ylabel('HRV (ms)')
        ax.legend()
        ax.grid(True, alpha=0.3)

        ax = axes[0, 1]
        ax.hist(hrv_data['value'], bins=30, edgecolor='black', alpha=0.7)
        ax.axvline(x=hrv_data['value'].mean(), color='red',
                  linestyle='--', label=f'Mean: {hrv_data["value"].mean():.1f}ms')
        ax.axvline(x=hrv_data['value'].median(), color='green',
                  linestyle='--', label=f'Median: {hrv_data["value"].median():.1f}ms')
        ax.set_title('HRV Distribution')
        ax.set_xlabel('HRV (ms)')
        ax.set_ylabel('Frequency')
        ax.legend()

        ax = axes[1, 0]
        if 'monthly_stats' in analysis_results and 'heart_rate_variability' in analysis_results['monthly_stats']:
            monthly = analysis_results['monthly_stats']['heart_rate_variability']
            ax.boxplot([hrv_data[hrv_data.index.to_period('M') == period]['value'].values
                       for period in monthly.index.to_period('M')],
                      labels=[period.strftime('%Y-%m') for period in monthly.index],
                      patch_artist=True)
            ax.set_title('Monthly HRV Boxplots')
            ax.set_xlabel('Month')
            ax.set_ylabel('HRV (ms)')
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)

        ax = axes[1, 1]
        hrv_copy = hrv_data.copy()
        hrv_copy['hour'] = hrv_copy.index.hour
        hourly_avg = hrv_copy.groupby('hour')['value'].mean()
        ax.plot(hourly_avg.index, hourly_avg.values, 'bo-')
        ax.set_title('Average HRV by Hour of Day')
        ax.set_xlabel('Hour')
        ax.set_ylabel('Average HRV (ms)')
        ax.set_xticks(range(0, 24, 3))
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        self.figures['hrv_analysis'] = fig

    def plot_life_events_timeline(self, data: Dict[str, pd.DataFrame],
                                 life_events: pd.DataFrame) -> None:
        metrics_to_plot = ['heart_rate_variability', 'resting_heart_rate']

        fig, axes = plt.subplots(len(metrics_to_plot), 1,
                                 figsize=(14, 5 * len(metrics_to_plot)))
        if len(metrics_to_plot) == 1:
            axes = [axes]

        for idx, metric in enumerate(metrics_to_plot):
            if metric not in data:
                continue

            ax = axes[idx]
            df = data[metric]

            ax.plot(df.index, df['value'], 'b-', alpha=0.6, linewidth=1)
            ma_30 = df['value'].rolling(window=30, min_periods=1).mean()
            ax.plot(df.index, ma_30, 'r-', label='30-day MA', linewidth=2)

            colors = {'medical': 'red', 'stress': 'orange',
                     'exercise': 'green', 'lifestyle': 'blue'}

            for _, event in life_events.iterrows():
                event_date = event['date']
                if df.index.min() <= event_date <= df.index.max():
                    color = colors.get(event.get('category', 'other'), 'gray')
                    ax.axvline(x=event_date, color=color, alpha=0.5, linestyle='--')
                    ax.annotate(event.get('name', 'Event'),
                              xy=(event_date, ax.get_ylim()[1]),
                              xytext=(5, -5), textcoords='offset points',
                              fontsize=8, rotation=90,
                              bbox=dict(boxstyle='round,pad=0.3',
                                      facecolor=color, alpha=0.3))

            ax.set_title(f'{self._format_metric_name(metric)} with Life Events',
                        fontweight='bold')
            ax.set_xlabel('Date')
            ax.set_ylabel(self._get_metric_unit(metric))
            ax.legend()
            ax.grid(True, alpha=0.3)

        plt.tight_layout()
        self.figures['life_events_timeline'] = fig

    def create_interactive_dashboard(self, data: Dict[str, pd.DataFrame],
                                    analysis_results: Dict[str, Any]) -> None:
        if 'heart_rate_variability' not in data:
            return

        hrv_data = data['heart_rate_variability']

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=hrv_data.index,
            y=hrv_data['value'],
            mode='lines',
            name='HRV',
            line=dict(color='blue', width=1),
            opacity=0.6
        ))

        ma_30 = hrv_data['value'].rolling(window=30, min_periods=1).mean()
        fig.add_trace(go.Scatter(
            x=hrv_data.index,
            y=ma_30,
            mode='lines',
            name='30-day MA',
            line=dict(color='red', width=2)
        ))

        fig.add_hline(y=40, line_dash="dash", line_color="orange",
                     annotation_text="Low Threshold")
        fig.add_hline(y=50, line_dash="dash", line_color="green",
                     annotation_text="Good Threshold")

        fig.update_layout(
            title='Interactive HRV Dashboard',
            xaxis_title='Date',
            yaxis_title='HRV (ms)',
            hovermode='x unified',
            template='plotly_white'
        )

        self.interactive_plots['hrv_dashboard'] = fig

    def save_all_figures(self, output_dir: Path, dpi: int = 100) -> None:
        output_dir.mkdir(parents=True, exist_ok=True)

        for name, fig in self.figures.items():
            output_path = output_dir / f"{name}.png"
            fig.savefig(output_path, dpi=dpi, bbox_inches='tight')
            print(f"Saved {name} to {output_path}")

        for name, fig in self.interactive_plots.items():
            output_path = output_dir / f"{name}.html"
            pyo.plot(fig, filename=str(output_path), auto_open=False)
            print(f"Saved interactive {name} to {output_path}")

    def _format_metric_name(self, metric: str) -> str:
        name_mapping = {
            'heart_rate_variability': 'Heart Rate Variability (HRV)',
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
            'blood_oxygen': 'Blood Oxygen (SpO2)',
            'sleep_analysis': 'Sleep Analysis'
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