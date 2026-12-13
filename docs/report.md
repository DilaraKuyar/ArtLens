# ArtLens: End-to-End Artwork Recognition and Style Classification from Real-World Photographs

**Course:** COMP 4360 — Digital Image Processing (Final Project Report)  
**Institution:** Yaşar University, Department of Computer Engineering  
**Date:** December 2026  
**Group Members:**
- Cihan Kudret Malçok *(Person 1 — Dataset Preparation & Deep Learning Style Classification)*
- Miray Yıldırım *(Person 2 — Digital Image Processing Pipeline)*
- Dilara Kuyar *(Person 3 — Classical Features, SVM Baseline, Artwork Matching & Threshold Calibration)*
- İsmail Buğra Akgün *(Person 4 — Gradio Application, System Integration, Metadata Card & Mobile Client)*

---

## Abstract

Museum and gallery visitors often encounter artworks without immediately knowing their historical movement, creator, or context. Recognizing paintings from handheld smartphone photographs is challenging because real-world captures suffer from perspective distortion, surrounding frames and backgrounds, uneven gallery lighting, specular glare on glass or glossy prints, and subtle visual boundaries between closely related art movements. In this project, we present **ArtLens**, an end-to-end digital image processing (DIP) and computer vision system that transforms a raw photograph into an interactive artwork information card and top-3 artistic style predictions. The system combines four modular components communicating through a unified RGB `uint8` interface: (1) a configurable five-stage DIP pipeline (`detect`, `perspective`, `glare`, `white_balance`, `clahe`), (2) artistic style classification benchmarked across classical handcrafted features (HSV color histogram + Uniform LBP + GLCM with RBF-SVM), fine-tuned CNNs (ResNet18, ResNet50), and a fine-tuned Vision Transformer (CLIP ViT-L/14 + MLP head) over 14 balanced WikiArt movements (28,532 paintings), (3) two-stage artwork instance retrieval combining an L2-normalized `float16` ResNet50 embedding index with SIFT/ORB + RANSAC geometric verification over the top-50 CNN candidates and an out-of-dataset similarity threshold, and (4) a local-first Gradio web interface (plus an optional FastAPI/Expo mobile client). On the 4,280-image held-out WikiArt test split, top-1 style accuracy progresses from 31.4% (classical SVM) to 60.5% (ResNet18), 63.0% (ResNet50), and 76.1% (fine-tuned CLIP ViT-L/14 + MLP, 94.6% top-3). On 45 real smartphone photographs of printed artworks, enabling our DIP pipeline boosts artwork matching top-1 accuracy more than six-fold (from 9% to 56%) while raising top-3 style accuracy from 73% to 89%.

---

## 3. Introduction

### 3.1 Problem Statement and Motivation
Art museums and exhibitions present thousands of paintings spanning centuries of stylistic evolution. While audio guides and wall placards provide curated background, they are often unavailable in crowded galleries, art books, or informal settings. A lightweight, camera-driven "digital museum guide" that identifies both the **specific painting** (title, artist, genre, creation date) and its **artistic style** (e.g., Impressionism, Baroque, Surrealism) directly from a photograph makes art history immediately accessible.

### 3.2 Key Challenges
Building a system that works reliably on handheld photographs—not merely on clean digital scans—exposes four fundamental image processing and machine learning challenges:
1. **Geometric distortion and background clutter:** Smartphone photos are rarely aligned perpendicular to the canvas; they capture walls, tables, frames, or paper borders at oblique angles.
2. **Photometric degradation:** Gallery spotlights, window reflections, and glossy paper prints introduce warm/cool color casts, low local contrast, and bright desaturated glare spots.
3. **Fine-grained stylistic ambiguity:** Neighboring historical movements such as *Impressionism* and *Post-Impressionism*, or *Realism*, *Romanticism*, and *Symbolism*, share overlapping brushwork and palettes.
4. **Open-set rejection:** A real user may photograph a painting that is **not** in our reference database. Returning a confident wrong artwork card damages trust; the system must gracefully reject out-of-dataset images and display only style predictions.

