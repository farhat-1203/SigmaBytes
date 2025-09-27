import cv2
import os
import pandas as pd
from ultralytics import YOLO
from tracker1 import Sort
import time
import numpy as np
from inference_sdk import InferenceHTTPClient
import supervision as sv
import asyncio
import easyocr as ocr
import re
from collections import defaultdict, deque
import torch

print("Initializing models and services...")

CLIENT = InferenceHTTPClient(
    api_url="https://detect.roboflow.com",
    api_key="mrMXROFOR4EQtCnX6OWt"
)
bounding_box_annotator_rf = sv.BoxAnnotator()
label_annotator_rf = sv.LabelAnnotator()

model_speed = YOLO('yolov8n.pt')
tracker_speed = Sort(max_age=10, min_hits=3, iou_threshold=0.3)

model_plate = YOLO("best.pt")
reader = ocr.Reader(['en'])
plate_pattern = re.compile(r'^[A-Z]{2}[0-9]{2}[A-Z]{3}$')
plate_history = defaultdict(lambda: deque(maxlen=15))
final_plate_texts = {}

vehicle_states = {}
counter_down = []
counter_up = []
red_line_y = 198
blue_line_y = 268
offset = 6

video_path = 'tr.mp4'
cap = cv2.VideoCapture(video_path)
if not cap.isOpened():
    print(f"Error: Could not open video file at {video_path}")
    exit()

fourcc = cv2.VideoWriter_fourcc(*'XVID')
out = cv2.VideoWriter('traffic_violation_output.avi', fourcc, 20.0, (1020, 500))

def correct_plate_format(ocr_text):
    mapping_num_to_alpha = {"0": "O", "1": "I", "2": "Z", "3": "E", "4": "A", "5": "S", "6": "G", "7": "T", "8": "B"}
    mapping_alpha_to_num = {v: k for k, v in mapping_num_to_alpha.items()}
    
    ocr_text = ocr_text.upper().replace(" ", "")
    if len(ocr_text) != 7:
        return None
    
    corrected = []
    for i, char in enumerate(ocr_text):
        if i < 2 or i > 3:
            if char.isdigit() and char in mapping_num_to_alpha:
                corrected.append(mapping_num_to_alpha[char])
            elif char.isalpha():
                corrected.append(char)
            else:
                return None
        else:
            if char.isalpha() and char in mapping_alpha_to_num:
                corrected.append(mapping_alpha_to_num[char])
            elif char.isdigit():
                corrected.append(char)
            else:
                return None
                
    corrected_text = "".join(corrected)
    return corrected_text if plate_pattern.fullmatch(corrected_text) else None

def recognize_and_stabilize_plate(vehicle_crop, track_id):
    plate_results = model_plate.predict(source=vehicle_crop, conf=0.5, verbose=False)
    
    if not plate_results or not plate_results[0].boxes:
        return final_plate_texts.get(track_id, "Detecting...")
        
    plate_box = plate_results[0].boxes[0]
    px1, py1, px2, py2 = map(int, plate_box.xyxy[0])
    plate_image_crop = vehicle_crop[py1:py2, px1:px2]

    if plate_image_crop.size == 0:
        return final_plate_texts.get(track_id, "Detecting...")

    gray = cv2.cvtColor(plate_image_crop, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 128, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)
    
    try:
        ocr_result = reader.readtext(thresh, detail=0, allowlist='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789')
        if ocr_result:
            candidate = correct_plate_format(ocr_result[0])
            if candidate:
                plate_history[track_id].append(candidate)
    except Exception:
        pass

    if plate_history[track_id]:
        most_common = max(set(plate_history[track_id]), key=plate_history[track_id].count)
        final_plate_texts[track_id] = most_common
        
    return final_plate_texts.get(track_id, "Detecting...")

async def perform_roboflow_inference(client, frame, model_id):
    loop = asyncio.get_running_loop()
    result = await loop.run_in_executor(
        None, lambda: client.infer(frame, model_id=model_id)
    )
    return result

