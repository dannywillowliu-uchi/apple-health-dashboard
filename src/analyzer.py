import pandas as pd
import numpy as np
from scipy import stats
from scipy.signal import find_peaks
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
import warnings
warnings.filterwarnings('ignore')


class HealthDataAnalyzer:

    def __init__(self, data: Dict[str, pd.DataFrame]):
        self.data = data
        self.monthly_stats = {}
        self.trends = {}
        self.anomalies = {}
        self.correlations = None
        self.moving_averages = {}
        self.year_comparisons = {}

    def analyze_all(self) -> Dict[str, Any]:
        results = {
            'monthly_stats': self.calculate_monthly_statistics(),
            'trends': self.calculate_trends(),
            'anomalies': self.detect_anomalies(),
            'correlations': self.calculate_correlations(),
            'moving_averages': self.calculate_moving_averages(),
            'year_comparisons': self.compare_years(),
            'patterns': self.detect_patterns()
        }
        return results

    def calculate_monthly_statistics(self) -> Dict[str, pd.DataFrame]:
        print("Calculating monthly statistics...")

        for metric, df in self.data.items():
            if df.empty:
                continue

            monthly_data = []
            df_copy = df.copy()
            df_copy['year_month'] = df_copy.index.to_period('M')

            for period in df_copy['year_month'].unique():
                month_data = df_copy[df_copy['year_month'] == period]['value']

                if len(month_data) > 0:
                    monthly_data.append({
                        'period': period.to_timestamp(),
                        'mean': month_data.mean(),
                        'median': month_data.median(),
                        'std': month_data.std(),
                        'min': month_data.min(),
                        'max': month_data.max(),
                        'count': len(month_data),
                        'q25': month_data.quantile(0.25),
                        'q75': month_data.quantile(0.75)
                    })

            if monthly_data:
                self.monthly_stats[metric] = pd.DataFrame(monthly_data)
                self.monthly_stats[metric].set_index('period', inplace=True)

        return self.monthly_stats

    def calculate_trends(self) -> Dict[str, Dict]:
        print("Calculating trends...")

        for metric, df in self.monthly_stats.items():
            if df.empty or len(df) < 3:
                continue

            X = np.arange(len(df)).reshape(-1, 1)
            y = df['mean'].values

            mask = ~np.isnan(y)
            if mask.sum() < 3:
                continue

            X_clean = X[mask]
            y_clean = y[mask]

            model = LinearRegression()
            model.fit(X_clean, y_clean)

            trend_line = model.predict(X)
            slope = model.coef_[0]

            pct_change = 0
            if len(y_clean) > 1 and y_clean[0] != 0:
                pct_change = ((y_clean[-1] - y_clean[0]) / y_clean[0]) * 100

            r_squared = model.score(X_clean, y_clean)

            self.trends[metric] = {
                'slope': slope,
                'intercept': model.intercept_,
                'trend_line': trend_line,
                'r_squared': r_squared,
                'percent_change': pct_change,
                'direction': 'increasing' if slope > 0 else 'decreasing',
                'significance': self._assess_trend_significance(slope, df['std'].mean())
            }

        return self.trends

    def detect_anomalies(self, z_threshold: float = 2.0) -> Dict[str, pd.DataFrame]:
        print(f"Detecting anomalies (Z-score > {z_threshold})...")

        for metric, df in self.data.items():
            if df.empty:
                continue

            mean = df['value'].mean()
            std = df['value'].std()

            if std == 0:
                continue

            df_copy = df.copy()
            df_copy['z_score'] = (df_copy['value'] - mean) / std
            df_copy['is_anomaly'] = np.abs(df_copy['z_score']) > z_threshold

            anomalies = df_copy[df_copy['is_anomaly']].copy()

            if not anomalies.empty:
                anomalies['deviation'] = anomalies['value'] - mean
                anomalies['severity'] = np.abs(anomalies['z_score'])
                self.anomalies[metric] = anomalies[['value', 'z_score', 'deviation', 'severity']]

        return self.anomalies

    def calculate_correlations(self) -> pd.DataFrame:
        print("Calculating correlations...")

        aligned_data = {}

        for metric, df in self.data.items():
            if not df.empty:
                daily = df.resample('D').mean()
                aligned_data[metric] = daily['value']

        if len(aligned_data) > 1:
            correlation_df = pd.DataFrame(aligned_data)
            self.correlations = correlation_df.corr()

            mask = np.triu(np.ones_like(self.correlations, dtype=bool), k=1)
            self.correlations_masked = self.correlations.where(~mask)

        return self.correlations

    def calculate_moving_averages(self, windows: List[int] = [7, 30, 90]) -> Dict[str, pd.DataFrame]:
        print("Calculating moving averages...")

        for metric, df in self.data.items():
            if df.empty:
                continue

            ma_data = df.copy()

            for window in windows:
                col_name = f'ma_{window}d'
                ma_data[col_name] = df['value'].rolling(window=window, min_periods=1).mean()

            self.moving_averages[metric] = ma_data

        return self.moving_averages

    def compare_years(self) -> Dict[str, pd.DataFrame]:
        print("Comparing year-over-year data...")

        for metric, df in self.data.items():
            if df.empty:
                continue

            years = df.index.year.unique()
            if len(years) < 2:
                continue

            yearly_stats = []

            for year in years:
                year_data = df[df.index.year == year]['value']

                if len(year_data) > 0:
                    yearly_stats.append({
                        'year': year,
                        'mean': year_data.mean(),
                        'median': year_data.median(),
                        'std': year_data.std(),
                        'min': year_data.min(),
                        'max': year_data.max(),
                        'count': len(year_data)
                    })

            if yearly_stats:
                year_df = pd.DataFrame(yearly_stats)
                year_df.set_index('year', inplace=True)

                year_df['pct_change'] = year_df['mean'].pct_change() * 100
                year_df['yoy_diff'] = year_df['mean'].diff()

                self.year_comparisons[metric] = year_df

        return self.year_comparisons

    def detect_patterns(self) -> Dict[str, Dict]:
        print("Detecting patterns...")
        patterns = {}

        for metric, df in self.data.items():
            if df.empty or len(df) < 30:
                continue

            metric_patterns = {}

            weekly_pattern = self._analyze_weekly_pattern(df)
            if weekly_pattern:
                metric_patterns['weekly'] = weekly_pattern

            monthly_pattern = self._analyze_monthly_pattern(df)
            if monthly_pattern:
                metric_patterns['monthly'] = monthly_pattern

            seasonal_pattern = self._analyze_seasonal_pattern(df)
            if seasonal_pattern:
                metric_patterns['seasonal'] = seasonal_pattern

            if metric_patterns:
                patterns[metric] = metric_patterns

        return patterns

    def _analyze_weekly_pattern(self, df: pd.DataFrame) -> Optional[Dict]:
        try:
            df_copy = df.copy()
            df_copy['weekday'] = df_copy.index.dayofweek
            weekly_avg = df_copy.groupby('weekday')['value'].agg(['mean', 'std', 'count'])

            if weekly_avg['count'].min() < 5:
                return None

            weekday_names = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
            weekly_avg.index = [weekday_names[i] for i in weekly_avg.index]

            max_day = weekly_avg['mean'].idxmax()
            min_day = weekly_avg['mean'].idxmin()

            variation = (weekly_avg['mean'].max() - weekly_avg['mean'].min()) / weekly_avg['mean'].mean()

            return {
                'averages': weekly_avg['mean'].to_dict(),
                'highest_day': max_day,
                'lowest_day': min_day,
                'variation': variation,
                'significant': variation > 0.1
            }

        except Exception:
            return None

    def _analyze_monthly_pattern(self, df: pd.DataFrame) -> Optional[Dict]:
        try:
            df_copy = df.copy()
            df_copy['month'] = df_copy.index.month
            monthly_avg = df_copy.groupby('month')['value'].agg(['mean', 'std', 'count'])

            if monthly_avg['count'].min() < 10:
                return None

            month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                          'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
            monthly_avg.index = [month_names[i-1] for i in monthly_avg.index]

            max_month = monthly_avg['mean'].idxmax()
            min_month = monthly_avg['mean'].idxmin()

            variation = (monthly_avg['mean'].max() - monthly_avg['mean'].min()) / monthly_avg['mean'].mean()

            return {
                'averages': monthly_avg['mean'].to_dict(),
                'highest_month': max_month,
                'lowest_month': min_month,
                'variation': variation,
                'significant': variation > 0.15
            }

        except Exception:
            return None

    def _analyze_seasonal_pattern(self, df: pd.DataFrame) -> Optional[Dict]:
        try:
            df_copy = df.copy()
            df_copy['season'] = df_copy.index.month.map(self._get_season)
            seasonal_avg = df_copy.groupby('season')['value'].agg(['mean', 'std', 'count'])

            if seasonal_avg['count'].min() < 20:
                return None

            max_season = seasonal_avg['mean'].idxmax()
            min_season = seasonal_avg['mean'].idxmin()

            variation = (seasonal_avg['mean'].max() - seasonal_avg['mean'].min()) / seasonal_avg['mean'].mean()

            return {
                'averages': seasonal_avg['mean'].to_dict(),
                'highest_season': max_season,
                'lowest_season': min_season,
                'variation': variation,
                'significant': variation > 0.1
            }

        except Exception:
            return None

    def _get_season(self, month: int) -> str:
        if month in [12, 1, 2]:
            return 'Winter'
        elif month in [3, 4, 5]:
            return 'Spring'
        elif month in [6, 7, 8]:
            return 'Summer'
        else:
            return 'Fall'

    def _assess_trend_significance(self, slope: float, std: float) -> str:
        if std == 0:
            return 'uncertain'

        normalized_slope = abs(slope) / std

        if normalized_slope < 0.1:
            return 'negligible'
        elif normalized_slope < 0.3:
            return 'weak'
        elif normalized_slope < 0.5:
            return 'moderate'
        else:
            return 'strong'

    def get_metric_summary(self, metric: str) -> Dict:
        if metric not in self.data:
            return {}

        df = self.data[metric]
        summary = {
            'total_records': len(df),
            'date_range': f"{df.index.min().date()} to {df.index.max().date()}",
            'current_value': df.iloc[-1]['value'] if not df.empty else None,
            'mean': df['value'].mean(),
            'median': df['value'].median(),
            'std': df['value'].std(),
            'min': df['value'].min(),
            'max': df['value'].max()
        }

        if metric in self.trends:
            summary['trend'] = self.trends[metric]['direction']
            summary['trend_strength'] = self.trends[metric]['significance']
            summary['percent_change'] = self.trends[metric]['percent_change']

        if metric in self.anomalies:
            summary['anomaly_count'] = len(self.anomalies[metric])
            summary['last_anomaly'] = self.anomalies[metric].index[-1].date()

        return summary

    def analyze_life_events_impact(self, life_events: pd.DataFrame, window_days: int = 30) -> Dict:
        if life_events.empty:
            return {}

        print("Analyzing life events impact...")
        impact_analysis = {}

        for _, event in life_events.iterrows():
            event_date = event['date']
            event_name = event.get('name', 'Unknown Event')
            event_category = event.get('category', 'other')

            event_impacts = {}

            for metric, df in self.data.items():
                if df.empty:
                    continue

                before_start = event_date - timedelta(days=window_days)
                before_end = event_date
                after_start = event_date
                after_end = event_date + timedelta(days=window_days)

                before_data = df[(df.index >= before_start) & (df.index < before_end)]
                after_data = df[(df.index > after_start) & (df.index <= after_end)]

                if len(before_data) > 5 and len(after_data) > 5:
                    before_mean = before_data['value'].mean()
                    after_mean = after_data['value'].mean()

                    if before_mean != 0:
                        percent_change = ((after_mean - before_mean) / before_mean) * 100
                    else:
                        percent_change = 0

                    t_stat, p_value = stats.ttest_ind(before_data['value'], after_data['value'])

                    event_impacts[metric] = {
                        'before_mean': before_mean,
                        'after_mean': after_mean,
                        'change': after_mean - before_mean,
                        'percent_change': percent_change,
                        'significant': p_value < 0.05,
                        'p_value': p_value
                    }

            if event_impacts:
                impact_analysis[f"{event_date.date()}_{event_name}"] = {
                    'date': event_date,
                    'name': event_name,
                    'category': event_category,
                    'impacts': event_impacts
                }

        return impact_analysis