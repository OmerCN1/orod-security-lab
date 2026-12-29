+++
id = "torch-load-weights-only"
title = "Pass weights_only=True to torch.load"
cwe_ids = ["CWE-502"]
rule_ids = ["B614"]
libraries = ["torch"]
sources = ["https://pytorch.org/docs/stable/generated/torch.load.html", "https://github.com/pytorch/pytorch/security/advisories/GHSA-53q9-r3pm-6pq6"]
version = "PyTorch 2.6+"
+++
When: Code loads a PyTorch checkpoint or state dict with `torch.load(...)` without restricting the unpickler.
Fix: Pass `weights_only=True` to `torch.load` so only tensors, primitives, and containers are deserialized. If a trusted checkpoint requires a specific custom class, allowlist only that class inside a `torch.serialization.safe_globals([...])` context block. This needs PyTorch 2.6 or newer: older releases can still execute code with the flag set, so upgrade the pin or load safetensors files instead.
Avoid: Leaving `weights_only=False`, or trusting the flag on a release before 2.6.
```python
import torch

def load_weights(path: str, device: str = "cpu") -> dict:
    state = torch.load(path, map_location=device, weights_only=True)
    if not isinstance(state, dict):
        raise ValueError("expected state dict")
    return state
```