### 3.3 Project Scope and System Architecture
ArtLens addresses these challenges with a strictly modular four-component pipeline (`src/pipeline.py`). Every module exchanges standard `RGB, uint8, (H, W, 3)` NumPy arrays:

```text
Camera / Upload (EXIF-corrected, max side 1600 px)
        │
        ▼
[1] DIP Preprocessing — src/preprocess.py (Person 2)
    detect -> perspective + border trim -> glare inpainting -> gray-world WB -> LAB CLAHE
        │
        ├──────────────────────────────┐
        ▼                              ▼
[2] Style Classifier (Person 1)   [3] Artwork Matcher (Person 3)
    src/style_model.py                src/matcher.py + src/local_match.py
    Top-3 (style, probability)        ResNet50 float16 cosine index -> (idx, score)
    + confidence check (>= 0.4)       (+ SIFT/ORB RANSAC verification on top-50)
        │                              │
        │                              ▼
        │                       score >= MATCH_THRESHOLD?
        │                        ├── Yes -> metadata.csv lookup (title, artist, style, genre, date)
        │                        └── No  -> "Not found in dataset" (styles only)
        └──────────────┬───────────────┘
                       ▼
[4] Gradio Web App & HTML Info Card — app.py, src/card.py (Person 4)
```

---

## 4. Methodology

### 4.1 Digital Image Processing (DIP) Pipeline (`src/preprocess.py`)
Every photograph entering the pipeline is first EXIF-transposed (`PIL.ImageOps.exif_transpose`) and downscaled so its longest side does not exceed 1,600 pixels (`cv2.INTER_AREA`, preserving aspect ratio without upscaling). Our five-stage DIP module exposes `preprocess(img, steps=None)` and `preprocess_stages(img, steps=None)` so any subset of steps can be toggled independently for live demonstration and ablation experiments:

1. **Painting Detection (`detect`):** The input is downscaled to `DETECT_MAX_SIDE = 800` px for speed and noise suppression. Because paintings sometimes separate from frames or walls by hue rather than luminance, we apply `5×5` Gaussian smoothing and median-adaptive Canny edge detection independently across the R, G, and B channels and combine them with bitwise OR. Probabilistic Hough lines (`HoughLinesP`) extract long boundary segments; spurious texture lines inside the painting are filtered out by requiring `MIN_LINE_CONTINUITY = 0.85` edge pixel support along each segment. Candidate quadrilaterals formed by intersecting horizontal and vertical line pairs are validated for convexity, area (`>= 10%` of image), aspect ratio (`1:3` to `3:1`), corner angles (`55°–125°`), and minimum four-side edge support (`MIN_EDGE_SUPPORT = 0.5`). If Hough line pairing finds no valid quadrilateral, a morphological closing + convex hull fallback is attempted; if still unreliable, the image passes unchanged.
2. **Perspective Rectification and Border Trimming (`perspective`):** Detected corners are ordered `[top-left, top-right, bottom-right, bottom-left]` and rectified via planar homography (`cv2.getPerspectiveTransform`, `cv2.warpPerspective` with bicubic interpolation). Next, `trim_borders` computes Sobel horizontal and vertical texture energy profiles to strip uniform screen bezels or dark frame margins (capped at `TRIM_MAX_FRAC = 15%` per side).
3. **Specular Glare Removal (`glare`):** Executed *before* color adjustments so original specular highlights remain identifiable. Pixels in HSV space with very high value (`V >= 235`) and very low saturation (`S <= 40`) form a binary glare mask. After `3×3` morphological opening to discard isolated noise, if the mask occupies between `0%` and `15%` (`GLARE_MAX_FRAC = 0.15`) of the painting (preventing genuine white sky/canvas regions from being erased), it is dilated (`5×5`) and reconstructed via Telea fast-marching inpainting (`cv2.INPAINT_TELEA`, radius 5; Telea, 2004).
4. **White Balance (`white_balance`):** We apply damped gray-world color constancy (Buchsbaum, 1980). Because paintings frequently possess an intentional dominant palette (e.g., warm chiaroscuro in Baroque art), full gray-world correction can wash out artistic warmth. We therefore apply half-strength exponent scaling (`WB_STRENGTH = 0.5`) with per-channel gains clipped to `[0.75, 1.33]`.
5. **Local Contrast Enhancement (`clahe`):** Converting `RGB → CIE LAB`, we apply Contrast Limited Adaptive Histogram Equalization (`clipLimit = 2.0`, `tileGridSize = (8, 8)`; Zuiderveld, 1994) strictly to the luminance (`L`) channel, restoring faded print detail without shifting chromaticity (`a, b`).

