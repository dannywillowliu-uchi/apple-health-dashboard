# Early Warning Stress Dashboard - User Guide

**Turn your Apple Health + Oura data into stress alerts in minutes**

This dashboard analyzes your health metrics to detect early warning signs of stress, illness, or overtraining before you feel symptoms.

## Quick Start (3 Steps)

### 1. Get Your Apple Health Data (Choose One Method)

#### **EASIEST: Use Health Auto Export App (Recommended)**
1. Download [Health Auto Export](https://apps.apple.com/us/app/health-auto-export-json-csv/id1115567069) (free iOS app)
2. Open app → Select these metrics:
   - Heart Rate Variability
   - Resting Heart Rate
   - Sleep Analysis
3. Choose "CSV" format → Export to Files app
4. Transfer CSV files to your computer

#### **MANUAL: Export & Convert**
1. **Export from iPhone:**
   - Health app → Profile (top-right) → Export All Health Data
   - This creates a ZIP file with XML data

2. **Convert XML to CSV:**
   - Go to [Eric Wolter's Converter](https://www.ericwolter.com/projects/apple-health-export/)
   - Upload your ZIP file (processed locally in browser - 100% private)
   - Download the CSV files for: HeartRateVariability, RestingHeartRate, SleepAnalysis

### 2. Get Your Oura Data (If You Have Oura Ring)

1. Open Oura app → Settings → Data Export
2. Select last 90-180 days
3. Export as CSV format
4. Download the `daily_summary.csv` file

### 3. Upload & Analyze

1. Start the dashboard: `python stress_dashboard.py`
2. Go to: http://localhost:5000/upload
3. Drag and drop your CSV files
4. View your stress analysis at: http://localhost:5000

## What the Dashboard Detects

### **Critical Alerts**
- **HRV Drop >8%**: Strong indicator of stress/illness
- Appears when 7-day average drops below 92% of your 28-day baseline

### **Warning Alerts**
- **HRV Drop 4-8%**: Early stress signal
- **Heart Rate Rise >8%**: Overtraining or stress
- **Temperature Rise >0.3°C**: Possible illness onset

### **Normal Status**
- All metrics within healthy ranges

## Expected File Formats

### Apple Health CSV Files:
```
HeartRateVariability.csv
RestingHeartRate.csv
SleepAnalysis.csv
RespiratoryRate.csv
```

### Oura Ring CSV Files:
```
daily_summary.csv
oura_data.csv
```

### CSV Format Example:
```csv
date,value
2025-01-15,45.2
2025-01-16,47.8
2025-01-17,44.1
```

## Privacy & Security

- **100% Local Processing**: Your data never leaves your device
- **No Cloud Storage**: Files processed locally, deleted when you want
- **No External APIs**: No data sent to third parties
- **Open Source**: Full code transparency

## Installation & Setup

### Requirements:
- Python 3.8+
- Flask, pandas, numpy

### Quick Install:
```bash
# Clone/download the project
cd apple_health_analyzer

# Create virtual environment
python -m venv health_dashboard_env
source health_dashboard_env/bin/activate  # On Windows: health_dashboard_env\Scripts\activate

# Install dependencies
pip install flask pandas numpy

# Run dashboard
python stress_dashboard.py
```

### Access Dashboard:
- Main Dashboard: http://localhost:5000
- Upload Page: http://localhost:5000/upload

## Understanding Your Data

### Timeframe Analysis:
- **All Time**: Full dataset analysis
- **Last 7 Days**: Recent stress patterns
- **Last 30 Days**: Monthly stress trends
- **Last 60 Days**: Longer-term patterns

### Key Metrics:
- **HRV (Heart Rate Variability)**: Most important stress indicator
- **Resting Heart Rate**: Overtraining/stress signal
- **Temperature Deviation**: Illness early warning (Oura only)
- **Sleep Efficiency**: Recovery quality indicator

## Best Practices

### Data Requirements:
- **Minimum**: 30 days of data for reliable baselines
- **Optimal**: 90+ days for accurate stress detection
- **Update Frequency**: Weekly uploads for ongoing monitoring

### Interpretation Tips:
1. **Single metrics** can have false positives
2. **Multiple warning signs** together = higher confidence
3. **Trending patterns** more important than single-day values
4. **Context matters**: Recent travel, workouts, illness, stress

### When to Act on Alerts:
- **Critical HRV drop + elevated temperature**: Consider rest day, monitor symptoms
- **Multiple warning signals**: Increase sleep, reduce training intensity
- **Persistent patterns**: Consult healthcare provider

## Troubleshooting

### Common Issues:

**"No metrics showing"**
- Check file names match expected patterns
- Ensure CSV files have `date,value` columns
- Try renaming files to exact expected names

**"Not enough data"**
- Need at least 30 days of data
- Check date formats in CSV files

**"Files not uploading"**
- Ensure files are CSV format (not Excel .xlsx)
- Check file size limits (16MB max)
- Try uploading one file at a time

### Supported File Name Patterns:
```
Apple Health: HeartRateVariability, RestingHeartRate, HRV, RHR
Oura: daily_summary, oura_data, temperature_deviation
```

## Support

- **Issues**: Report at project GitHub repository
- **Privacy**: All processing is local - no data collection
- **Updates**: Check repository for latest features

---

*This tool is for educational and personal use only. Not intended for medical diagnosis. Consult healthcare providers for medical concerns.*