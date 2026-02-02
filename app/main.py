import numpy as np
import onnxruntime as ort
from fastapi import FastAPI, File, UploadFile
from PIL import Image
import io
import json
import urllib.request

app = FastAPI(title="ScaleVision AI")

# ---------------------------------------------------------
# 1. LOAD THE MODEL (The "Brain")
# ---------------------------------------------------------
# We use ONNX Runtime, not PyTorch. It's lighter and faster.
print("⏳ Loading ONNX Model...")
ort_session = ort.InferenceSession("models/resnet50.onnx")
print("✅ Model Loaded!")

# ---------------------------------------------------------
# 2. LOAD LABELS (The "Dictionary")
# ---------------------------------------------------------
# ResNet gives us a number (0-999). We need a map to convert that to words.
LABELS_URL = "https://raw.githubusercontent.com/anishathalye/imagenet-simple-labels/master/imagenet-simple-labels.json"
print("⏳ Downloading ImageNet Labels...")
with urllib.request.urlopen(LABELS_URL) as url:
    labels = json.loads(url.read().decode())
print(f"✅ Loaded {len(labels)} labels!")

# ---------------------------------------------------------
# 3. PREPROCESSING (The "Lens")
# ---------------------------------------------------------
def preprocess_image(image_bytes):
    """
    Transforms the raw image into the specific math format ResNet expects.
    This is the exact same logic used during training.
    """
    # A. Open Image
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    
    # B. Resize to 224x224 (Standard ImageNet size)
    image = image.resize((224, 224))
    
    # C. Convert to Matrix (H, W, C) -> (Height, Width, Color Channels)
    img_data = np.array(image).astype('float32')
    
    # D. Transpose to (C, H, W) because PyTorch/ONNX expects Channels first
    img_data = img_data.transpose(2, 0, 1)
    
    # E. Normalize (Math trick to make training faster, required for inference)
    # Mean and Std Dev values for ImageNet dataset
    mean = np.array([0.485, 0.456, 0.406]).astype('float32')
    std = np.array([0.229, 0.224, 0.225]).astype('float32')
    
    # Formula: (Pixel - Mean) / Std
    # We need to reshape mean/std to match the channel dimension (3, 1, 1)
    norm_img_data = np.zeros(img_data.shape).astype('float32')
    for i in range(img_data.shape[0]):
        norm_img_data[i,:,:] = (img_data[i,:,:]/255 - mean[i]) / std[i]
        
    # F. Add Batch Dimension (1, 3, 224, 224)
    # The model expects a "batch" of images, even if it's just one.
    norm_img_data = np.expand_dims(norm_img_data, axis=0)
    
    return norm_img_data

# ---------------------------------------------------------
# 4. THE ENDPOINT
# ---------------------------------------------------------
@app.post("/predict")
async def predict(file: UploadFile = File(...)):
    # 1. Read bytes
    image_bytes = await file.read()
    
    # 2. Preprocess
    input_tensor = preprocess_image(image_bytes)
    
    # 3. Run Inference (The actual AI part)
    # get_inputs()[0].name gets the name of the entry door ("input")
    input_name = ort_session.get_inputs()[0].name
    outputs = ort_session.run(None, {input_name: input_tensor})
    
    # 4. Process Output
    # The output is a list of probabilities for all 1000 classes.
    scores = outputs[0][0]  # Remove batch dimension
    
    # softmax to get probabilities (optional, but good for confidence)
    exp_scores = np.exp(scores - np.max(scores))
    probs = exp_scores / exp_scores.sum()
    
    # Get top prediction
    predicted_idx = np.argmax(probs)
    confidence = probs[predicted_idx]
    label = labels[predicted_idx]
    
    return {
        "label": label,
        "confidence": float(confidence),
        "class_id": int(predicted_idx)
    }

@app.get("/")
def home():
    return {"message": "ScaleVision AI is running!"}