### 4.2 AI / Machine Learning Components

#### 4.2.1 Classical Feature Extraction and SVM Baseline (`src/classical.py`)
To quantify how much representation learning improves over traditional image descriptors, we implement a 68-dimensional handcrafted feature vector extracted after resizing every painting to `256×256` px (ensuring consistent spatial scale for texture neighborhoods):
- **HSV Color Histogram (32 dims):** 1D histograms over H (16 bins, `[0, 180)`), S (8 bins, `[0, 256)`), and V (8 bins, `[0, 256)`), each L1-normalized per channel for resolution invariance.
- **Uniform Local Binary Patterns — LBP (18 dims; Ojala et al., 2002):** Computed on grayscale with radius `R = 2`, neighbors `P = 16`, `method = "uniform"`, yielding `P + 2 = 18` L1-normalized bins capturing micro-textures (edges, corners, brushstroke uniformity).
- **Gray-Level Co-occurrence Matrix — GLCM (18 dims; Haralick et al., 1973):** Grayscale intensities quantized to 32 levels; symmetric normalized co-occurrence matrices across distances `d ∈ {1, 2, 4}` and four orientations `{0°, 45°, 90°, 135°}` averaged over angles for rotation invariance across six properties (`contrast`, `dissimilarity`, `homogeneity`, `energy`, `correlation`, `ASM`).

Features are standardized (`StandardScaler`) and classified with an RBF-kernel Support Vector Machine (`SVC`, `class_weight="balanced"`, `seed=42`; Cortes & Vapnik, 1995). Training on 300 paintings per style (`4,200` balanced samples) and tuning `C ∈ {1, 5, 10, 20}` on the validation split selects `C = 5.0`. Both Top-1 and Top-3 accuracy (via one-vs-rest `decision_function` rankings) are reported alongside Macro-F1.

#### 4.2.2 Deep Learning Style Classification (`src/style_model.py`, `src/style_head.py`)
We trained and compared three progressively stronger transfer-learning architectures on the identical 14-style split (`19,972` train / `4,280` val / `4,280` test):
1. **ResNet18 & ResNet50 Fine-Tuning (He et al., 2016):** ImageNet-pretrained backbones (`IMAGENET1K_V1` for ResNet18, `IMAGENET1K_V2` for ResNet50) with a 14-way linear classifier, trained with `CrossEntropyLoss` (`label_smoothing = 0.1`), `AdamW`, cosine learning rate decay, `RandomResizedCrop(scale=(0.35, 1.0))`, and horizontal flips (2 epochs head-only at `lr = 1e-3`, followed by 6 epochs full-network at `lr = 1e-4`).
2. **Fine-Tuned CLIP ViT-L/14 + MLP Head (Radford et al., 2021):** Because ImageNet emphasizes everyday objects rather than artistic movements, ResNet50 plateaued at 63.0% top-1. To bridge this domain gap without external APIs (100% local offline inference via `local_files_only=True`), we fine-tuned the last two transformer blocks of OpenAI's open-source CLIP ViT-L/14 vision encoder paired with a two-layer MLP head (`LayerNorm → Linear(768, 768) → GELU → Dropout(0.4) → Linear(768, 14)`). Model selection was performed on validation splits under clean, generic-distortion, and simulated A4 smartphone-photo conditions (`src/photo_aug.py`). A confidence threshold of `0.40` flags uncertain style predictions with an explicit user warning.

