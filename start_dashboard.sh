#!/bin/bash

echo "🍎 Apple Health Analytics Dashboard"
echo "===================================="
echo ""
echo "📊 Starting dashboard server..."
echo ""

# Check if Flask is installed
if ! python3 -c "import flask" 2>/dev/null; then
    echo "⚠️  Flask not installed. Installing..."
    pip3 install flask flask-cors --user
fi

# Check if test data exists
if [ ! -d "test_output" ]; then
    echo "📁 Test data not found. Generating..."
    python3 standalone_test.py
fi

echo "🚀 Starting server at http://localhost:5000"
echo ""
echo "✨ Dashboard Features:"
echo "  • Real-time health metrics"
echo "  • Interactive charts"
echo "  • Trend analysis"
echo "  • Health insights"
echo "  • Data export"
echo ""
echo "Press Ctrl+C to stop the server"
echo ""

# Start the dashboard
python3 dashboard_app.py