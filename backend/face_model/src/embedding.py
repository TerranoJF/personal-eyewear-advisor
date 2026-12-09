"""
embedding.py - ekstraksi fitur gambar dari CNN pretrained (ImageNet) TANPA dilatih ulang.
Cepat di CPU: hanya forward pass. Rata-rata dari foto asli + cermin horizontal (wajah simetris -> lebih stabil).
"""
import numpy as np

BACKBONES = ("efficientnet_b0", "resnet50", "convnext_tiny")
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)


def load_backbone(name, pretrained=True):
    import torch, torch.nn as nn, torchvision
    from torchvision import models as M
    if name == "efficientnet_b0":
        m = M.efficientnet_b0(weights=M.EfficientNet_B0_Weights.IMAGENET1K_V1 if pretrained else None)
        m.classifier = nn.Identity()                    # keluaran 1280
    elif name == "resnet50":
        m = M.resnet50(weights=M.ResNet50_Weights.IMAGENET1K_V2 if pretrained else None)
        m.fc = nn.Identity()                            # keluaran 2048
    elif name == "convnext_tiny":
        m = M.convnext_tiny(weights=M.ConvNeXt_Tiny_Weights.IMAGENET1K_V1 if pretrained else None)
        m.classifier[2] = nn.Identity()                 # keluaran 768
    else:
        raise ValueError(f"backbone tidak dikenal: {name} (pilih salah satu dari {BACKBONES})")
    torch.set_num_threads(max(1, __import__("os").cpu_count() or 1))
    return m.eval()


def embed(model, crops_rgb, batch=32, tta=True):
    """crops_rgb: list/array (N,224,224,3) uint8 RGB  ->  array (N, D) float32."""
    import torch
    out = []
    with torch.no_grad():
        for i in range(0, len(crops_rgb), batch):
            x = (np.asarray(crops_rgb[i:i + batch], dtype=np.float32) / 255.0 - MEAN) / STD
            x = torch.from_numpy(np.ascontiguousarray(x.transpose(0, 3, 1, 2)))
            f = model(x)
            if tta:
                f = 0.5 * (f + model(torch.flip(x, dims=[3])))
            out.append(f.numpy().astype(np.float32))
    return np.concatenate(out) if out else np.zeros((0, 1), np.float32)
