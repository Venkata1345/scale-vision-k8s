import torch
import torchvision.models as models
import os

def convert_to_onnx():
    print("Downloading ResNet50 model...")
    # 1. Load the pre-trained model
    model = models.resnet50(pretrained=True)
    model.eval() # Set to inference mode (turns off Dropout/Batchnorm)

    # 2. Create dummy input
    # ResNet expects images of shape (Batch_Size, Channels, Height, Width)
    # 1 image, 3 color channels (RGB), 224x224 pixels
    dummy_input = torch.randn(1, 3, 224, 224)

    # 3. Define output path
    output_path = "models/resnet50.onnx"
    if not os.path.exists("models"):
        os.makedirs("models")

    print(f"🔄 Converting to ONNX (This makes it hardware agnostic)...")
    
    # 4. Export
    torch.onnx.export(
        model,                      # The model
        dummy_input,                # The fake data to trace the graph
        output_path,                # Where to save
        export_params=True,         # Store the trained weights inside the file
        opset_version=18,           # ONNX version
        do_constant_folding=True,   # Optimization: Pre-calculate constant values
        input_names=['input'],      # Name of the input layer
        output_names=['output'],    # Name of the output layer
        dynamic_axes={              # Allow variable batch sizes (crucial for scaling!)
            'input': {0: 'batch_size'},
            'output': {0: 'batch_size'}
        }
    )
    
    print(f"Success! Optimized model saved to: {output_path}")

if __name__ == "__main__":
    convert_to_onnx()