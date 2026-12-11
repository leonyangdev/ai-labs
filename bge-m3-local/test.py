import torch

print("PyTorch:", torch.__version__)
print("MPS Built:", torch.backends.mps.is_built())
print("MPS Available:", torch.backends.mps.is_available())