#### 4.2.3 Two-Stage Artwork Matching and Threshold Calibration (`src/matcher.py`, `src/local_match.py`, `src/eval_matching.py`)
Identifying the *exact painting* among tens of thousands of artworks requires both speed and geometric precision:
- **Stage 1 — Global ResNet50 Embedding Index (`src/matcher.py`):** Using an untuned ImageNet ResNet50 (`fc = Identity()`), we extract 2,048-dimensional `avgpool` descriptors for all 28,532 indexed paintings, L2-normalize in `float32`, and store them as `float16` (`models/features.npy`, ~117 MB) alongside their original WikiArt `idx` keys (`models/feature_ids.npy`). At query time, the image is resized to `256×256` and center-cropped to `224×224` (matching the squashed dataset preparation), encoded, and scored via chunked `float32` NumPy matrix-vector inner products (`chunk_size = 16,384`) to avoid `float16` accumulation drift while keeping RAM overhead minimal.
- **Stage 2 — SIFT / ORB Geometric Verification on Top-50 Candidates (`src/local_match.py`):** Exhaustive keypoint matching across 28.5k–100k artworks is computationally prohibitive. Instead, Stage 1 narrows the catalog to the top `K = 50` candidates (`find_top_k(img, k=50)`), and Stage 2 extracts up to 1,000 **SIFT** (Lowe, 2004) or **ORB** (Rublee et al., 2011) keypoints (`max_side = 512`), filters correspondences with Lowe's ratio test (`0.75` for SIFT `NORM_L2`, `0.80` for ORB `NORM_HAMMING`), and estimates a planar homography via **RANSAC** (`reprojThreshold = 5.0`; Fischler & Bolles, 1981). Candidates are re-ranked by `(inliers, good_matches, cnn_score)`.
- **Open-Set Threshold Calibration (`src/eval_matching.py`):** Using positive in-dataset photos and negative out-of-dataset (OOD) images, we sweep candidate similarity thresholds (`MATCH_THRESHOLD`) and SIFT `min_inliers` values, computing Precision, Recall, F1, OOD False Positive Rate (`FPR`), and ROC-AUC to select the lowest threshold maintaining `FPR <= 5%`. Below threshold, the card suppresses artwork metadata and reports only top-3 style predictions.

### 4.3 Application and Integration (`app.py`, `src/pipeline.py`, `src/metadata.py`, `src/card.py`)
All four modules are orchestrated through `src/pipeline.py` and served via a Gradio Blocks interface (`app.py`) supporting both file upload and live webcam capture. The interface enables DIP preprocessing by default (with an expandable **Advanced** panel exposing individual DIP step checkboxes and a match-threshold slider, plus a **DIP Step-by-Step Stages** gallery). `src/metadata.py` lazily loads and caches `data/metadata.csv` by artwork `idx`, and `src/card.py` renders an HTML-escaped, theme-compatible information card. Missing or corrupted asset files trigger non-fatal warnings rather than runtime crashes. An optional FastAPI wrapper (`backend/main.py`) and Expo React Native mobile client (`mobile/`) reuse the exact same `src/pipeline.py`.

---

## 5. Experimental Setup

