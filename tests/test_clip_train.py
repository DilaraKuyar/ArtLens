"""clip_train testleri: gerçek CLIP yerine küçük sahte kodlayıcı, gerçek WikiArt yerine
geçici klasörde küçük renkli resimler."""

import numpy as np
import pytest
import torch
from PIL import Image

from src import clip_train as ct
from src import style_model as sm


class FakeEncoder:
    def __init__(self):
        g = torch.Generator().manual_seed(0)
        self.proj = torch.randn(3, 768, generator=g)

    def __call__(self, x):
        return x.float().mean(dim=(2, 3)) @ self.proj


@pytest.fixture
def img_paths(tmp_path):
    rng = np.random.default_rng(0)
    paths = []
    for i in range(7):
        arr = rng.integers(0, 256, size=(64, 64, 3), dtype=np.uint8)
        p = tmp_path / f"{i}.jpg"
        Image.fromarray(arr).save(p)
        paths.append(str(p))
    return paths


def test_extract_shapes_and_normalized(img_paths):
    out = ct.extract_features(img_paths, FakeEncoder(), batch_size=3, flip=True, num_workers=0)
    assert out["feat"].shape == (7, 768)
    assert out["feat_flip"].shape == (7, 768)
    assert np.allclose(np.linalg.norm(out["feat"].astype(np.float32), axis=1), 1, atol=1e-2)


def test_extract_without_flip_has_no_flip_key(img_paths):
    out = ct.extract_features(img_paths, FakeEncoder(), num_workers=0)
    assert "feat_flip" not in out


def test_distorted_deterministic_and_different(img_paths):
    a = ct.extract_features(img_paths, FakeEncoder(), distort="cycle", seed=3, num_workers=0)
    b = ct.extract_features(img_paths, FakeEncoder(), distort="cycle", seed=3, num_workers=0)
    clean = ct.extract_features(img_paths, FakeEncoder(), num_workers=0)
    assert np.array_equal(a["feat"], b["feat"])
    assert not np.allclose(a["feat"], clean["feat"])


def test_seed_changes_distortion(img_paths):
    a = ct.extract_features(img_paths, FakeEncoder(), distort="random", seed=1, num_workers=0)
    b = ct.extract_features(img_paths, FakeEncoder(), distort="random", seed=2, num_workers=0)
    assert not np.array_equal(a["feat"], b["feat"])


def test_dip_changes_features(img_paths):
    a = ct.extract_features(img_paths, FakeEncoder(), dip=True, num_workers=0)
    b = ct.extract_features(img_paths, FakeEncoder(), num_workers=0)
    assert not np.allclose(a["feat"], b["feat"])


def test_unknown_distort_mode_raises(img_paths):
    with pytest.raises(ValueError):
        ct.extract_features(img_paths, FakeEncoder(), distort="sometimes", num_workers=0)


def _clusters(n_per, seed):
    rng = np.random.default_rng(seed)
    centers = np.random.default_rng(99).normal(size=(14, 768))
    X = np.concatenate([c + 0.3 * rng.normal(size=(n_per, 768)) for c in centers])
    X /= np.linalg.norm(X, axis=1, keepdims=True)
    y = np.repeat(np.arange(14), n_per)
    return X.astype(np.float32), y


def test_train_head_learns_separable():
    Xtr, ytr = _clusters(30, 0)
    Xva, yva = _clusters(10, 1)
    head, grid = ct.train_head(Xtr, ytr, Xva, yva, lrs=(1e-3, 3e-3), weight_decays=(0.0, 1e-3),
                               epochs=30, device="cpu")
    assert len(grid) == 4
    assert ct.metrics(ct.head_probs(head, Xva), yva)["top1"] > 0.9


def test_metrics_known_values():
    probs = np.array([[0.6, 0.3, 0.1, 0.0], [0.1, 0.2, 0.3, 0.4], [0.5, 0.4, 0.05, 0.05]])
    y = np.array([0, 0, 1])   # 2. satırda 0 ilk 3te değil
    m = ct.metrics(probs, y)
    assert m["top1"] == pytest.approx(1 / 3)
    assert m["top3"] == pytest.approx(2 / 3)
    assert 0 <= m["f1"] <= 1


