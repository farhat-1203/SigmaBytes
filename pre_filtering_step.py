import cv2
import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image
import numpy as np
import time
import os
import base64
import requests
#OPENAI_API_KEY = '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'

# --- CONFIGURATION ---
CHECKPOINT_PATH = "squeezenet_finetuned.pth"
FONT = cv2.FONT_HERSHEY_SIMPLEX
SQUEEZENET_UPPER_CONF = 0.95 # Trust SqueezeNet if 'real' prob is above this
SQUEEZENET_LOWER_CONF = 0.05 # Trust SqueezeNet if 'real' prob is below this

# --- HELPER FUNCTIONS ---

def load_artifacts(checkpoint_path, device):
    """
    Loads the SqueezeNet model and class mapping.
    """
    print("Loading artifacts for scene classification...")
    checkpoint = torch.load(checkpoint_path, map_location=device)
    model = models.squeezenet1_1(weights=None)
    model.classifier[1] = nn.Conv2d(512, 2, kernel_size=(1,1), stride=(1,1))
    model.load_state_dict(checkpoint['model_state_dict'])
    model = model.to(device)
    model.eval()
    class_to_idx = checkpoint.get('class_to_idx', {'fake': 0, 'real': 1})
    idx_to_class = {v: k for k, v in class_to_idx.items()}
    print("Artifacts loaded successfully.")
    return model, idx_to_class

def preprocess_frame(frame):
    """
    Applies transformations to an entire video frame.
    """
    transform = transforms.Compose([
        transforms.ToPILImage(),
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.4914, 0.4822, 0.4465], 
                             std=[0.2023, 0.1994, 0.2010])
    ])
    return transform(frame).unsqueeze(0)
def query_vision_llm_adjudicator_openai(frame):
    """
    Sends a single frame to a Vision LLM for expert analysis.
    Returns 'REAL', 'FAKE', or 'ERROR'.
    """
    # 1. Encode the image to Base64
    _, buffer = cv2.imencode(".jpg", frame)
    base64_image = base64.b64encode(buffer).decode('utf-8')

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer "
    }

    # 2. Craft a precise payload and prompt
    payload = {
        "model": "gpt-4o", # Or "gpt-4-turbo"
        "messages": [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": (
                            "You are an expert AI traffic analyst. Your task is to determine if this image contains a scene relevant for traffic violation analysis. "
                            "Relevant scenes MUST include roads, highways, streets, vehicles (cars, trucks, bikes), or traffic infrastructure. "
                            "Irrelevant scenes include dense forests, oceans, indoor rooms, or abstract patterns. "
                            "Respond with a single word ONLY: REAL or FAKE."
                        )
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}"
                        }
                    }
                ]
            }
        ],
        "max_tokens": 5 # Limit response tokens for speed and cost
    }

    # 3. Make the API call
    try:
        response = requests.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload, timeout=10)
        response.raise_for_status() # Raise an exception for bad status codes
        decision = response.json()['choices'][0]['message']['content'].strip().upper()
        
        if "REAL" in decision:
            return "REAL"
        elif "FAKE" in decision:
            return "FAKE"
        else:
            # The model didn't follow instructions, treat as an error/uncertain
            return "ERROR"
            
    except requests.RequestException as e:
        print(f"[V-LLM Error] API call failed: {e}")
        return "ERROR"

def query_local_llava_adjudicator(frame):
    """
    Sends a frame to the local Ollama LLaVA model for analysis.
    FIX: Uses /api/generate endpoint for multimodal LLaVA model.
    """
    _, buffer = cv2.imencode(".jpg", frame)
    base64_image = base64.b64encode(buffer).decode('utf-8')
    
    # --- MODIFIED PAYLOAD FOR /api/generate ---
    payload = {
        "model": "llava",
        "stream": False,
        "prompt": (
            "You are an expert AI traffic analyst. Is this image a relevant scene for traffic violation analysis? "
            "Relevant scenes MUST include roads, highways, streets, or vehicles. "
            "Irrelevant scenes include forests, oceans, or indoor rooms. "
            "Respond with a single word ONLY: REAL or FAKE."
        ),
        "images": [base64_image],
        "options": {
            "num_predict": 5 # Limit output tokens
        }
    }
    # ------------------------------------------
    
    try:
        # --- MODIFIED ENDPOINT ---
        response = requests.post("http://localhost:11434/api/generate", json=payload, timeout=20)
        # -------------------------
        response.raise_for_status()
        response_data = response.json()
        
        # --- MODIFIED RESPONSE PARSING (using 'response' key for /api/generate) ---
        decision = response_data['response'].strip().upper()
        # ------------------------------------------------------------------------
        
        if "REAL" in decision:
            return "REAL"
        elif "FAKE" in decision:
            return "FAKE"
        else:
            print(f"[LLaVA Warning] Unexpected response: {decision}")
            return "ERROR"
            
    except requests.RequestException as e:
        print(f"[Ollama Error] Local API call failed: {e}")
        return "ERROR"
def draw_final_status(frame, decision, color):
    """
    A single, clean function to draw the final status on the frame.
    """
    cv2.putText(frame, f"Status: {decision}", (10, 30), FONT, 1, color, 2)

# --- MAIN EXECUTION ---

def main():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")

    try:
        model, idx_to_class = load_artifacts(CHECKPOINT_PATH, device)
    except (IOError, FileNotFoundError) as e:
        print(f"FATAL ERROR: {e}. Please check your file paths.")
        return

    cap = cv2.VideoCapture("highway.mp4")
    if not cap.isOpened():
        print("Error: Could not open video source.")
        return

    print("Starting video stream... Press 'q' to quit.")
    with torch.no_grad():
        while True:
            ret, frame = cap.read()
            if not ret:
                print("End of video stream or error reading frame.")
                break

            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            frame_tensor = preprocess_frame(rgb_frame).to(device)
            outputs = model(frame_tensor)
            
            probabilities = torch.nn.functional.softmax(outputs[0], dim=0)
            # Assuming 'real' is class 1 and 'fake' is class 0
            real_probability = probabilities[1].item()

            final_decision = "PENDING"
            label_color = (255, 165, 0) # Orange for pending
            
            if real_probability > SQUEEZENET_UPPER_CONF:
                final_decision = "REAL"
                label_color = (0, 255, 0) # Green
            elif real_probability < SQUEEZENET_LOWER_CONF:
                final_decision = "FAKE"
                label_color = (0, 0, 255) # Red
            else:
                print(f"[SqueezeNet UNCERTAIN ({real_probability:.2f})]. Escalating to Local LLaVA...")
                final_decision = query_local_llava_adjudicator(frame)
                if final_decision == "REAL":
                    label_color = (0, 255, 0)
                elif final_decision == "FAKE":
                    label_color = (0, 0, 255)
                else: # API Error or invalid response
                    final_decision = "NEEDS_REVIEW"
                    label_color = (0, 255, 255) # Yellow

            # Use the single, clean drawing function
            draw_final_status(frame, final_decision, label_color)
            
            # Display the result in ONE window
            cv2.imshow('Smart Scene Filter', frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    cap.release()
    cv2.destroyAllWindows()
    print("Stream ended gracefully.")

if __name__ == "__main__":
    main()