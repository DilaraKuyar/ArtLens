"""ArtLens - stil modelinin karar katmanı (head) tanımları (Kişi 1 - Cihan Kudret Malçok).

CLIP görüntüyü 768 sayılık bir özelliğe çevirir; head bu özellikten 14 stilin olasılığını
çıkarır. Eğitim (src/clip_train.py, notebook'lar) ve uygulama (src/style_model.py) aynı
tanımı kullansın diye head burada tek bir yerde durur.

    "clip_vitl14_linear" -> tek doğrusal katman (ilk CLIP modeli, 03 notebook'u)
    "mlp"                -> LayerNorm -> Linear -> GELU -> Dropout -> Linear (ana model)

MLPHead'in alt modül adı "net"tir: fine-tune hücresinin kaydettiği checkpoint'lerle
(clip_ft_exp/style_clip_ft_head.pt) anahtarlar birebir uyuşur.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F

LINEAR_ARCH = "clip_vitl14_linear"
MLP_ARCH = "mlp"
FEATURE_DIM = 768
DEFAULT_MLP_CONFIG = {"in_dim": FEATURE_DIM, "hidden": 768, "drop": 0.4, "l2_norm": True}


class MLPHead(nn.Module):
    def __init__(self, in_dim=FEATURE_DIM, hidden=768, num_classes=14, drop=0.4, l2_norm=True):
        super().__init__()
        self.l2_norm = l2_norm
        self.net = nn.Sequential(
            nn.LayerNorm(in_dim),
            nn.Linear(in_dim, hidden),
            nn.GELU(),
            nn.Dropout(drop),
            nn.Linear(hidden, num_classes),
        )

    def forward(self, x):
        if self.l2_norm:
            x = F.normalize(x, dim=-1)
        return self.net(x)


def build_head(arch, n_classes, head_config=None):
    """Checkpoint'teki arch ve head_config'e göre boş bir head kurar.
    arch None ise eski (arch anahtarı olmayan) doğrusal checkpoint kabul edilir."""
    if arch in (None, LINEAR_ARCH):
        return nn.Linear(FEATURE_DIM, n_classes)
    if arch == MLP_ARCH:
        cfg = {**DEFAULT_MLP_CONFIG, **(head_config or {})}
        return MLPHead(cfg["in_dim"], cfg["hidden"], n_classes, cfg["drop"], cfg["l2_norm"])
    raise ValueError(f"Bilinmeyen head mimarisi: {arch!r}. Geçerli: {LINEAR_ARCH!r}, {MLP_ARCH!r}")
