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


# --- A4 bozulması, MLP head, w taraması, aday seçimi ---

def test_a4_mode_deterministic_and_seed_based(img_paths):
    a = ct.load_image(img_paths[0], 0, distort="a4", seed=10000)
    b = ct.load_image(img_paths[0], 0, distort="a4", seed=10000)
    c = ct.load_image(img_paths[0], 0, distort="a4", seed=20000)
    assert a.shape == (224, 224, 3) and np.array_equal(a, b)
    assert not np.array_equal(a, c)


def test_a4_mode_matches_simulate_a4(img_paths):
    from src.photo_aug import simulate_a4

    raw = np.asarray(Image.open(img_paths[1]).convert("RGB"))
    # idx 1 (tek) -> glare_angle, seed = taban + idx
    assert np.array_equal(ct.load_image(img_paths[1], 1, distort="a4", seed=100),
                          simulate_a4(raw, seed=101, mode="glare_angle"))
    raw0 = np.asarray(Image.open(img_paths[0]).convert("RGB"))
    assert np.array_equal(ct.load_image(img_paths[0], 0, distort="a4", seed=100),
                          simulate_a4(raw0, seed=100, mode="low_light"))


def test_train_mlp_head_learns_separable():
    Xtr, ytr = _clusters(30, 0)
    Xva, yva = _clusters(10, 1)
    head, sel = ct.train_mlp_head(Xtr, ytr, Xva, yva, epochs=8, batch_size=64, device="cpu")
    from src.style_head import MLPHead
    assert isinstance(head, MLPHead) and not head.training
    assert sel > 0.9
    assert ct.metrics(ct.mlp_probs(head, Xva), yva)["top1"] == pytest.approx(sel)


def test_train_mlp_head_reproducible():
    Xtr, ytr = _clusters(10, 0)
    h1, _ = ct.train_mlp_head(Xtr, ytr, Xtr, ytr, epochs=2, batch_size=32, device="cpu")
    h2, _ = ct.train_mlp_head(Xtr, ytr, Xtr, ytr, epochs=2, batch_size=32, device="cpu")
    assert np.allclose(ct.mlp_probs(h1, Xtr), ct.mlp_probs(h2, Xtr))


def _onehot_probs(pred, n=3):
    p = np.full((len(pred), n), 0.1)
    p[np.arange(len(pred)), pred] = 0.8
    return p


def test_sweep_w_rows():
    y = np.array([0, 1, 2, 0])
    clip = {k: _onehot_probs(np.array([0, 1, 2, 1])) for k in ("clean", "dist", "a4")}
    res = {k: _onehot_probs(np.array([0, 1, 2, 0])) for k in ("clean", "dist", "a4")}
    rows = ct.sweep_w(clip, res, y, ws=(0.0, 0.5))
    assert [r["w"] for r in rows] == [0.0, 0.5]
    assert rows[0]["a4"] == pytest.approx(0.75)
    assert rows[1]["a4"] >= rows[0]["a4"]
    assert set(rows[0]) == {"w", "clean", "dist", "a4"}


def test_sweep_w_without_resnet_only_w0():
    y = np.array([0, 1])
    clip = {k: _onehot_probs(np.array([0, 1])) for k in ("clean", "dist", "a4")}
    rows = ct.sweep_w(clip, None, y)
    assert [r["w"] for r in rows] == [0.0]


def test_pick_best_requires_gain():
    def rows(gain):
        return [{"w": 0.0, "clean": 0.70, "dist": 0.65, "a4": 0.700},
                {"w": 0.25, "clean": 0.71, "dist": 0.66, "a4": 0.700 + gain}]
    assert ct.pick_best({"frozen_mlp": rows(0.003)})["w"] == 0.0
    best = ct.pick_best({"frozen_mlp": rows(0.010)})
    assert best["w"] == 0.25 and best["name"] == "frozen_mlp"


def test_pick_best_across_candidates_and_tie_uses_clean():
    a = [{"w": 0.0, "clean": 0.75, "dist": 0.7, "a4": 0.68}]
    b = [{"w": 0.0, "clean": 0.76, "dist": 0.7, "a4": 0.68}]
    c = [{"w": 0.0, "clean": 0.70, "dist": 0.7, "a4": 0.67}]
    assert ct.pick_best({"a": a, "b": b, "c": c})["name"] == "b"


