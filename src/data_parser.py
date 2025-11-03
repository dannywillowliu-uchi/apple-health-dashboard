import pandas as pd
import numpy as np
import xml.etree.ElementTree as ET
from datetime import datetime
from typing import Dict, List, Optional, Union
from pathlib import Path
import json
from tqdm import tqdm


class HealthDataParser:

    SUPPORTED_METRICS = {
        'HKQuantityTypeIdentifierHeartRateVariabilitySDNN': 'heart_rate_variability',
        'HKQuantityTypeIdentifierRestingHeartRate': 'resting_heart_rate',
        'HKQuantityTypeIdentifierWalkingHeartRateAverage': 'walking_heart_rate',
        'HKQuantityTypeIdentifierRespiratoryRate': 'respiratory_rate',
        'HKQuantityTypeIdentifierVO2Max': 'vo2_max',
        'HKQuantityTypeIdentifierAppleExerciseTime': 'exercise_time',
        'HKQuantityTypeIdentifierDistanceWalkingRunning': 'distance_walking_running',
        'HKQuantityTypeIdentifierActiveEnergyBurned': 'active_energy',
        'HKQuantityTypeIdentifierBasalEnergyBurned': 'basal_energy',
        'HKQuantityTypeIdentifierTimeInDaylight': 'time_in_daylight',
        'HKQuantityTypeIdentifierEnvironmentalAudioExposure': 'environmental_noise',
        'HKQuantityTypeIdentifierStepCount': 'steps',
        'HKQuantityTypeIdentifierOxygenSaturation': 'blood_oxygen',
        'HKCategoryTypeIdentifierSleepAnalysis': 'sleep_analysis'
    }

    SAMPLING_RATES = {
        'heart_rate_variability': 1.0,
        'resting_heart_rate': 1.0,
        'vo2_max': 1.0,
        'walking_heart_rate': 1.0,
        'respiratory_rate': 1.0,
        'blood_oxygen': 1.0,
        'sleep_analysis': 1.0,
        'exercise_time': 0.5,
        'time_in_daylight': 0.5,
        'environmental_noise': 0.1,
        'distance_walking_running': 0.05,
        'steps': 0.01,
        'active_energy': 0.005,
        'basal_energy': 0.005
    }

    def __init__(self, sample_data: bool = True):
        self.sample_data = sample_data
        self.data = {}
        self.metadata = {}

    def parse_xml(self, file_path: Union[str, Path]) -> Dict[str, pd.DataFrame]:
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")

        print(f"Parsing Apple Health XML export: {file_path}")
        tree = ET.parse(file_path)
        root = tree.getroot()

        records = root.findall('.//Record')
        print(f"Found {len(records)} total records")

        parsed_data = {metric: [] for metric in self.SUPPORTED_METRICS.values()}

        for record in tqdm(records, desc="Processing records"):
            record_type = record.get('type')

            if record_type in self.SUPPORTED_METRICS:
                metric_name = self.SUPPORTED_METRICS[record_type]

                if self.sample_data and np.random.random() > self.SAMPLING_RATES[metric_name]:
                    continue

                try:
                    record_data = {
                        'date': pd.to_datetime(record.get('startDate')),
                        'value': float(record.get('value', 0))
                    }

                    if record_type == 'HKCategoryTypeIdentifierSleepAnalysis':
                        record_data['value'] = self._parse_sleep_value(record.get('value'))

                    parsed_data[metric_name].append(record_data)

                except (ValueError, TypeError) as e:
                    continue

        for metric, data_list in parsed_data.items():
            if data_list:
                self.data[metric] = pd.DataFrame(data_list)
                self.data[metric].sort_values('date', inplace=True)
                self.data[metric].set_index('date', inplace=True)
                print(f"  {metric}: {len(self.data[metric])} records")

        self._extract_metadata(root)
        return self.data

    def parse_csv(self, directory: Union[str, Path]) -> Dict[str, pd.DataFrame]:
        directory = Path(directory)
        if not directory.exists():
            raise FileNotFoundError(f"Directory not found: {directory}")

        csv_files = list(directory.glob("*.csv"))
        print(f"Found {len(csv_files)} CSV files in {directory}")

        metric_mapping = {
            'heart_rate_variability': ['HRV', 'SDNN'],
            'resting_heart_rate': ['Resting Heart Rate', 'RHR'],
            'walking_heart_rate': ['Walking Heart Rate'],
            'respiratory_rate': ['Respiratory Rate'],
            'vo2_max': ['VO2 Max', 'VO2Max'],
            'exercise_time': ['Exercise Time', 'Exercise Minutes'],
            'distance_walking_running': ['Distance Walking Running', 'Distance'],
            'active_energy': ['Active Energy', 'Active Calories'],
            'basal_energy': ['Basal Energy', 'Resting Energy'],
            'time_in_daylight': ['Time in Daylight'],
            'environmental_noise': ['Environmental Audio Exposure', 'Noise'],
            'steps': ['Step Count', 'Steps'],
            'blood_oxygen': ['Blood Oxygen', 'SpO2'],
            'sleep_analysis': ['Sleep Analysis', 'Sleep']
        }

        for csv_file in csv_files:
            file_name = csv_file.stem.lower()

            for metric, keywords in metric_mapping.items():
                if any(keyword.lower() in file_name for keyword in keywords):
                    print(f"  Loading {metric} from {csv_file.name}")
                    df = self._load_csv(csv_file, metric)
                    if df is not None and not df.empty:
                        self.data[metric] = df
                    break

        return self.data

    def _load_csv(self, file_path: Path, metric: str) -> Optional[pd.DataFrame]:
        try:
            df = pd.read_csv(file_path)

            date_columns = ['Date', 'date', 'Start', 'startDate', 'Timestamp']
            date_col = None
            for col in date_columns:
                if col in df.columns:
                    date_col = col
                    break

            if date_col is None:
                print(f"    Warning: No date column found in {file_path.name}")
                return None

            value_columns = ['Value', 'value', 'Average', 'Mean', metric]
            value_col = None
            for col in value_columns:
                if col in df.columns:
                    value_col = col
                    break

            if value_col is None:
                print(f"    Warning: No value column found in {file_path.name}")
                return None

            df['date'] = pd.to_datetime(df[date_col], errors='coerce')
            df['value'] = pd.to_numeric(df[value_col], errors='coerce')

            df = df[['date', 'value']].dropna()

            if self.sample_data and metric in self.SAMPLING_RATES:
                sample_rate = self.SAMPLING_RATES[metric]
                if sample_rate < 1.0:
                    df = df.sample(frac=sample_rate, random_state=42)

            df.set_index('date', inplace=True)
            df.sort_index(inplace=True)

            return df

        except Exception as e:
            print(f"    Error loading {file_path.name}: {str(e)}")
            return None

    def _parse_sleep_value(self, value: str) -> float:
        sleep_mapping = {
            'HKCategoryValueSleepAnalysisInBed': 0.5,
            'HKCategoryValueSleepAnalysisAsleep': 1.0,
            'HKCategoryValueSleepAnalysisAwake': 0.0
        }
        return sleep_mapping.get(value, 0.0)

    def _extract_metadata(self, root):
        me = root.find('.//Me')
        if me is not None:
            self.metadata['user'] = {
                'date_of_birth': me.get('HKCharacteristicTypeIdentifierDateOfBirth'),
                'biological_sex': me.get('HKCharacteristicTypeIdentifierBiologicalSex'),
                'blood_type': me.get('HKCharacteristicTypeIdentifierBloodType'),
                'skin_type': me.get('HKCharacteristicTypeIdentifierFitzpatrickSkinType')
            }

        export_date = root.find('.//ExportDate')
        if export_date is not None:
            self.metadata['export_date'] = export_date.get('value')

    def load_life_events(self, file_path: Union[str, Path]) -> pd.DataFrame:
        file_path = Path(file_path)
        if not file_path.exists():
            print(f"Life events file not found: {file_path}")
            return pd.DataFrame()

        try:
            with open(file_path, 'r') as f:
                events = json.load(f)

            df = pd.DataFrame(events)
            df['date'] = pd.to_datetime(df['date'])
            df.sort_values('date', inplace=True)

            print(f"Loaded {len(df)} life events")
            return df

        except Exception as e:
            print(f"Error loading life events: {str(e)}")
            return pd.DataFrame()

    def get_summary(self) -> pd.DataFrame:
        summary_data = []

        for metric, df in self.data.items():
            if not df.empty:
                summary_data.append({
                    'metric': metric,
                    'records': len(df),
                    'start_date': df.index.min(),
                    'end_date': df.index.max(),
                    'mean': df['value'].mean(),
                    'std': df['value'].std(),
                    'min': df['value'].min(),
                    'max': df['value'].max()
                })

        return pd.DataFrame(summary_data)

    def save_processed_data(self, output_dir: Union[str, Path]):
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        for metric, df in self.data.items():
            if not df.empty:
                output_file = output_dir / f"{metric}.csv"
                df.to_csv(output_file)
                print(f"Saved {metric} to {output_file}")

        if self.metadata:
            metadata_file = output_dir / "metadata.json"
            with open(metadata_file, 'w') as f:
                json.dump(self.metadata, f, indent=2, default=str)
            print(f"Saved metadata to {metadata_file}")