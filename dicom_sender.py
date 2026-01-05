from pydicom import dcmread
from pynetdicom import AE
from pynetdicom.sop_class import (
    UltrasoundImageStorage,
    UltrasoundMultiFrameImageStorage,
    MultiFrameGrayscaleWordSecondaryCaptureImageStorage,
    MultiFrameGrayscaleByteSecondaryCaptureImageStorage,
    SecondaryCaptureImageStorage,
    CTImageStorage,
    MRImageStorage,
    # Add other common storage SOP classes as needed
)

FILE_PATH = 'test1.dcm' # Change this

# Read the dataset first to determine its SOP class
ds = dcmread(FILE_PATH)
sop_class_uid = str(ds.SOPClassUID)

# Map common SOP Class UIDs to their pynetdicom constants
SOP_CLASS_MAP = {
    '1.2.840.10008.5.1.4.1.1.1': CTImageStorage,
    '1.2.840.10008.5.1.4.1.1.4': MRImageStorage,
    '1.2.840.10008.5.1.4.1.1.6.1': UltrasoundImageStorage,
    '1.2.840.10008.5.1.4.1.1.3.1': UltrasoundMultiFrameImageStorage,
    '1.2.840.10008.5.1.4.1.1.7': SecondaryCaptureImageStorage,
    '1.2.840.10008.5.1.4.1.1.7.2': MultiFrameGrayscaleByteSecondaryCaptureImageStorage,
    '1.2.840.10008.5.1.4.1.1.7.3': MultiFrameGrayscaleWordSecondaryCaptureImageStorage,
}

# Get the appropriate SOP class, default to the dataset's UID string if not in map
sop_class = SOP_CLASS_MAP.get(sop_class_uid)

if sop_class is None:
    # If not in map, use the UID string directly (pynetdicom supports this)
    print(f"Warning: SOP Class UID {sop_class_uid} not in predefined map.")
    print("Attempting to use UID directly...")
    sop_class = sop_class_uid
else:
    print(f"Using SOP Class: {sop_class.__name__ if hasattr(sop_class, '__name__') else sop_class}")

ae = AE(ae_title='TESTSEND')
ae.add_requested_context(sop_class)
assoc = ae.associate('127.0.0.1', 11112, ae_title='STORESCP')

if assoc.is_established:
    print(f"Sending DICOM file: {FILE_PATH}")
    status = assoc.send_c_store(ds)
    if status.Status == 0x0000:
        print("SUCCESS! DICOM file sent successfully.")
    else:
        print(f"Warning: Send completed with status: {hex(status.Status)}")
    assoc.release()
else:
    print("Connection failed – is listener running?")