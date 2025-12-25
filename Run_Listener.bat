@echo off
echo Installing required packages (only first time)...
pip install -r requirements.txt
echo.
echo Starting Clinic DICOM Listener...
python ultrasound_dicom_listener.py
pause