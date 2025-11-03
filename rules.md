# Apple Health Data Analyzer - Project Rules

## Project Overview
Build a Python-based tool that processes Apple Health export data and generates professional health insights reports similar to medical-grade analysis documents.

## Core Requirements

### 1. Data Processing Pipeline
- Parse Apple Health XML export or CSV files (from Health Auto Export app)
- Support for key metrics:
  - Heart Rate Variability (HRV/SDNN)
  - Resting Heart Rate
  - Walking Heart Rate
  - Respiratory Rate
  - Sleep Analysis
  - VO2 Max
  - Exercise Time
  - Distance Walking/Running
  - Active/Basal Energy
  - Time in Daylight
  - Environmental Noise Exposure
  - Steps
  - Blood Oxygen (SpO2)

### 2. Analysis Features
- Monthly aggregation of metrics (mean, median, std)
- Trend analysis with linear regression
- Anomaly detection (Z-score based, >2 SD)
- Cross-metric correlation analysis
- Time-series decomposition
- Year-over-year comparisons
- Moving averages (3-month, 6-month)

### 3. Visualization Requirements
- Multi-panel HRV analysis plots with confidence intervals
- Correlation heatmaps
- Time series plots with trend lines
- Distribution histograms
- Annotated life events on timeline
- Professional color schemes (use seaborn/matplotlib)

### 4. Report Generation
- HTML and PDF output formats
- Bilingual support (English/Chinese)
- Professional medical report styling
- Sections to include:
  - Executive Summary
  - Key Metrics Dashboard
  - Trend Analysis
  - Anomaly Detection Results
  - Correlation Analysis
  - Life Events Impact Analysis
  - Personalized Insights
  - Evidence-based Recommendations
  - Medical Disclaimer

### 5. Insights Engine
- Rule-based insights based on medical literature
- HRV thresholds: <40ms (low), 40-50ms (moderate), >50ms (good)
- Resting HR thresholds: <60 (athletic), 60-70 (normal), >70 (elevated)
- VO2 Max age/gender adjusted percentiles
- Sleep quality assessments
- Stress detection based on HRV patterns
- Recovery status evaluation

### 6. Life Events Integration
- Support for user-defined life events JSON
- Event categories: medical, stress, exercise, lifestyle
- Visual markers on timeline plots
- Impact analysis pre/post events

## Technical Specifications

### Dependencies
```python
pandas>=1.3.0
numpy>=1.21.0
matplotlib>=3.4.0
seaborn>=0.11.0
scipy>=1.7.0
jinja2>=3.0.0
pdfkit>=1.0.0  # requires wkhtmltopdf system install
plotly>=5.0.0  # for interactive plots
scikit-learn>=0.24.0  # for advanced analytics
```

### File Structure
```
apple_health_analyzer/
├── src/
│   ├── data_parser.py      # XML/CSV parsing
│   ├── analyzer.py          # Core analysis engine
│   ├── visualizer.py        # Plot generation
│   ├── insights.py          # Insights and recommendations
│   └── report_generator.py  # Report creation
├── templates/
│   ├── report_template.html
│   └── report_template_zh.html
├── config/
│   ├── thresholds.json     # Medical thresholds
│   └── translations.json   # Bilingual support
└── examples/
    └── sample_data/
```

### Data Sampling Strategy
For large datasets (>100k records):
- HRV, RHR, VO2 Max: Keep full data (critical metrics)
- Steps/Distance: 1-5% sampling
- Active Energy: 0.5-1% sampling
- Environmental Noise: 10% sampling

### Error Handling
- Graceful handling of missing metrics
- Data validation and cleaning
- Outlier detection and optional removal
- Missing value interpolation options

## Output Specifications

### Report Sections
1. **Introduction**: Analysis period, data completeness
2. **Monthly Trends**: Visualizations with annotations
3. **Key Findings**: Bullet points of significant patterns
4. **Correlation Matrix**: Inter-metric relationships
5. **Anomaly Analysis**: Detected outliers with context
6. **Life Events Impact**: Before/after comparisons
7. **Health Insights**: Evidence-based observations
8. **Recommendations**: Actionable advice
9. **Technical Appendix**: Data quality metrics

### Visualization Standards
- Figure size: 12x6 inches for main plots
- DPI: 100 for web, 300 for print
- Color palette: Seaborn 'coolwarm' for correlations
- Font: System default with fallback to SimHei for Chinese
- Grid: Alpha 0.3 for readability

## Privacy and Ethics
- No data transmission to external servers
- Local processing only
- Clear medical disclaimer
- No diagnostic claims
- Encourage professional consultation

## Performance Targets
- Process 1 year of data in <30 seconds
- Generate full report in <60 seconds
- Memory usage <2GB for typical dataset
