"""
yolo_detector.py
YOLOv8-based image analysis for BorderShield.
Detects persons and suspicious equipment in uploaded border camera images.
Free, local, offline — no API keys needed.
"""

import os
import numpy as np
from PIL import Image
from datetime import datetime

# ── EQUIPMENT LABELS ──
# YOLO COCO classes that count as "carrying equipment / suspicious items"
EQUIPMENT_CLASSES = {
    'backpack', 'handbag', 'suitcase',
    'knife', 'scissors',
    'umbrella',
    'bottle', 'cup',
    'cell phone',
    'laptop', 'mouse', 'keyboard',
    'baseball bat', 'sports ball',
    'box', 'bag'
}

_model_cache = None  # Cache so model loads only once per session


def load_yolo_model():
    """Load YOLOv8 nano model (downloads ~6MB on first run, then cached)."""
    global _model_cache
    if _model_cache is None:
        try:
            from ultralytics import YOLO
            _model_cache = YOLO('yolov8n.pt')  # auto-downloads if not present
        except Exception as e:
            raise RuntimeError(f"Could not load YOLOv8 model: {e}")
    return _model_cache


def save_uploaded_image(uploaded_file) -> str:
    """
    Save a Streamlit UploadedFile to the uploads/ folder.
    Returns the saved file path.
    """
    os.makedirs('uploads', exist_ok=True)
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename  = f"border_scan_{timestamp}_{uploaded_file.name}"
    # Sanitise filename — remove spaces
    filename  = filename.replace(' ', '_')
    save_path = os.path.join('uploads', filename)

    with open(save_path, 'wb') as f:
        f.write(uploaded_file.getbuffer())

    return save_path


def run_detection(image_path: str) -> dict:
    """
    Run YOLOv8 detection on an image file.

    Returns a dict:
    {
        'person_count'       : int,   # number of persons detected
        'carrying_equipment' : int,   # 1 if equipment found, else 0
        'equipment_found'    : list,  # names of equipment objects detected
        'all_objects'        : list,  # all detected object names
        'annotated_image'    : PIL.Image,  # image with bounding boxes drawn
        'confidence_scores'  : list,  # confidence for each detection
        'error'              : str or None
    }
    """
    result = {
        'person_count':        0,
        'carrying_equipment':  0,
        'equipment_found':     [],
        'all_objects':         [],
        'annotated_image':     None,
        'confidence_scores':   [],
        'error':               None
    }

    try:
        model = load_yolo_model()

        # Run inference (verbose=False keeps console clean)
        detections = model(image_path, verbose=False)

        if not detections or len(detections) == 0:
            result['error'] = "No detections returned."
            return result

        det = detections[0]  # first (only) image result

        # ── ANNOTATED IMAGE ──
        annotated_np = det.plot()           # numpy array (BGR)
        annotated_bgr = annotated_np[:, :, ::-1]  # convert BGR → RGB
        result['annotated_image'] = Image.fromarray(annotated_bgr)

        # ── PARSE DETECTIONS ──
        boxes      = det.boxes
        class_ids  = boxes.cls.cpu().numpy().astype(int)
        confs      = boxes.conf.cpu().numpy()
        class_names = det.names   # {0: 'person', 1: 'bicycle', ...}

        person_count = 0
        equipment_found = []
        all_objects = []

        for cls_id, conf in zip(class_ids, confs):
            label = class_names[cls_id].lower()
            all_objects.append(f"{class_names[cls_id]} ({conf:.0%})")
            result['confidence_scores'].append(float(conf))

            if label == 'person':
                person_count += 1
            elif label in EQUIPMENT_CLASSES:
                equipment_found.append(class_names[cls_id])

        result['person_count']       = person_count
        result['equipment_found']    = list(set(equipment_found))  # deduplicate
        result['carrying_equipment'] = 1 if equipment_found else 0
        result['all_objects']        = all_objects

    except Exception as e:
        result['error'] = str(e)

    return result


def get_detection_summary(det_result: dict) -> str:
    """
    Return a human-readable summary string for display in the app.
    """
    if det_result['error']:
        return f"⚠️ Detection error: {det_result['error']}"

    persons = det_result['person_count']
    equip   = det_result['equipment_found']

    person_str = f"**{persons} person{'s' if persons != 1 else ''}** detected"
    equip_str  = (
        f"Equipment detected: **{', '.join(equip)}**"
        if equip else
        "No suspicious equipment detected"
    )

    return f"{person_str}  |  {equip_str}"