- **Dataset:** `Artificio/WikiArt` (Hugging Face; Artificio, 2023). The 14 most populous artistic styles were selected and balanced to exactly **2,038 images per style** (`28,532` total after removing corrupted images and images with shortest side `< 100` px). Images were resized to `256` px on the short side and partitioned with stratified sampling (`seed = 42`) into **70% train (`19,972`) / 15% validation (`4,280`) / 15% test (`4,280`)** (`data/splits.csv`).
- **Real-World Test Set:** Printed A4 reproductions, screen captures, and book photographs taken with smartphones under varied angles, illumination, blur, and glare, plus out-of-dataset artworks (`docs/test_photos_template.csv`). An initial batch of **45 real smartphone photos (34 distinct artworks)** was evaluated end-to-end.
- **Hardware & Software:** Training, indexing, and large-scale evaluations were executed on Google Colab GPUs (NVIDIA T4 / L4); interactive inference and automated testing (139+ unit tests) were verified locally on macOS Apple Silicon (Python 3.11, PyTorch, torchvision, Transformers, OpenCV, scikit-image, scikit-learn, Gradio, FastAPI).

---

## 6. Results

### 6.1 Quantitative Results

#### Table 1: Artistic Style Classification on WikiArt Held-Out Test Split (`n = 4,280`, 14 Styles)
| Model | Train Samples | Test Top-1 | Test Top-3 | Macro-F1 | Model Size | CPU Latency / Image |
|---|---:|---:|---:|---:|---:|---:|
| Classical SVM (HSV + LBP + GLCM, `C = 5.0`) | 4,200 | 0.314 | 0.592 | 0.310 | 3.1 MB | ~29 ms* |
| ResNet18 (fine-tuned) | 19,972 | 0.605 | 0.856 | 0.604 | 44.8 MB | ~54 ms |
| ResNet50 (fine-tuned) | 19,972 | 0.630 | 0.869 | 0.628 | 94.5 MB | ~111 ms |
| **CLIP ViT-L/14 + MLP (fine-tuned)** | **19,972** | **0.761** | **0.946** | *[fill from `style_results.md`]* | ~1.2 GB | ~400 ms |

*\*SVM latency includes classical HSV+LBP+GLCM extraction; neural latencies measure forward-pass inference on CPU.*

**Classical Feature Ablation (Test Split, `C = 5.0`):**
| Feature Group | Dimensions | Test Top-1 | Test Macro-F1 |
|---|---:|---:|---:|
| HSV Color Histogram only | 32 | 0.210 | 0.203 |
| Uniform LBP Texture only | 18 | 0.233 | 0.222 |
| GLCM Texture only | 18 | 0.195 | 0.181 |
| **Combined (HSV + LBP + GLCM)** | **68** | **0.314** | **0.310** |

Combining color and complementary micro/macro texture descriptors improves Macro-F1 by **+8.8 to +12.9 percentage points** over any single classical descriptor family.

#### Table 2: Real Smartphone Photograph Evaluation (45 A4 Print Photos, 34 Artworks)
| Condition | Style Top-1 (CLIP+MLP) | Style Top-3 (CLIP+MLP) | Artwork Matching Top-1 (ResNet50) |
|---|---:|---:|---:|
| DIP Off (`use_dip = False`) | 0.510 | 0.730 | 0.090 |
| **DIP On (`use_dip = True`)** | **0.530** | **0.890** | **0.560** |
| **Gain from DIP (Δ)** | **+0.020** | **+0.160** | **+0.470 (6.2×)** |

#### Table 3: Artwork Matching Comparison — CNN vs. CNN Top-50 + SIFT / ORB
*(Fill remaining cells after running `notebooks/kisi3_gun4_sift_orb.ipynb` on Colab)*
| Method | Simulated Photo Top-1 | Simulated Photo Top-5 | Real A4 (DIP On) Top-1 | Real A4 (DIP On) Top-5 | Avg. Latency (ms) |
|---|---:|---:|---:|---:|---:|
| ResNet50 Cosine Index only | 0.975 | 0.995 | 0.560 | *[Colab gun4]* | *[Colab gun4]* |
| ResNet50 Top-50 + SIFT (RANSAC) | *[Colab gun4]* | *[Colab gun4]* | *[Colab gun4]* | *[Colab gun4]* | *[Colab gun4]* |
| ResNet50 Top-50 + ORB (RANSAC) | *[Colab gun4]* | *[Colab gun4]* | *[Colab gun4]* | *[Colab gun4]* | *[Colab gun4]* |

