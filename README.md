# ScaleVision: Scalable Edge AI Inference System

**ScaleVision** is an end-to-end MLOps pipeline that serves a production-optimized Computer Vision model (ResNet50) via a high-performance REST API. The system is containerized with Docker and orchestrated using Kubernetes (K8s) to support auto-scaling based on real-time CPU traffic.

![Python](https://img.shields.io/badge/Python-3.10-blue) ![FastAPI](https://img.shields.io/badge/FastAPI-0.95-green) ![Docker](https://img.shields.io/badge/Docker-Container-blue) ![Kubernetes](https://img.shields.io/badge/Kubernetes-AutoScaling-purple) ![ONNX](https://img.shields.io/badge/ONNX-Runtime-yellow)

## 🏗️ Architecture

1.  **Model Optimization:** Converts standard PyTorch ResNet50 to **ONNX** format for faster inference and hardware agnosticism.
2.  **Inference Engine:** Uses **ONNX Runtime** wrapped in a **FastAPI** microservice.
3.  **Containerization:** Fully isolated environment built on `python:3.10-slim`.
4.  **Orchestration:** Deployed on **Kubernetes** with a Load Balancer service.
5.  **Auto-Scaling:** Horizontal Pod Autoscaler (HPA) monitors CPU usage and scales replicas (1-10 pods) automatically.

---

## 📂 Project Structure

```bash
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

# ScaleVision: Complete Setup & Deployment Guide

This guide details the step-by-step process to set up, build, deploy, and auto-scale the ScaleVision AI inference system.

## 📋 Prerequisites

* **OS:** Windows 10/11 Pro (or Linux/Mac)
* **Tools:**
    * [Docker Desktop](https://www.docker.com/products/docker-desktop/) (Enable Kubernetes in Settings)
    * Python 3.10+
    * Git

---

## 1. Local Development Setup
*Run the application directly on your machine to verify the model and API.*

### Step 1.1: Install Dependencies
Open your terminal in the project root:
```bash
pip install -r requirements.txt

## 1.2 Generate the Model
The first step is to convert the standard ResNet50 model into an optimized format for production.

1.  **Run the conversion script:**
    ```powershell
    python src/convert_model.py
    ```
2.  **Verify the output:** Look for a file named `resnet50.onnx` in your `models/` directory. It should be approximately **97 MB**.
3.  **Why ONNX?** Standard PyTorch models are heavy. ONNX (Open Neural Network Exchange) allows the model to run on a lightweight "Runtime" that is much faster and doesn't require the full PyTorch library to be installed in your final container.

---

## 2. The API (FastAPI)
We use FastAPI to create a "mouth" for our model, allowing users to send images via HTTP.

1.  **The Logic:** The API receives an image, resizes it to 224x224, normalizes the colors, and feeds it to the ONNX "Brain."
2.  **Run the Server:**
    ```powershell
    uvicorn app.main:app --reload
    ```
3.  **Test:** Visit `http://127.0.0.1:8000/docs`. Upload an image (e.g., a dog) and verify you get a JSON response with a label and confidence score.

---

## 3. Containerization (Docker)
To ensure the app runs the same way on any server, we freeze the environment into a Docker Image.



1.  **Build the Image:**
    ```powershell
    docker build -t scale-vision .
    ```
2.  **What’s happening?** Docker downloads a slim Linux OS, installs Python 3.10.8, installs your requirements (FastAPI, ONNX Runtime), and copies your model into the image.
3.  **Run the Container:**
    ```powershell
    docker run -p 8000:8000 scale-vision
    ```
    *Note: The `-p 8000:8000` maps your laptop's port to the container's port.*

---

## 4. Orchestration (Kubernetes)
Now we move from a single container to a "Fleet" managed by Kubernetes.

1.  **Enable Kubernetes:** Turn on Kubernetes in your Docker Desktop settings.
2.  **Deploy the Manifest:**
    ```powershell
    kubectl apply -f k8s/deployment.yaml
    ```
3.  **Verify Pods:**
    ```powershell
    kubectl get pods
    ```
    You should see two replicas of your app running. If one crashes, Kubernetes will automatically restart it.
4.  **Access the Service:** The app is now available at `http://localhost/docs` via a Load Balancer.

---

## 5. Auto-Scaling (HPA)
We configure a Horizontal Pod Autoscaler to manage our fleet based on traffic.



1.  **Install Metrics Server:** This gives Kubernetes "eyes" to see CPU usage.
    ```powershell
    kubectl apply -f [https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml](https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml)
    ```
2.  **Apply the HPA:**
    ```powershell
    kubectl apply -f k8s/hpa.yaml
    ```
3.  **Stress Test:** Use a loop to spam the API with requests.
    ```powershell
    $i = 0; while ($true) { $i++; Invoke-RestMethod -Uri "http://localhost/docs" -Method Get > $null; Write-Host "Attack #$i" }
    ```
4.  **Watch it Scale:** Run `kubectl get pods -w`. You will see Kubernetes detect the high CPU usage and spin up additional pods (up to 10) to handle the load.

---

## 6. Cleanup
To free up your computer's resources:
1.  **Stop the attack:** `Ctrl + C` in the terminal.
2.  **Delete the cluster resources:**
    ```powershell
    kubectl delete -f k8s/
    ```
3.  **Disable Kubernetes:** Turn it off in Docker Desktop settings to save RAM.
