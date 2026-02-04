ScaleVision: Scalable Edge AI Inference System
ScaleVision is an end-to-end MLOps pipeline that serves a production-optimized Computer Vision model (ResNet50) via a high-performance REST API. The system is containerized with Docker and orchestrated using Kubernetes (K8s) to support auto-scaling based on real-time CPU traffic.

🏗️ Architecture
Model Optimization: Converts standard PyTorch ResNet50 to ONNX format for faster inference and hardware agnosticism.

Inference Engine: Uses ONNX Runtime wrapped in a FastAPI microservice.

Containerization: Fully isolated environment built on python:3.10-slim.

Orchestration: Deployed on Kubernetes with a Load Balancer service.

Auto-Scaling: Horizontal Pod Autoscaler (HPA) monitors CPU usage and scales replicas (1-10 pods) automatically.

📂 Project Structure
Bash

scale-vision-k8s/
├── app/
│   └── main.py              # FastAPI application & Inference logic
├── src/
│   └── convert_model.py     # Script to convert PyTorch -> ONNX
├── k8s/
│   ├── deployment.yaml      # Kubernetes Deployment & Service manifest
│   └── hpa.yaml             # Horizontal Pod Autoscaler configuration
├── models/
│   └── .gitkeep             # (Model artifacts generated here)
├── Dockerfile               # Container blueprint
├── requirements.txt         # Python dependencies
└── README.md
🚀 Getting Started
Prerequisites
Docker Desktop (with Kubernetes enabled)

Python 3.10+

1. Local Setup (Python)
Clone the repository and install dependencies:

Bash

pip install -r requirements.txt
Generate the optimized ONNX model:

Bash

python src/convert_model.py
# Output: Success! Optimized model saved to: models/resnet50.onnx
Run the API locally:

Bash

uvicorn app.main:app --reload
# Access Swagger UI at http://127.0.0.1:8000/docs
2. Docker Deployment
Build the container image:

Bash

docker build -t scale-vision .
Run the container:

Bash

docker run -p 8000:8000 scale-vision
3. Kubernetes Deployment (Auto-Scaling)
Deploy the application fleet to your local cluster:

Bash

# 1. Apply the Deployment and Service
kubectl apply -f k8s/deployment.yaml

# 2. Enable Auto-Scaling (Metrics Server required)
kubectl apply -f k8s/hpa.yaml
Check the status of your pods:

Bash

kubectl get pods
Testing Scaling:
To simulate heavy traffic and trigger the auto-scaler:

PowerShell

# PowerShell Loop
$i = 0; while ($true) { $i++; Invoke-RestMethod -Uri "http://localhost/docs" -Method Get > $null; Write-Host "Attack #$i" }
📡 API Usage
Endpoint: POST /predict

Request: Form-data with an image file (.jpg, .png).

Response:

JSON

{
  "label": "golden retriever",
  "confidence": 0.985,
  "class_id": 207
}
🛠️ Technologies Used
Machine Learning: PyTorch, ONNX, ONNX Runtime

Backend: FastAPI, Uvicorn, Pillow

DevOps: Docker, Kubernetes, kubectl, Horizontal Pod Autoscaler (HPA)

