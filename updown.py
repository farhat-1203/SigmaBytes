from inference import get_model
import torch
import cv2
import supervision as sv
import numpy as np
from ultralytics import YOLO
from collections import defaultdict

from inference_sdk import InferenceHTTPClient


CLIENT = InferenceHTTPClient(
    api_url="https://serverless.roboflow.com",
    api_key="z40QCmnRjikDow0GNnuE"
)

video = "tr.mp4"

bounding_box_annotator = sv.BoxAnnotator()
label_annotator = sv.LabelAnnotator()

video_capture = cv2.VideoCapture(video)
if not video_capture.isOpened():
    print(f"Error: Could not open video file at {video}")
    exit()

while video_capture.isOpened():
    ret,frame = video_capture.read()
    if not ret:
        print("End of video stream or error reading frame.")
        break

    results = CLIENT.infer(frame, model_id="wrong-way-driving-detection/2", confidence=0.5)[0]
    detections = sv.Detections.from_inference(results)
    annotated_frame = bounding_box_annotator.annotate(
        scene=frame.copy(), detections=detections
    )
    annotated_frame = label_annotator.annotate(
        scene=annotated_frame, detections=detections
    )
    cv2.imshow("Inference Feed", annotated_frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
video_capture.release()
cv2.destroyAllWindows()