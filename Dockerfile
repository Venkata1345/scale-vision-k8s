# 1. Base Image: Start with a lightweight Linux with Python 3.10 installed
FROM python:3.10-slim

# 2. Setup Work Directory: Create a folder inside the container
WORKDIR /app

# 3. Install Dependencies
# We copy just the requirements first to leverage Docker caching
COPY requirements.txt .
# Install the CPU versions to keep the image small
RUN pip install --no-cache-dir -r requirements.txt

# 4. Copy the Application Code
COPY app/ ./app/
COPY src/ ./src/

# 5. Copy the Model (The Brain)
# We copy the 'models' folder so the app can find 'resnet50.onnx'
COPY models/ ./models/

# 6. Expose the Port
# This tells Docker that the container listens on port 8000
EXPOSE 8000

# 7. The Start Command
# When the container turns on, run this command automatically
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]