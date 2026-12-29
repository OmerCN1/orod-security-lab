+++
id = "torch-safetensors"
title = "Store and load model weights with safetensors"
cwe_ids = ["CWE-502"]
rule_ids = ["B614"]
libraries = ["safetensors", "torch"]
sources = ["https://huggingface.co/docs/safetensors/api/torch"]
version = "safetensors 0.4+"
+++
When: A project saves and distributes PyTorch model weights that may be loaded across trust boundaries.
Fix: Save `model.state_dict()` with `safetensors.torch.save_file` and load it with `safetensors.torch.load_file`. The format stores only a JSON header and raw tensor bytes, eliminating pickle completely.
Avoid: Renaming a pickled `.pt` file or wrapping `torch.save` in a zip archive, which still relies on pickle during loading.
```python
import torch
from safetensors.torch import load_file, save_file

def export_weights(model: torch.nn.Module, path: str) -> None:
    save_file(model.state_dict(), path)

def import_weights(model: torch.nn.Module, path: str) -> None:
    tensors = load_file(path, device="cpu")
    model.load_state_dict(tensors)
```