async def main():
    try:
        print("Checking Roboflow API connection...")
        dummy_frame = np.zeros((500, 1020, 3), dtype=np.uint8)
        await perform_roboflow_inference(CLIENT, dummy_frame, "wrong-way-driving-detection/2")
        print("✅ Roboflow API connection successful.")
    except Exception as e:
        print(f" Error connecting to Roboflow API: {e}. Please check API key and network.")
        return

    print("Starting video processing...")
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            print("End of video stream.")
            break

        frame = cv2.resize(frame, (1020, 500))
        output_frame = frame.copy()

        roboflow_task = asyncio.create_task(
            perform_roboflow_inference(CLIENT, frame.copy(), "wrong-way-driving-detection/2")
        )

        results_speed = model_speed.predict(frame, classes=[2, 3, 5, 7], verbose=False)
        
        detections_list = []
        for result in results_speed:
            for box in result.boxes:
                x1, y1, x2, y2 = map(int, box.xyxy[0])
                score = float(box.conf[0])
                detections_list.append([x1, y1, x2, y2, score])
        
        dets_for_tracker = np.array(detections_list) if detections_list else np.empty((0, 5))
        bbox_id = tracker_speed.update(dets_for_tracker)

        for bb in bbox_id:
            x3, y3, x4, y4, track_id = map(int, bb)
            cx, cy = (x3 + x4) // 2, (y3 + y4) // 2

            st = vehicle_states.setdefault(track_id, {'last_y': cy, 'down_time': None, 'up_time': None, 'counted': False})
            last_y = st['last_y']
            is_violating = False
            violation_type = ""

            if (last_y < (red_line_y - offset)) and (cy >= (red_line_y - offset)) and not st['down_time']:
                st['down_time'] = time.time()
            if st['down_time'] and (last_y < (blue_line_y - offset)) and (cy >= (blue_line_y - offset)) and not st['counted']:
                elapsed = time.time() - st['down_time']
                speed_kh = (10.0 / elapsed) * 3.6 if elapsed > 0.01 else 0
                st['counted'] = True
                counter_down.append(track_id)
                cv2.rectangle(output_frame, (x3, y3), (x4, y4), (0, 255, 0), 2)
                cv2.putText(output_frame, f'{int(speed_kh)} Km/h', (x4, y4), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
                if speed_kh > 60:
                    is_violating = True
                    violation_type = "OVERSPEEDING"

            if (last_y > (blue_line_y + offset)) and (cy <= (blue_line_y + offset)) and not st['up_time']:
                st['up_time'] = time.time()
            if st['up_time'] and (last_y > (red_line_y + offset)) and (cy <= (red_line_y + offset)) and not st['counted']:
                elapsed1 = time.time() - st['up_time']
                speed_kh1 = (10.0 / elapsed1) * 3.6 if elapsed1 > 0.01 else 0
                st['counted'] = True
                counter_up.append(track_id)
                is_violating = True
                violation_type = "WRONG WAY"
                cv2.rectangle(output_frame, (x3, y3), (x4, y4), (0, 0, 255), 2)
                cv2.putText(output_frame, f'WRONG WAY: {int(speed_kh1)} Km/h', (x4, y4), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

            st['last_y'] = cy

            if is_violating:
                vehicle_crop = frame[y3:y4, x3:x4]
                if vehicle_crop.size > 0:
                    plate_text = recognize_and_stabilize_plate(vehicle_crop, track_id)
                    cv2.putText(output_frame, f"[{violation_type}]", (x3, y3 - 35), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 0), 2)
                    cv2.putText(output_frame, plate_text, (x3, y3 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 0), 2)

        try:
            results_rf = await roboflow_task
            detections_rf = sv.Detections.from_inference(results_rf)
            output_frame = bounding_box_annotator_rf.annotate(scene=output_frame, detections=detections_rf)
            output_frame = label_annotator_rf.annotate(scene=output_frame, detections=detections_rf)
        except Exception as e:
            print(f"Roboflow inference error: {e}")

        cv2.line(output_frame, (172, red_line_y), (774, red_line_y), (0, 0, 255), 2)
        cv2.line(output_frame, (8, blue_line_y), (927, blue_line_y), (255, 0, 0), 2)
        cv2.rectangle(output_frame, (0, 0), (250, 90), (0, 255, 255), -1)
        cv2.putText(output_frame, f'Going Down: {len(counter_down)}', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
        cv2.putText(output_frame, f'Going Up: {len(counter_up)}', (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 0), 1, cv2.LINE_AA)
        
        out.write(output_frame)
        cv2.imshow("Traffic Violation Detection", output_frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    out.release()
    cv2.destroyAllWindows()
    print("Processing finished.")

if __name__ == "__main__":
    asyncio.run(main())