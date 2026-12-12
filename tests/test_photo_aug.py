import cv2
import numpy as np
import pytest

from src.photo_aug import KINDS, photo_distort


def _img(h=256, w=256, seed=0):
    rng = np.random.default_rng(seed)
    base = rng.integers(40, 200, size=(h // 8 + 1, w // 8 + 1, 3), dtype=np.uint8)
    return cv2.resize(base, (w, h), interpolation=cv2.INTER_CUBIC)


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("shape", [(256, 256), (64, 48)])
def test_shape_dtype_kept(kind, shape):
    img = _img(*shape)
    out = photo_distort(img, np.random.default_rng(1), kind)
    assert out.shape == img.shape
    assert out.dtype == np.uint8


@pytest.mark.parametrize("kind", KINDS)
def test_tiny_image(kind):
    img = _img(32, 32)
    out = photo_distort(img, np.random.default_rng(2), kind)
    assert out.shape == (32, 32, 3)


def test_seed_deterministic():
    img = _img()
    a = photo_distort(img, np.random.default_rng(42))
    b = photo_distort(img, np.random.default_rng(42))
    assert np.array_equal(a, b)


def test_low_light_darker():
    img = _img()
    out = photo_distort(img, np.random.default_rng(3), "low_light")
    assert out.mean() < img.mean() * 0.75


def test_glare_adds_bright():
    img = _img()
    out = photo_distort(img, np.random.default_rng(4), "glare")

    def bright_frac(x):
        hsv = cv2.cvtColor(x, cv2.COLOR_RGB2HSV)
        return float((hsv[..., 2] >= 235).mean())

    assert bright_frac(out) > bright_frac(img) + 0.01


def test_unknown_kind_raises():
    with pytest.raises(ValueError):
        photo_distort(_img(), np.random.default_rng(0), "sepia")


def test_input_not_modified():
    img = _img()
    copy = img.copy()
    photo_distort(img, np.random.default_rng(5), "angle")
    assert np.array_equal(img, copy)


# --- A4 + telefon simülasyonu (fine-tune hücresinin simulate_a4_55of10 tarifi) ---

import torch  # noqa: E402

from src.photo_aug import A4_MODES, simulate_a4  # noqa: E402


@pytest.mark.parametrize("shape", [(200, 300, 3), (20, 30, 3)])
@pytest.mark.parametrize("mode", A4_MODES)
def test_a4_shape_dtype(shape, mode):
    img = np.random.default_rng(0).integers(0, 256, size=shape, dtype=np.uint8)
    out = simulate_a4(img, seed=5, mode=mode)
    assert out.shape == (224, 224, 3) and out.dtype == np.uint8


def test_a4_seed_deterministic():
    img = np.random.default_rng(1).integers(0, 256, size=(120, 90, 3), dtype=np.uint8)
    a, b = simulate_a4(img, seed=7), simulate_a4(img, seed=7)
    c = simulate_a4(img, seed=8)
    assert np.array_equal(a, b)
    assert not np.array_equal(a, c)


def test_a4_keeps_global_torch_rng():
    img = np.zeros((64, 64, 3), np.uint8)
    torch.manual_seed(123)
    expected = torch.rand(3)
    torch.manual_seed(123)
    simulate_a4(img, seed=1)
    assert torch.equal(torch.rand(3), expected)


def test_a4_unknown_mode_raises():
    with pytest.raises(ValueError, match="screen"):
        simulate_a4(np.zeros((32, 32, 3), np.uint8), seed=0, mode="screen")


def test_a4_input_not_modified():
    img = np.full((50, 60, 3), 100, np.uint8)
    simulate_a4(img, seed=3)
    assert (img == 100).all()
