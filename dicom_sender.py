from pydicom import dcmread
from pynetdicom import AE
from pynetdicom.sop_class import UltrasoundImageStorage  # For US

FILE_PATH = 'us_kretz.dcm'  # Change this

ds = dcmread(FILE_PATH)
ae = AE(ae_title='TESTSEND')
ae.add_requested_context(UltrasoundImageStorage)
assoc = ae.associate('127.0.0.1', 11112, ae_title='STORESCP')

if assoc.is_established:
    status = assoc.send_c_store(ds)
    if status.Status == 0x0000:
        print("SUCCESS! Sample ultrasound sent.")
    assoc.release()
else:
    print("Connection failed – is listener running?")