#### Table 4: DIP Per-Step Ablation, Robustness by Condition & Threshold Calibration
*(Fill from `notebooks/kisi3_gun5_eval_threshold.ipynb`: `threshold_tuning.json`, `robustness_by_condition.json`)*
- **DIP Per-Step Ablation:** Full DIP vs. leaving out `detect`, `perspective`, `glare`, `white_balance`, `clahe` one at a time.
- **Robustness by Condition:** Separate Top-1/Top-5 scores under `normal`, `angle`, `blur`, `low_light`, and `glare`.
- **Threshold Tuning:** On simulated photos, positive matches averaged `0.862` cosine similarity vs. `0.700` for nearest wrong matches. Final `MATCH_THRESHOLD` and SIFT `min_inliers` tuned on real in-dataset vs. out-of-dataset images targeting `OOD FPR <= 5%`.

### 6.2 Qualitative Results
Include the following generated figures with captions and source citations in the final PDF export:
- **Figure 1 (`tools/show_steps.py` output):** Step-by-step DIP transformation on tilted, glared smartphone photographs (`original → detect → perspective → glare → white_balance → clahe`).
- **Figure 2 (`models/svm_confusion_matrix.png`, `models/confusion_resnet18.png`, ResNet50/CLIP confusion matrices):** Class-wise confusion patterns across the 14 WikiArt movements.
- **Figure 3 (Gradio screenshot):** End-to-end live demo showing (a) high-confidence matched painting with metadata card, and (b) out-of-dataset painting gracefully falling back to style predictions only.
- **Figure 4 (`models/matching_comparison.png` & `models/threshold_tuning.png`):** CNN vs. SIFT/ORB bar chart and in-dataset vs. out-of-dataset score distribution histograms.
- **Figure 5 (`models/error_gallery.png`):** Failure-case gallery highlighting severe perspective/glare failures and stylistically adjacent confusions.

### 6.3 Discussion
1. **Classical vs. Deep Representations:** Classical color and texture features achieve 31.4% top-1 accuracy (4.4× above the 7.1% random baseline for 14 classes), confirming that palette and brushstroke texture carry real stylistic signal. However, semantic composition, brushwork geometry, and historical motifs require deep hierarchical representations (60.5%–76.1%).
2. **Why DIP Matters Dramatically in the Real World:** On already-cropped digital WikiArt scans, aggressive color/contrast adjustments can slightly perturb fine-grained style cues. On *real smartphone photographs*, however, perspective rectification and background trimming are decisive: enabling DIP raises artwork matching from **9% to 56%** and top-3 style accuracy from **73% to 89%**. Consequently, DIP is enabled by default in ArtLens while remaining toggleable per step.
3. **Stylistic Confusion Patterns:** Both CNNs and SVM struggle most on *Realism*, *Romanticism*, *Expressionism*, and *Symbolism* (historically overlapping 19th–20th century movements), whereas *Northern Renaissance* and *Abstract Expressionism* achieve the highest F1 (~0.79–0.80 in ResNet) due to distinctive composition and color structure.
4. **Speed vs. Precision Trade-off in Retrieval:** ResNet50 `float16` cosine search runs in milliseconds across 28,532 paintings, while SIFT/ORB + RANSAC adds geometric invariance against cropping, rotation, and lighting changes when restricted to the top-50 candidates.
5. **Limitations:** Real-world top-1 style accuracy (~53%) remains below clean test-split accuracy (76.1%) due to print halftone artifacts, camera sensor noise, and extreme angles not fully captured by synthetic augmentation.

---

