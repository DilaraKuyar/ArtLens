"""style_model testleri. Gerçek CLIP (1,2 GB) indirilmez: kodlayıcı ve ResNet50,
küçük sahte modellerle değiştirilir; doğrusal katman ve checkpoint gerçektir."""

import numpy as np
import pytest
import torch

from src import style_model as sm

CLASSES = [f"Style{i}" for i in range(14)]


class FakeEncoder:
    """(N, 3, 224, 224) -> (N, 768): kanal ortalamalarından türetilmiş özellik."""

    def __init__(self):
        g = torch.Generator().manual_seed(0)
        self.proj = torch.randn(3, 768, generator=g)

    def __call__(self, x):
        assert x.shape[1:] == (3, 224, 224)
        return x.mean(dim=(2, 3)) @ self.proj


def _write_model_dir(tmp_path, tta=False, w=0.0, threshold=0.35):
    (tmp_path / "clip_vitl14").mkdir()
    head = torch.nn.Linear(768, 14)
    torch.save({"arch": "clip_vitl14_linear", "class_names": CLASSES, "feature": "image_embeds",
                "state_dict": head.state_dict(), "tta_flip": tta,
                "ensemble_resnet_weight": w, "threshold": threshold, "val_top1": 0.7},
               tmp_path / "style_clip_head.pt")
    return tmp_path


@pytest.fixture
def model_dir(tmp_path, monkeypatch):
    def use(**kw):
        d = _write_model_dir(tmp_path, **kw)
        monkeypatch.setattr(sm, "MODEL_DIR", d)
        monkeypatch.setattr(sm, "_state", None)
        monkeypatch.setattr(sm, "_build_encoder", lambda path: FakeEncoder())
        monkeypatch.setattr(sm, "_build_resnet",
                            lambda path: (lambda img: torch.full((14,), 1 / 14)))
        return d
    return use


def _img(h=200, w=300):
    rng = np.random.default_rng(0)
    return rng.integers(0, 256, size=(h, w, 3), dtype=np.uint8)


def test_returns_top3_sorted(model_dir):
    model_dir()
    out = sm.predict_style(_img())
    assert len(out) == 3
    assert all(isinstance(n, str) and n in CLASSES for n, _ in out)
    probs = [p for _, p in out]
    assert probs == sorted(probs, reverse=True)


def test_probs_valid(model_dir):
    model_dir(tta=True)
    out = sm.predict_style(_img())
    assert all(0.0 <= p <= 1.0 for _, p in out)
    assert sum(p for _, p in out) <= 1.0 + 1e-6


def test_grayscale_like_and_rect_input(model_dir):
    model_dir()
    gray = np.repeat(_img(20, 300)[..., :1], 3, axis=2)
    assert len(sm.predict_style(gray)) == 3


def test_missing_model_message(tmp_path, monkeypatch):
    monkeypatch.setattr(sm, "MODEL_DIR", tmp_path / "yok")
    monkeypatch.setattr(sm, "_state", None)
    with pytest.raises(FileNotFoundError, match="artlens/models"):
        sm.predict_style(_img())


def test_ensemble_without_resnet_raises(model_dir):
    model_dir(w=0.5)                      # style_resnet50.pt yok
    with pytest.raises(FileNotFoundError, match="style_resnet50.pt"):
        sm.predict_style(_img())


def test_ensemble_mixes_resnet(model_dir):
    d = model_dir(w=0.5)
    (d / "style_resnet50.pt").write_bytes(b"x")   # varlık kontrolü için; yükleyici sahte
    out = sm.predict_style(_img())
    # ResNet düzgün dağılım verdiği için en yüksek olasılık 0,5*clip + 0,5/14'ten küçük olamaz
    assert out[0][1] >= 0.5 / 14


def test_threshold_from_checkpoint(model_dir):
    model_dir(threshold=0.35)
    sm.predict_style(_img())
    assert sm.CONFIDENCE_THRESHOLD == pytest.approx(0.35)
    assert sm.is_confident([("A", 0.36)])
    assert not sm.is_confident([{"name": "A", "confidence": 0.34}])


def test_is_confident_both_formats():
    assert not sm.is_confident([])
    assert sm.is_confident([{"name": "A", "confidence": 0.99}])
    assert sm.is_confident([("A", 0.99)])


def test_preprocess_squashes_to_224():
    x = sm.preprocess_for_clip(_img(300, 100))
    assert tuple(x.shape) == (1, 3, 224, 224)
    assert x.dtype == torch.float32


def test_unsure_message_kept():
    assert sm.UNSURE_MESSAGE