def test_choose_threshold_picks_lowest_meeting_target():
    # güveni 0,6 ve üstü olanlar doğru (0,9 ve 0,7), 0,55 ve 0,58 olanlar yanlış
    probs = np.array([[0.9, 0.1], [0.7, 0.3], [0.45, 0.55], [0.42, 0.58]])
    y = np.array([0, 0, 0, 0])
    assert ct.choose_threshold(probs, y, candidates=(0.3, 0.4, 0.5, 0.6, 0.7), target=0.8) == 0.6
    probs2 = np.array([[0.9, 0.1], [0.6, 0.4], [0.2, 0.8]])
    y2 = np.array([0, 0, 1])
    assert ct.choose_threshold(probs2, y2, candidates=(0.3, 0.4, 0.5), target=0.8) == 0.3


def test_choose_threshold_falls_back_to_highest():
    probs = np.array([[0.9, 0.1], [0.9, 0.1]])
    y = np.array([1, 1])
    assert ct.choose_threshold(probs, y, candidates=(0.3, 0.5), target=0.8) == 0.5


def test_addon_kept_only_with_gain():
    assert ct.keep_addon(0.700, 0.706)
    assert not ct.keep_addon(0.700, 0.703)


def test_saved_head_loads_in_style_model(tmp_path, monkeypatch):
    Xtr, ytr = _clusters(10, 0)
    head, _ = ct.train_head(Xtr, ytr, Xtr, ytr, lrs=(1e-3,), weight_decays=(0.0,), epochs=5,
                            device="cpu")
    names = [f"S{i}" for i in range(14)]
    (tmp_path / "clip_vitl14").mkdir()
    ct.save_head(tmp_path / "style_clip_head.pt", head, names, tta=True, w=0.0, threshold=0.45,
                 val_top1=0.7)
    monkeypatch.setattr(sm, "MODEL_DIR", tmp_path)
    monkeypatch.setattr(sm, "_state", None)
    monkeypatch.setattr(sm, "_build_encoder", lambda p: FakeEncoder())
    out = sm.predict_style(np.zeros((50, 80, 3), np.uint8))
    assert len(out) == 3 and out[0][0] in names
    assert sm.CONFIDENCE_THRESHOLD == pytest.approx(0.45)


def test_resnet_probs_shape(img_paths):
    model = torch.nn.Sequential(torch.nn.AdaptiveAvgPool2d(1), torch.nn.Flatten(),
                                torch.nn.Linear(3, 14))
    out = ct.resnet_probs(img_paths, model, distort="cycle", seed=3, flip=True, num_workers=0,
                          device="cpu")
    assert out["probs"].shape == (7, 14)
    assert out["probs_flip"].shape == (7, 14)
    assert np.allclose(out["probs"].sum(1), 1, atol=1e-4)


def test_returned_head_matches_grid_best_accuracy():
    """Kaydedilen katman (x10 ölçek ağırlığa katılmış) eğitimdeki val doğruluğunu birebir vermeli."""
    Xtr, ytr = _clusters(20, 0)
    Xva, yva = _clusters(8, 5)
    head, grid = ct.train_head(Xtr, ytr, Xva, yva, lrs=(1e-3,), weight_decays=(0.0,), epochs=100,
                               device="cpu")
    best = max(g["val_top1"] for g in grid)
    probs = ct.head_probs(head, Xva)
    assert ct.metrics(probs, yva)["top1"] == pytest.approx(best)
    # ölçek katılmazsa olasılıklar düzleşir (~1/14) ve güven eşiği anlamsız olur
    assert probs.max(1).mean() > 0.5


def test_combine_probs():
    a, af = np.array([[1.0, 0.0]]), np.array([[0.0, 1.0]])
    r, rf = np.array([[0.2, 0.8]]), np.array([[0.4, 0.6]])
    assert np.allclose(ct.combine_probs(a, af, r, rf, tta=False, w=0.0), [[1.0, 0.0]])
    assert np.allclose(ct.combine_probs(a, af, r, rf, tta=True, w=0.0), [[0.5, 0.5]])
    assert np.allclose(ct.combine_probs(a, af, r, rf, tta=False, w=0.5), [[0.6, 0.4]])
    assert np.allclose(ct.combine_probs(a, af, r, rf, tta=True, w=0.5), [[0.4, 0.6]])


def test_resnet_tensor_matches_app_transform():
    from torchvision import transforms
    img = np.random.default_rng(0).integers(0, 256, size=(90, 140, 3), dtype=np.uint8)
    app = transforms.Compose([transforms.Resize((256, 256)), transforms.CenterCrop(224),
                              transforms.ToTensor(),
                              transforms.Normalize(ct.RESNET_MEAN, ct.RESNET_STD)])
    ours = ct._resnet_tensor(img)
    assert ours.shape == (3, 224, 224)
    assert torch.allclose(ours, app(Image.fromarray(img)), atol=0.05)
