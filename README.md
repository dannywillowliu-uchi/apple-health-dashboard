# Apple Health & Oura Stress Dashboard

Turn your Apple Health + Oura data into early warning stress alerts in minutes.

A privacy-focused, local-only dashboard that analyzes your health metrics to detect early warning signs of stress, illness, or overtraining before you feel symptoms.

## How to Use

### 1. Install Dependencies

```bash
# Create virtual environment
python -m venv health_dashboard_env
source health_dashboard_env/bin/activate  # On Windows: health_dashboard_env\Scripts\activate

# Install required packages
pip install flask pandas numpy
```

### 2. Run the Dashboard

```bash
python stress_dashboard.py
```

### 3. Upload Your Data

1. Navigate to http://localhost:5000/upload
2. Export your health data:
   - Apple Health: Settings → Export All Health Data → Save ZIP
   - Oura Ring: App → Settings → Data Export → Daily Summary CSV
3. Drag and drop your files into the upload area
4. View your analysis at http://localhost:5000

### Timeframe Analysis
Add `?days=N` to URL for specific timeframes:
- http://localhost:5000?days=7 - Last week
- http://localhost:5000?days=30 - Last month
- http://localhost:5000?days=60 - Last 2 months

## Supported File Formats

### Apple Health
- `export.zip` - Direct upload, no conversion needed
- `HeartRateVariability.csv`
- `RestingHeartRate.csv`
- `SleepAnalysis.csv`

### Oura Ring
- `daily_summary.csv`
- `oura_data.csv`

## Data Requirements
- Minimum: 30 days for reliable baselines
- Optimal: 90+ days for accurate detection
- Update Frequency: Weekly for ongoing monitoring