def test_real_transformers_encoder_from_local_dir(tmp_path):
    """Gerçek transformers yükleyicisi: küçük rastgele bir CLIP, internetsiz yerel klasörden."""
    from transformers import CLIPVisionConfig, CLIPVisionModelWithProjection

    cfg = CLIPVisionConfig(hidden_size=32, intermediate_size=64, num_hidden_layers=1,
                           num_attention_heads=2, image_size=224, patch_size=14,
                           projection_dim=768)
    CLIPVisionModelWithProjection(cfg).save_pretrained(tmp_path / "clip")
    encode = sm._build_encoder(tmp_path / "clip")
    out = encode(sm.preprocess_for_clip(_img()))
    assert tuple(out.shape) == (1, 768)


# --- MLP head ve fine-tune CLIP klasörü (clip_subdir) ---

MLP_CFG = {"in_dim": 768, "hidden": 768, "drop": 0.4, "l2_norm": True}


def _write_mlp_dir(tmp_path, clip_subdir="clip_vitl14", make_clip_dir=True, w=0.0):
    from src.style_head import MLPHead

    if make_clip_dir:
        (tmp_path / clip_subdir).mkdir()
    head = MLPHead(768, 768, 14, 0.4, True)
    torch.save({"arch": "mlp", "head_config": MLP_CFG, "clip_subdir": clip_subdir,
                "class_names": CLASSES, "state_dict": head.state_dict(), "tta_flip": False,
                "ensemble_resnet_weight": w, "threshold": 0.4}, tmp_path / "style_clip_head.pt")
    return head


def _use_dir(monkeypatch, d, seen=None):
    monkeypatch.setattr(sm, "MODEL_DIR", d)
    monkeypatch.setattr(sm, "_state", None)

    def fake_encoder(path):
        if seen is not None:
            seen.append(path)
        return FakeEncoder()
    monkeypatch.setattr(sm, "_build_encoder", fake_encoder)


def test_mlp_checkpoint_loads_and_predicts(tmp_path, monkeypatch):
    head = _write_mlp_dir(tmp_path)
    _use_dir(monkeypatch, tmp_path)
    out = sm.predict_style(_img())
    assert len(out) == 3
    # Uygulamanın olasılığı, head'in normalize özellikteki softmax'ı ile aynı olmalı
    x = sm.preprocess_for_clip(_img())
    feat = torch.nn.functional.normalize(FakeEncoder()(x), dim=1)
    with torch.no_grad():
        expected = torch.softmax(head.eval()(feat), 1)[0]
    assert out[0][1] == pytest.approx(float(expected.max()), abs=1e-5)


def test_clip_subdir_used(tmp_path, monkeypatch):
    _write_mlp_dir(tmp_path, clip_subdir="clip_vitl14_ft")
    seen = []
    _use_dir(monkeypatch, tmp_path, seen)
    sm.predict_style(_img())
    assert seen and seen[0].name == "clip_vitl14_ft"


def test_missing_clip_subdir_message(tmp_path, monkeypatch):
    _write_mlp_dir(tmp_path, clip_subdir="clip_vitl14_ft", make_clip_dir=False)
    _use_dir(monkeypatch, tmp_path)
    with pytest.raises(FileNotFoundError, match="clip_vitl14_ft"):
        sm.predict_style(_img())


def test_legacy_linear_without_arch_loads(tmp_path, monkeypatch):
    (tmp_path / "clip_vitl14").mkdir()
    torch.save({"class_names": CLASSES, "state_dict": torch.nn.Linear(768, 14).state_dict(),
                "threshold": 0.4}, tmp_path / "style_clip_head.pt")
    _use_dir(monkeypatch, tmp_path)
    assert len(sm.predict_style(_img())) == 3


def test_unknown_arch_raises(tmp_path, monkeypatch):
    (tmp_path / "clip_vitl14").mkdir()
    torch.save({"arch": "transformer", "class_names": CLASSES, "state_dict": {}},
               tmp_path / "style_clip_head.pt")
    _use_dir(monkeypatch, tmp_path)
    with pytest.raises(FileNotFoundError, match="transformer"):
        sm.predict_style(_img())


# --- Bozuk model dosyası uygulamayı çökertmemeli ---

def test_corrupt_head_file_gives_file_not_found(tmp_path, monkeypatch):
    (tmp_path / "clip_vitl14").mkdir()
    (tmp_path / "style_clip_head.pt").write_bytes(b"bu bir checkpoint degil")
    _use_dir(monkeypatch, tmp_path)
    with pytest.raises(FileNotFoundError, match="style_clip_head.pt"):
        sm.predict_style(_img())


def test_head_state_mismatch_gives_file_not_found(tmp_path, monkeypatch):
    (tmp_path / "clip_vitl14").mkdir()
    torch.save({"arch": "mlp", "class_names": CLASSES,
                "state_dict": torch.nn.Linear(768, 14).state_dict()},   # mimariyle uyuşmuyor
               tmp_path / "style_clip_head.pt")
    _use_dir(monkeypatch, tmp_path)
    with pytest.raises(FileNotFoundError, match="bozuk"):
        sm.predict_style(_img())
