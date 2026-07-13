$ErrorActionPreference = "Stop"

if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    throw "Python was not found. Install Python 3.10+ and select 'Add Python to PATH'."
}

python -m pip install -r requirements.txt
python src/generate_data.py
python src/analyze.py

Write-Host ""
Write-Host "Project completed successfully." -ForegroundColor Green
Write-Host "Open data/processed in Power BI, or open outputs/iot_analysis_dashboard.xlsx."