## 7. Conclusion

We designed, implemented, and evaluated **ArtLens**, a complete end-to-end artwork recognition and style classification system integrating classical digital image processing with modern representation learning. Through strict interface contracts across four modular components, we demonstrated: (1) a configurable five-stage DIP pipeline that increases real-photo artwork matching accuracy over six-fold, (2) a comprehensive style benchmark spanning handcrafted HSV/LBP/GLCM + SVM (31.4%), ResNet18 (60.5%), ResNet50 (63.0%), and fine-tuned CLIP ViT-L/14 + MLP (76.1% top-1, 94.6% top-3), (3) scalable two-stage artwork matching combining a `float16` ResNet50 index with top-50 SIFT/ORB RANSAC verification and out-of-dataset threshold rejection, and (4) an offline-capable Gradio web application backed by 140 automated unit tests. Future work includes integrating SIFT geometric verification directly into the live UI fallback path, expanding the reference index to the full ~103k WikiArt catalog, and collecting a larger real-museum photo dataset for domain adaptation.

---

## 8. References (APA)

- Artificio. (2023). *WikiArt dataset* [Data set]. Hugging Face. https://huggingface.co/datasets/Artificio/WikiArt
- Buchsbaum, G. (1980). A spatial processor model for object colour perception. *Journal of the Franklin Institute*, 310(1), 1–26. https://doi.org/10.1016/0016-0032(80)90058-7
- Cortes, C., & Vapnik, V. (1995). Support-vector networks. *Machine Learning*, 20(3), 273–297. https://doi.org/10.1007/BF00994018
- Fischler, M. A., & Bolles, R. C. (1981). Random sample consensus: A paradigm for model fitting with applications to image analysis and automated cartography. *Communications of the ACM*, 24(6), 381–395. https://doi.org/10.1145/358669.358692
- Haralick, R. M., Shanmugam, K., & Dinstein, I. (1973). Textural features for image classification. *IEEE Transactions on Systems, Man, and Cybernetics*, SMC-3(6), 610–621. https://doi.org/10.1109/TSMC.1973.4309314
- He, K., Zhang, X., Ren, S., & Sun, J. (2016). Deep residual learning for image recognition. In *Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR)* (pp. 770–778). https://doi.org/10.1109/CVPR.2016.90
- Lowe, D. G. (2004). Distinctive image features from scale-invariant keypoints. *International Journal of Computer Vision*, 60(2), 91–110. https://doi.org/10.1023/B:VISI.0000029664.99615.94
- Ojala, T., Pietikäinen, M., & Mäenpää, T. (2002). Multiresolution gray-scale and rotation invariant texture classification with local binary patterns. *IEEE Transactions on Pattern Analysis and Machine Intelligence*, 24(7), 971–987. https://doi.org/10.1109/TPAMI.2002.1017623
- Radford, A., Kim, J. W., Hallacy, C., Ramesh, A., Goh, G., Agarwal, S., Sastry, G., Askell, A., Mishkin, P., Clark, J., Krueger, G., & Sutskever, I. (2021). Learning transferable visual models from natural language supervision. In *Proceedings of the 38th International Conference on Machine Learning (ICML)* (Vol. 139, pp. 8748–8763). PMLR.
- Rublee, E., Rabaud, V., Konolige, K., & Bradski, G. (2011). ORB: An efficient alternative to SIFT or SURF. In *2011 International Conference on Computer Vision (ICCV)* (pp. 2564–2571). IEEE. https://doi.org/10.1109/ICCV.2011.6126544
- Telea, A. (2004). An image inpainting technique based on the fast marching method. *Journal of Graphics Tools*, 9(1), 23–34. https://doi.org/10.1080/10867651.2004.10487596
- Zuiderveld, K. (1994). Contrast limited adaptive histogram equalization. In P. S. Heckbert (Ed.), *Graphics Gems IV* (pp. 474–485). Academic Press.
