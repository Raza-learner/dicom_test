Clinic PACS - DICOM Listener Test (For Ultrasound Machine)

Thank you for testing our Offline Clinic System!

This tool receives images directly from your ultrasound machine.

INSTRUCTIONS:

1. Run "Clinic_DICOM_Listener.exe"
   - A window opens.
   - It automatically shows your computer's IP address (big green text).
   - You can change AE Title (default: STORESCP) and Port (default: 11112) if needed → Click "Apply Settings".

2. Click "Start Server" (turns red when running).

3. Configure Your Ultrasound Machine:
   - Go to DICOM / Connectivity / Storage Servers setup.
   - Add a new server:
     - AE Title: STORESCP (or what you set)
     - IP Address: The IP shown in the window
     - Port: 11112 (or what you set)
   - Save and "Verify" connection – should say Success.

4. Perform a test scan on the machine → End Exam → Send images.

5. Watch the window:
   - It will show "ULTRASOUND MACHINE DETECTED!"
   - Displays machine manufacturer, model, serial, patient info.
   - Saves full images in "received" folder.
   - Creates preview thumbnails in "thumbnails" folder.

Quick Test Without Machine:
- Use sample_ultrasound folder files with provided sender tool (if included).

