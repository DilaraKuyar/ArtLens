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
