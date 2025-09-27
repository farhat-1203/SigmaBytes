import cv2
import numpy as np 
import torch
from ultralytics import YOLO
import easyocr as ocr
import re
from collections import defaultdict, deque


model = YOLO("results/best.pt")
reader = ocr.Reader(['en'])
#Regex : 2 letters + 2 numbers + 3 letters
plate_pattern = re.compile(r'[A-Z]{2}[0-9]{2}[A-Z]{3}')

def correct_plate_format(ocr_text):
    mapping_num_toalpha = {"0":"O", "1":"I", "2":"Z", "3":"E", "4":"A", "5":"S", "6":"G", "7":"T", "8":"B", "9":"P"}
    mapping_aplha_tonum = {v: k for k, v in mapping_num_toalpha.items()}
    ocr_text = ocr_text.upper().replace(" " , "")
    if len(ocr_text) != 7:
        return None
    corrected = []
    for i, ch in enumerate(ocr_text):
        if i<2 or i > 4:
            if ch.isdigit() and ch in mapping_num_toalpha:
                corrected.append(mapping_num_toalpha[ch])
            elif ch.isalpha():
                corrected.append(ch)
            else:
                return None
        else:
            if ch.isalpha() and ch in mapping_aplha_tonum:
                corrected.append(mapping_aplha_tonum[ch])
            elif ch.isdigit():
                corrected.append(ch)
            else:
                return None
    corrected_text = "".join(corrected)
    return corrected_text if plate_pattern.fullmatch(corrected_text) else None
#Preprocessing the license plate image for better OCR results
def recognize_plate(crop_path):
    
    if crop_path is None:
        return None
    #preprocess the region
    gray = cv2.cvtColor(crop_path , cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray , 150 , 255 , cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    plate_resized = cv2.resize(thresh ,dsize=(400,150) , interpolation=cv2.INTER_CUBIC )
    try:
        ocr_result = reader.readtext(plate_resized
                                     , detail=0 , allowlist='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789')
        if len(ocr_result) > 0:
            candidate = correct_plate_format(ocr_result[0])
            if candidate and plate_pattern.match(candidate):
                return candidate
    except Exception as e:
        pass
    return None
#Number plate stabilization buffer
plate_history = defaultdict(lambda:deque(maxlen=10)) #last 10 prediction per box
plate_final = {}

def get_box_id(x1,y1,x2,y2):
    return f"{int(x1/10)}_{int(y1/10)}_{int(x2/10)}_{int(y2/10)}"
def get_stable_plate(box_id, new_text):
    if new_text:
        plate_history[box_id].append(new_text)
        #Majority Vote
        most_common = max(set(plate_history[box_id]) , key=plate_history[box_id].count)
        plate_final[box_id] = most_common
    return plate_final.get(box_id , None)
            

        
    
video = 'test_videos/number_plate.mp4'
output_video = 'output_license_plate.mp4'
video_capture = cv2.VideoCapture(video)
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter(output_video, fourcc, 30.0, (640, 480))
CONF_THRESH = 0.3



while video_capture.isOpened():
    ret,frame = video_capture.read()
    if not ret:
        break
    results = model.predict(source=frame , conf=CONF_THRESH , device="cuda" if torch.cuda.is_available() else "cpu")
    for r in results:
        boxes = r.boxes
        for box in boxes:
            x1,y1,x2,y2 = map(int , box.xyxy[0])
            conf = box.conf[0]
            if conf < CONF_THRESH:
                continue
            
            cls = int(box.cls[0])
            x1,y1,x2,y2 = map(int , box.xyxy.cpu().numpy()[0])
            plate_crop = frame[y1:y2 , x1:x2]
            #OCR with detection 
            text = recognize_plate(plate_crop)
            #Stabilize the text using history buffer
            box_id = get_box_id(x1,y1,x2,y2)
            stable_text = get_stable_plate(box_id , text)
            label = stable_text if stable_text else "Detecting..."
            cv2.rectangle(frame , (x1,y1) , (x2,y2) , (0,255,0) , 2)
            cv2.putText(frame , label , (x1,y1-10) , cv2.FONT_HERSHEY_SIMPLEX , 0.9 , (0,255,0) , 2)
            if plate_crop.size > 0:
                IMG_HEIGHT , IMG_WIDTH = 150, 400
                plate_resized = cv2.resize(plate_crop , (IMG_WIDTH , IMG_HEIGHT))
                oy1 = max(0 , y1 - IMG_HEIGHT - 30)
                ox1 = x1
                oy2 , ox2 = oy1 + IMG_HEIGHT , ox1 + IMG_WIDTH
                if oy2 <=frame.shape[0] and ox2 <= frame.shape[1]:
                    frame[oy1:oy2 , ox1:ox2] = plate_resized
                    #show stabilized OCR text 
                    if stable_text:
                        cv2.putText(frame , stable_text , (ox1, oy1 - 20) , cv2.FONT_HERSHEY_SIMPLEX , 2 , (0,0,0) , 6) # black outline
                        cv2.putText(frame , stable_text , (ox1, oy1 - 20) , cv2.FONT_HERSHEY_SIMPLEX , 2 , (0,255,0) , 2) # green text
    out.write(frame)
    cv2.imshow("License Plate Recognition" , frame)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break
out.write(frame)
cv2.imshow("License Plate Recognition" , frame)
if cv2.waitKey(1) & 0xFF == ord('q'):
    pass
video_capture.release()
out.release()
cv2.destroyAllWindows()
                        
                
                