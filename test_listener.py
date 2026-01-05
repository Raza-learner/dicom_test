#!/usr/bin/env python3
"""Auto-start version of the DICOM listener for testing"""
import os
import threading
from pynetdicom import AE, evt, AllStoragePresentationContexts
from pynetdicom.sop_class import Verification
from pydicom import dcmread
from PIL import Image
import logging
import socket

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s', handlers=[logging.FileHandler("dicom.log"), logging.StreamHandler()])

CONFIG = {'ae_title': 'STORESCP', 'port': 11112, 'received_dir': './received', 'thumbnails_dir': './thumbnails'}

def ensure_directories():
    os.makedirs(CONFIG['received_dir'], exist_ok=True)
    os.makedirs(CONFIG['thumbnails_dir'], exist_ok=True)

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

def handle_store(event):
    ds = event.dataset
    ds.file_meta = event.file_meta
    
    calling_ae = event.assoc.requestor.ae_title.strip().decode() if event.assoc.requestor.ae_title and isinstance(event.assoc.requestor.ae_title, bytes) else (event.assoc.requestor.ae_title.strip() if event.assoc.requestor.ae_title else "Unknown")
    remote_ip = event.assoc.requestor.address
    remote_port = event.assoc.requestor.port
    
    filename = f"{ds.SOPInstanceUID}.dcm"
    filepath = os.path.join(CONFIG['received_dir'], filename)
    ds.save_as(filepath, write_like_original=False)
    
    machine_info = {
        'Calling AE Title (Machine)': calling_ae,
        'Machine IP:Port': f"{remote_ip}:{remote_port}",
        'Manufacturer': getattr(ds, 'Manufacturer', 'Unknown'),
        'Model Name': getattr(ds, 'ManufacturerModelName', 'Unknown'),
        'Serial Number': getattr(ds, 'DeviceSerialNumber', 'Unknown'),
        'Modality': getattr(ds, 'Modality', 'Unknown'),
        'Patient Name': str(getattr(ds, 'PatientName', 'Unknown')) if 'PatientName' in ds else 'Unknown',
        'Patient ID': getattr(ds, 'PatientID', 'Unknown'),
        'Study Date': getattr(ds, 'StudyDate', 'Unknown'),
        'Body Part': getattr(ds, 'BodyPartExamined', 'Unknown'),
    }
    
    thumbnail_path = None
    try:
        if 'PixelData' in ds:
            pixel_data = ds.pixel_array
            img = Image.fromarray(pixel_data if len(pixel_data.shape) == 2 else pixel_data[:,:,0]).convert('L')
            img.thumbnail((128, 128))
            thumbnail_path = os.path.join(CONFIG['thumbnails_dir'], f"{ds.SOPInstanceUID}.jpg")
            img.save(thumbnail_path)
    except Exception as e:
        logging.warning(f"Thumbnail error: {e}")
    
    status = "ULTRASOUND MACHINE DETECTED & IMAGES RECEIVED!\n"
    status += "="*70 + "\n"
    status += f"Listener: {get_local_ip()}:{CONFIG['port']} (AE: {CONFIG['ae_title']})\n"
    status += "="*70 + "\n"
    for k, v in machine_info.items():
        status += f"{k}: {v}\n"
    status += f"Saved: {filename} | Thumbnail: {'Yes' if thumbnail_path else 'No'}\n"
    status += "="*70 + "\n\n"
    
    print(status)
    logging.info(status)
    
    return 0x0000

def start_server():
    ae = AE(ae_title=CONFIG['ae_title'])
    ae.supported_contexts = AllStoragePresentationContexts
    ae.add_supported_context(Verification)
    print(f"DICOM Listener started on {get_local_ip()}:{CONFIG['port']} (AE: {CONFIG['ae_title']})")
    print("Waiting for connections...")
    ae.start_server(('', CONFIG['port']), block=True, evt_handlers=[(evt.EVT_C_STORE, handle_store)])

if __name__ == "__main__":
    ensure_directories()
    start_server()
