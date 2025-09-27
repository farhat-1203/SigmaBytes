import cv2
import numpy as np
from ultralytics import YOLO

# Paths
model_path = r"C:\Users\Farhat Momin\Documents\GitHub\SigmaBytes\results\yolov8n.pt"
video_path = "test_videos/triple_seat.mp4"
output_path = "output_triple_seat.mp4"

# Confidence threshold for triple seat rule
TRIPLE_SEAT_CONF_THRESHOLD = 0.8

# Load YOLO model
model = YOLO(model_path)

# Open video
cap = cv2.VideoCapture(video_path)
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
fps = int(cap.get(cv2.CAP_PROP_FPS))
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

def is_on_bike(person_box, bike_box, tolerance=0.3):
    px_center = (person_box[0] + person_box[2]) / 2
    py_bottom = person_box[3]
    bx1, by1, bx2, by2 = bike_box
    bike_height = by2 - by1
    by1_extended = by1 - (bike_height * tolerance)
    return bx1 < px_center < bx2 and by1_extended < py_bottom < by2

print(f"[*] Processing video with custom model: {model_path}")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    results = model(frame, verbose=False)
    result = results[0]

    class_names = result.names
    if 'person' not in class_names.values() or 'motorcycle' not in class_names.values():
        print("Classes not found in model!")
        out.write(frame)
        continue

    person_class_id = [k for k, v in class_names.items() if v == 'person'][0]
    motorcycle_class_id = [k for k, v in class_names.items() if v == 'motorcycle'][0]

    # Get all detections
    persons = []
    bikes = []
    all_detections = []

    for box in result.boxes:
        class_id = int(box.cls)
        conf = float(box.conf)
        x1, y1, x2, y2 = map(int, box.xyxy[0].cpu().numpy())
        detection_info = (x1, y1, x2, y2, class_id, conf)
        all_detections.append(detection_info)
        if class_id == person_class_id:
            persons.append((x1, y1, x2, y2, conf))
        elif class_id == motorcycle_class_id:
            bikes.append((x1, y1, x2, y2))

    display_frame = frame.copy()

    # Draw all detections
    for x1, y1, x2, y2, class_id, conf in all_detections:
        label = f"{class_names[class_id]} {conf:.2f}"
        if class_id == person_class_id:
            color = (0, 255, 0)
        elif class_id == motorcycle_class_id:
            color = (255, 0, 0)
        else:
            color = (200, 200, 200)
        cv2.rectangle(display_frame, (x1, y1), (x2, y2), color, 2)
        cv2.putText(display_frame, label, (x1, y1 - 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

    # Triple seat violation check
    for bike_box in bikes:
        high_conf_riders = []
        for person_box_conf in persons:
            if is_on_bike(person_box_conf, bike_box):
                if person_box_conf[4] >= TRIPLE_SEAT_CONF_THRESHOLD:
                    high_conf_riders.append(person_box_conf)

        if len(high_conf_riders) == 3:
            # Draw individual boxes for each high-confidence rider
            for px1, py1, px2, py2, pconf in high_conf_riders:
                color = (0, 255, 0)
                cv2.rectangle(display_frame, (px1, py1), (px2, py2), color, 2)
                cv2.putText(display_frame, f"Rider {pconf:.2f}", (px1, py1 - 5),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)

            # Combine boxes to create violation box
            all_violating_boxes = [bike_box] + [p[:4] for p in high_conf_riders]
            all_violating_boxes_np = np.array(all_violating_boxes)
            min_x1 = int(np.min(all_violating_boxes_np[:, 0]))
            min_y1 = int(np.min(all_violating_boxes_np[:, 1]))
            max_x2 = int(np.max(all_violating_boxes_np[:, 2]))
            max_y2 = int(np.max(all_violating_boxes_np[:, 3]))

            min_rider_conf = np.min([p[4] for p in high_conf_riders])
            box_color = (0, 0, 255)
            box_thickness = 4
            font_scale = 1.0

            cv2.rectangle(display_frame, (min_x1, min_y1), (max_x2, max_y2), box_color, box_thickness)
            label_text = f"TRIPLE SEAT VIOLATION: {min_rider_conf:.2f} (3 Riders)"
            text_size = cv2.getTextSize(label_text, cv2.FONT_HERSHEY_SIMPLEX, font_scale, 2)[0]
            text_x = min_x1
            text_y = min_y1 - 10 if min_y1 - 10 > text_size[1] + 5 else min_y1 + text_size[1] + 15

            cv2.rectangle(display_frame, (text_x, text_y - text_size[1] - 5),
                          (text_x + text_size[0] + 5, text_y + 5), box_color, -1)
            cv2.putText(display_frame, label_text, (text_x, text_y),
                        cv2.FONT_HERSHEY_SIMPLEX, font_scale, (255, 255, 255), 2)
            break  # move to next frame after flagging this violation

    out.write(display_frame)

cap.release()
out.release()
print(f"[*] Custom model processing finished. Output saved to {output_path}")
