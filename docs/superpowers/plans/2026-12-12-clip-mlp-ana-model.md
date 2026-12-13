# CLIP + MLP Ana Stil Modeli — Uygulama Planı

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Val A4'te en iyi CLIP+MLP(+R50) adayını seçen final Colab notebook'u ve onun kaydettiği checkpoint'i okuyabilen uygulama kodu.

**Architecture:** MLP head tek modülde (`src/style_head.py`) tanımlanır; hem eğitim (`clip_train`) hem uygulama (`style_model`) onu kullanır. Checkpoint `arch` + `head_config` + `clip_subdir` taşır. Aday seçimi mantığı `src/clip_train.py`'de test edilir; notebook sadece çağırır.

**Tech Stack:** Python, PyTorch, torchvision, transformers (CLIPVisionModelWithProjection), numpy, pytest, Colab T4.

**Spec:** `docs/superpowers/specs/2026-12-12-clip-mlp-ana-model-design.md`

## Global Constraints
- Branch: gun-5-cihan (bulutta g5 = c31e2d6 ağacı + origin/main merge + DIP düzeltmesi). Push YOK.
- MLP: LayerNorm(768) → Linear(768,768) → GELU → Dropout(0.4) → Linear(768,14), forward'da L2 normalize; modül adı `net` (fine-tune checkpoint anahtarları `net.0.weight` ... ile uyumlu).
- MLP eğitimi: AdamW lr 5e-4, wd 0.05, label_smoothing 0.1, CosineAnnealingLR(T_max=epochs), 35 epoch, batch 512, seed 42, epoch seçimi val bozuk top-1.
- A4: simulate_a4_55of10 birebir; val seed tabanı 10000, test 20000; çift idx low_light, tek idx glare_angle; torch rastgeleliği seed'e bağlı.
- w ızgarası: (0.0, 0.1, 0.2, 0.25, 0.3, 0.4, 0.5); TTA kapalı; R50 ancak val A4 top-1'i ≥ 0,005 artırırsa.
- Seçim: max val A4 top-1, eşitlikte val temiz top-1. Eşik: choose_threshold(val temiz+val A4), hedef 0.80.
- Eski linear checkpoint'ler (arch "clip_vitl14_linear") yüklenmeye devam eder.
- style_model'in dış arayüzü değişmez: predict_style, is_confident, UNSURE_MESSAGE, FileNotFoundError.

## Review Focus
- Eski linear checkpoint (arch yok ya da "clip_vitl14_linear") → hâlâ Linear olarak yüklenmeli.
- clip_subdir klasörü yok (fine-tune kazandı ama kopyalanmadı) → net FileNotFoundError, o klasör adıyla.
- simulate_a4 küçük/dikdörtgen girdi → (224,224,3) uint8 dönmeli, hata vermemeli.
- Aynı seed iki kez → birebir aynı A4 görüntüsü (torch RNG dahil); global torch RNG'yi bozmamalı.
- Tüm w'ler R50 kuralını geçemezse → w=0 seçilmeli.

---

### Task 1: Ortak head modülü + style_model MLP/fine-tune desteği

**Files:**
- Create: `src/style_head.py`
- Modify: `src/style_model.py`
- Test: `tests/test_style_model.py`

**Interfaces:**
- Produces: `MLPHead(in_dim=768, hidden=768, num_classes=14, drop=0.4, l2_norm=True)` (nn.Module, alt modül `net`); `build_head(arch: str, n_classes: int, head_config: dict | None) -> nn.Module` ("mlp" → MLPHead, "clip_vitl14_linear"/None → nn.Linear(768,n)); `LINEAR_ARCH = "clip_vitl14_linear"`, `MLP_ARCH = "mlp"`.
- style_model `_load` checkpoint'ten `arch`, `head_config`, `clip_subdir` (varsayılan "clip_vitl14") okur.

