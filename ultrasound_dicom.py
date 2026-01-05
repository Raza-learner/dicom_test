import os
import threading
import tkinter as tk
from tkinter import scrolledtext, messagebox
from pynetdicom import AE, evt, AllStoragePresentationContexts
from pynetdicom.sop_class import Verification
from pydicom import dcmread
from PIL import Image
import numpy as np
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
    
    text_area.insert(tk.END, status)
    text_area.see(tk.END)
    
    return 0x0000

def start_server():
    ae = AE(ae_title=CONFIG['ae_title'])
    ae.supported_contexts = AllStoragePresentationContexts
    ae.add_supported_context(Verification)
    ae.start_server(('', CONFIG['port']), block=True, evt_handlers=[(evt.EVT_C_STORE, handle_store)])

def apply_settings():
    CONFIG['ae_title'] = ae_entry.get().strip().upper() or 'STORESCP'
    try:
        CONFIG['port'] = int(port_entry.get().strip() or '11112')
    except:
        messagebox.showerror("Error", "Invalid port")
        return
    status_label.config(text=f"Current: IP {get_local_ip()} | Port {CONFIG['port']} | AE {CONFIG['ae_title']}")

# UI
root = tk.Tk()
root.title("Clinic DICOM Listener - Test Version")
root.geometry("900x700")

tk.Label(root, text="Offline Clinic PACS - DICOM Receiver Test", font=("Helvetica", 18, "bold")).pack(pady=20)
tk.Label(root, text=f"Computer IP: {get_local_ip()}", font=("Helvetica", 16, "bold"), fg="green").pack(pady=10)
tk.Label(root, text="Give this IP to technician for machine setup").pack()

frame = tk.Frame(root)
frame.pack(pady=20)
tk.Label(frame, text="AE Title:").grid(row=0, column=0)
ae_entry = tk.Entry(frame, width=30)
ae_entry.insert(0, CONFIG['ae_title'])
ae_entry.grid(row=0, column=1)
tk.Label(frame, text="Port:").grid(row=1, column=0)
port_entry = tk.Entry(frame, width=30)
port_entry.insert(0, str(CONFIG['port']))
port_entry.grid(row=1, column=1)
tk.Button(frame, text="Apply", command=apply_settings).grid(row=2, column=0, columnspan=2, pady=10)

status_label = tk.Label(root, text=f"Current: IP {get_local_ip()} | Port {CONFIG['port']} | AE {CONFIG['ae_title']}", fg="blue")
status_label.pack(pady=10)

tk.Button(root, text="Start Listener", command=lambda: threading.Thread(target=start_server, daemon=True).start(), bg="green", fg="white", font=14, width=20, height=2).pack(pady=20)

text_area = scrolledtext.ScrolledText(root, height=25)
text_area.pack(padx=20, pady=10)
text_area.insert(tk.END, "Click Start → Configure machine → Send test scan!\n\n")

ensure_directories()
root.mainloop()