def test_saved_mlp_head_loads_in_style_model(tmp_path, monkeypatch):
    Xtr, ytr = _clusters(10, 0)
    head, _ = ct.train_mlp_head(Xtr, ytr, Xtr, ytr, epochs=2, batch_size=32, device="cpu")
    names = [f"S{i}" for i in range(14)]
    (tmp_path / "clip_vitl14_ft").mkdir()
    ct.save_head(tmp_path / "style_clip_head.pt", head, names, tta=False, w=0.0, threshold=0.4,
                 val_top1=0.7, arch="mlp", head_config=ct.mlp_config(head),
                 clip_subdir="clip_vitl14_ft", extra={"val_a4_top1": 0.66})
    ck = torch.load(tmp_path / "style_clip_head.pt", weights_only=True)
    assert ck["arch"] == "mlp" and ck["clip_subdir"] == "clip_vitl14_ft"
    assert ck["val_a4_top1"] == pytest.approx(0.66)
    monkeypatch.setattr(sm, "MODEL_DIR", tmp_path)
    monkeypatch.setattr(sm, "_state", None)
    monkeypatch.setattr(sm, "_build_encoder", lambda p: FakeEncoder())
    img = np.zeros((50, 80, 3), np.uint8)
    out = sm.predict_style(img)
    feat = FakeEncoder()(sm.preprocess_for_clip(img)).numpy()
    expected = ct.mlp_probs(head, feat)[0]
    assert out[0][1] == pytest.approx(float(expected.max()), abs=1e-5)


def test_save_head_default_is_linear(tmp_path):
    ct.save_head(tmp_path / "h.pt", torch.nn.Linear(768, 14), ["a"] * 14, tta=False, w=0.0,
                 threshold=0.4, val_top1=0.7)
    ck = torch.load(tmp_path / "h.pt", weights_only=True)
    assert ck["arch"] == "clip_vitl14_linear" and ck["clip_subdir"] == "clip_vitl14"


# --- Final inceleme düzeltmeleri ---

def test_keep_addon_exact_half_point_with_float_error():
    # 113/200 - 112/200 ondalık hatasıyla 0,005'in biraz altında çıkar; kural yine geçmeli
    assert 113 / 200 - 112 / 200 < 0.005
    assert ct.keep_addon(112 / 200, 113 / 200)


def test_cached_npz_interrupted_write_leaves_no_file(tmp_path, monkeypatch):
    path = tmp_path / "val_a4.npz"
    real_savez = np.savez

    def broken_savez(file, **kw):
        with open(file, "wb") as f:
            f.write(b"PK\x03\x04yarim")       # yarım zip
        raise KeyboardInterrupt
    monkeypatch.setattr(np, "savez", broken_savez)
    with pytest.raises(KeyboardInterrupt):
        ct.cached_npz(path, lambda: {"feat": np.zeros((2, 3))})
    assert not path.exists()
    monkeypatch.setattr(np, "savez", real_savez)
    out = ct.cached_npz(path, lambda: {"feat": np.ones((2, 3))})
    assert path.exists() and out["feat"].sum() == 6
    again = ct.cached_npz(path, lambda: pytest.fail("önbellek okunmalıydı"))
    assert again["feat"].sum() == 6


def _fake_clip_dir(d, weights=True):
    d.mkdir(parents=True)
    (d / "config.json").write_text("{}")
    if weights:
        (d / "model.safetensors").write_bytes(b"w" * 10)


def test_copy_clip_dir_recopies_when_weights_missing(tmp_path):
    src, dst = tmp_path / "ft", tmp_path / "models" / "clip_vitl14_ft"
    _fake_clip_dir(src)
    _fake_clip_dir(dst, weights=False)          # yarıda kalmış eski kopya
    assert ct.copy_clip_dir(src, dst) is True
    assert (dst / "model.safetensors").read_bytes() == b"w" * 10
    assert ct.copy_clip_dir(src, dst) is False  # tamsa tekrar kopyalamaz
    assert not (tmp_path / "models" / "clip_vitl14_ft.partial").exists()


def test_incomplete_clip_folder_gives_file_not_found(tmp_path, monkeypatch):
    (tmp_path / "clip_vitl14").mkdir()
    (tmp_path / "clip_vitl14" / "config.json").write_text("{}")   # ağırlık yok
    ct.save_head(tmp_path / "style_clip_head.pt", torch.nn.Linear(768, 14), [f"S{i}" for i in range(14)],
                 tta=False, w=0.0, threshold=0.4, val_top1=0.7)
    monkeypatch.setattr(sm, "MODEL_DIR", tmp_path)
    monkeypatch.setattr(sm, "_state", None)
    with pytest.raises(FileNotFoundError, match="clip_vitl14"):
        sm.predict_style(np.zeros((40, 40, 3), np.uint8))