- [ ] Step 1: Testler: `test_mlp_checkpoint_loads_and_predicts` (arch "mlp", head_config, MLPHead state_dict → predict_style 3 sonuç), `test_clip_subdir_used` (clip_subdir "clip_vitl14_ft", sadece o klasör var → çalışır; `_build_encoder`'a giden yol o klasör), `test_missing_clip_subdir_message` (klasör yok → FileNotFoundError, mesajda "clip_vitl14_ft"), `test_legacy_linear_without_arch_loads` (arch anahtarı yok → Linear).
- [ ] Step 2: Çalıştır, FAIL gör.
- [ ] Step 3: style_head.py ve style_model değişikliği. Docstring'leri MLP'ye göre güncelle.
- [ ] Step 4: `pytest tests/test_style_model.py -q` PASS.
- [ ] Step 5: Commit.

### Task 2: A4 simülasyonu

**Files:** Modify `src/photo_aug.py`; Test `tests/test_photo_aug.py`

**Interfaces:**
- Produces: `simulate_a4(img: np.ndarray, seed: int, mode: str = "glare_angle") -> np.ndarray` (RGB uint8 → (224,224,3) uint8); `A4_MODES = ("low_light", "glare_angle")`. torchvision içeride import edilir; `torch.random.fork_rng()` + `torch.manual_seed(seed)` ile deterministik.

- [ ] Step 1: Testler: `test_a4_shape_dtype` (200×300 ve 20×30 girdi → (224,224,3) uint8), `test_a4_seed_deterministic` (aynı seed eşit, farklı seed farklı), `test_a4_keeps_global_torch_rng` (çağrı öncesi/sonrası `torch.rand(1)` dizisi değişmez), `test_a4_unknown_mode_raises`.
- [ ] Step 2: FAIL. Step 3: uygula (cell_19 tarifi). Step 4: PASS. Step 5: Commit.

### Task 3: Eğitim/seçim yardımcıları

**Files:** Modify `src/clip_train.py`; Test `tests/test_clip_train.py`

**Interfaces:**
- Consumes: Task 1 `MLPHead`, `MLP_ARCH`; Task 2 `simulate_a4`.
- Produces:
  - `DISTORT_MODES` içine `"a4"`: `load_image(..., distort="a4", seed=s)` → `simulate_a4(img, seed=s+i, mode=A4_MODES[(i+1) % 2])` (çift i low_light).
  - `train_mlp_head(Xtr, ytr, Xsel, ysel, hidden=768, drop=0.4, lr=5e-4, wd=0.05, ls=0.1, epochs=35, batch_size=512, seed=42, device="cuda") -> (MLPHead (cpu, eval), best_sel_top1: float)`.
  - `mlp_probs(head, X) -> np.ndarray` (softmax).
  - `sweep_w(clip_p: dict, res_p: dict, y, ws=W_GRID) -> list[dict]` ; clip_p/res_p anahtarları "clean","dist","a4"; satır: {"w", "clean", "dist", "a4"} top-1.
  - `pick_best(cands: dict[str, list[dict]], min_gain=0.005) -> dict` → {"name", "w", "clean", "dist", "a4"}; her aday için w>0 ancak o adayın w=0 a4'ünden ≥ min_gain fazlaysa geçerli; sonra max a4, eşitlikte max clean.
  - `save_head(path, head, class_names, tta, w, threshold, val_top1, arch=LINEAR_ARCH, head_config=None, clip_subdir="clip_vitl14", extra=None)` — mevcut çağrılar bozulmaz.
- [ ] Step 1: Testler: `test_a4_mode_deterministic` (load_image a4 aynı seed eşit), `test_train_mlp_head_learns_separable` (2 sınıf ayrılabilir veri, cpu, epochs=5 → sel top1 ≥ 0.9), `test_pick_best_requires_gain` (w=0.25 a4 +0.003 → w=0 seçilir; +0.01 → 0.25), `test_pick_best_tie_uses_clean`, `test_saved_mlp_head_loads_in_style_model` (save_head arch mlp → style_model predict_style çalışır, olasılıklar mlp_probs ile aynı).
- [ ] Step 2: FAIL. Step 3: uygula. Step 4: `pytest -q` tüm suite PASS. Step 5: Commit.

### Task 4: Final notebook

**Files:** Create `notebooks/04_model_secimi_colab.ipynb` (bir üretici betikle), Modify `requirements.txt` (gerekirse yok).

Hücreler: 1 ayarlar/Drive/src_final.zip/images.zip; 2 split+etiket; 3 donuk CLIP: val/test a4 özellik + R50 a4 olasılıkları (önbellek `clip_cache/{val,test}_a4.npz`, `r50_{val,test}_a4.npz`); 4 donuk MLP eğitimi (train_clean+dist_s100+dist_s101, seçim val_dist_s1); 5 fine-tune CLIP + head yükle, val/test clean/dist(cycle seed1/2)/a4 özellik (`ft_*.npz`); 6 val tablosu + pick_best (adaylar: "frozen_mlp", "ft_mlp"; w=0 → "R50'siz"), eşik; 7 kaydet (linear yedek, yeni head, gerekirse clip_vitl14_ft kopyası); 8 TEST tek sefer + sonuç md + confusion; 9 entegrasyon kontrolü (style_model ile 64 val a4 görüntü, argmax uyumu ≥ %95, CPU süresi).
- [ ] Step 1: üretici betik + `python -m py_compile` her kod hücresi.
- [ ] Step 2: sahte küçük veriyle hücre 4/6 mantık duman testi (bulutta, cpu).
- [ ] Step 3: Commit.

### Task 5: Drive'a yükleme ve Colab çalıştırması
- [ ] src_final.zip + notebook → Drive kod_gun5/ (Drive bağlayıcısı).
- [ ] Kullanıcı hücreleri çalıştırır; çıktıyı okuyup doğrularım (eşik 0,4 değilse kullanıcıya sor).

### Task 6: Yerel repo
- [ ] Yazma + silme izni iste; `git fetch`, `merge origin/main`, `git am` yamalar; `git log`/`status` kontrol. Push yok.
- [ ] Kullanıcıya push komutu ve PR notu.
