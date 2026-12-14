"""Kişisel 14-Akım Toplu Test & Canlı Deneme Aracı (geçici yerel araç).

Ana projeyi (`app.py`) bozmadan ayrı portta (`http://127.0.0.1:7861`) çalışır.
14 akım alt klasöründen oluşan bir klasörü alır, ayarlanabilir aralıklarla
(varsayılan 30 sn) sırayla test eder, her görselde canlı olarak DIP ayarlarını
değiştirmene / duraklatmana / serbest deneme sekmesinde incelemene izin verir.

İşin bitince bu dosyayı güvenle silebilirsin.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
import unicodedata
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import gradio as gr
import numpy as np
from PIL import Image, ImageOps

from src.card import make_card
from src.pipeline import (
    MATCH_THRESHOLD,
    _downscale_if_needed,
    analyze,
    load_reference_artwork,
)
from src.preprocess import ALL_STEPS, auto_select_dip_steps, preprocess_stages

DEFAULT_DATASET_DIR = str(PROJECT_ROOT.parent / "test_dataset_14_styles")

CANONICAL_STYLES = [
    "Abstract Expressionism",
    "Art Nouveau (Modern)",
    "Baroque",
    "Expressionism",
    "Impressionism",
    "Naïve Art (Primitivism)",
    "Neoclassicism",
    "Northern Renaissance",
    "Post-Impressionism",
    "Realism",
    "Rococo",
    "Romanticism",
    "Surrealism",
    "Symbolism",
]

IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tif", ".tiff"}


def _norm_label(text: str) -> str:
    nfkd = unicodedata.normalize("NFKD", str(text))
    ascii_only = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    ascii_only = ascii_only.lower().replace("_", " ").replace("-", " ")
    return re.sub(r"[^a-z0-9]+", " ", ascii_only).strip()


_STYLE_LOOKUP: dict[str, str] = {}
for _s in CANONICAL_STYLES:
    _STYLE_LOOKUP[_norm_label(_s)] = _s
    _no_paren = re.sub(r"\([^)]*\)", "", _s).strip()
    _STYLE_LOOKUP[_norm_label(_no_paren)] = _s
_STYLE_LOOKUP["naive"] = "Naïve Art (Primitivism)"
_STYLE_LOOKUP["primitivism"] = "Naïve Art (Primitivism)"
_STYLE_LOOKUP["art nouveau"] = "Art Nouveau (Modern)"
_STYLE_LOOKUP["post impressionism"] = "Post-Impressionism"
_STYLE_LOOKUP["abstract"] = "Abstract Expressionism"
_STYLE_LOOKUP["renaissance"] = "Northern Renaissance"


def resolve_style_name(folder_name: str) -> str:
    norm = _norm_label(folder_name)
    if norm in _STYLE_LOOKUP:
        return _STYLE_LOOKUP[norm]
    for key, canonical in _STYLE_LOOKUP.items():
        if key and (key in norm or norm in key):
            return canonical
    return folder_name


def scan_dataset_folder(root_dir: str, style_filter: str = "Tümü") -> list[dict]:
    root = Path(root_dir).expanduser()
    if not root.exists() or not root.is_dir():
        return []

    items: list[dict] = []
    subdirs = sorted([p for p in root.iterdir() if p.is_dir() and not p.name.startswith(".")])
    for subdir in subdirs:
        true_style = resolve_style_name(subdir.name)
        if style_filter and style_filter != "Tümü" and true_style != style_filter:
            continue
        files = sorted(
            [
                p
                for p in subdir.rglob("*")
                if p.is_file()
                and not p.name.startswith(".")
                and p.suffix.lower() in IMAGE_EXTS
            ]
        )
        for f in files:
            items.append(
                {
                    "path": str(f),
                    "filename": f.name,
                    "folder": subdir.name,
                    "true_style": true_style,
                }
            )
    return items


def load_rgb_image(path: str) -> np.ndarray:
    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        return np.asarray(im, dtype=np.uint8)


def evaluate_single_rgb(
    img: np.ndarray,
    use_dip: bool,
    auto_dip: bool,
    dip_steps: list[str] | None,
    use_sift: bool,
    match_threshold: float,
) -> dict:
    resized = _downscale_if_needed(img)
    effective_steps = list(dip_steps or [])
    dip_mode = "off"

    if use_dip:
        if auto_dip:
            effective_steps, mode = auto_select_dip_steps(resized)
            dip_mode = f"auto:{mode} ({', '.join(effective_steps) if effective_steps else 'none'})"
        else:
            dip_mode = f"manual ({', '.join(effective_steps) if effective_steps else 'none'})"

    processed_img, result = analyze(
        img,
        use_dip=use_dip,
        dip_steps=effective_steps,
        match_threshold=match_threshold,
        use_sift=use_sift,
        auto_dip=False,
    )

    stage_gallery = []
    if use_dip:
        try:
            stages = preprocess_stages(resized, steps=effective_steps)
            stage_gallery = [(stage_img, name) for name, stage_img in stages]
        except Exception:
            stage_gallery = []

    styles_list = result.get("styles", [])
    label_predictions = {
        str(item["name"]).replace("_", " "): float(item["confidence"])
        for item in styles_list
    }
    card_styles = [(item["name"], item["confidence"]) for item in styles_list]

    match = result.get("match", {})
    matched_ref_img = None
    if match.get("found"):
        card_html = make_card(
            match.get("id"),
            card_styles,
            similarity=match.get("similarity"),
            match_error=result.get("match_error"),
        )
        if match.get("id") is not None:
            matched_ref_img = load_reference_artwork(int(match["id"]))
    else:
        card_html = make_card(
            None,
            card_styles,
            similarity=None,
            match_error=result.get("match_error"),
        )

    top1_name = str(styles_list[0]["name"]).replace("_", " ") if styles_list else "N/A"
    top1_conf = float(styles_list[0]["confidence"]) if styles_list else 0.0
    top3_names = [str(item["name"]).replace("_", " ") for item in styles_list[:3]]

    return {
        "processed_img": processed_img,
        "label_predictions": label_predictions,
        "card_html": card_html,
        "matched_ref_img": matched_ref_img,
        "stage_gallery": stage_gallery,
        "dip_mode": dip_mode,
        "top1_name": top1_name,
        "top1_conf": top1_conf,
        "top3_names": top3_names,
        "match_found": bool(match.get("found")),
        "match_label": (
            f"ID:{match.get('id')} ({float(match.get('similarity', 0.0))*100:.0f}%)"
            if match.get("found")
            else "Yok"
        ),
        "errors": [
            result[k]
            for k in ("style_error", "match_error", "metadata_error")
            if result.get(k)
        ],
    }


def _empty_state(folder: str = DEFAULT_DATASET_DIR) -> dict:
    return {
        "folder": folder,
        "items": [],
        "index": -1,
        "running": False,
        "results": {},  # index (int) -> record dict
        "last_rgb": None,
    }


def build_summary_tables(state: dict) -> tuple[list[list], list[list]]:
    results_map: dict[int, dict] = state.get("results", {})
    items: list[dict] = state.get("items", [])

    # 14-style summary
    per_style: dict[str, dict] = {}
    for s in CANONICAL_STYLES:
        per_style[s] = {"total_in_folder": 0, "tested": 0, "top1": 0, "top3": 0, "matched": 0}
    for it in items:
        s = it["true_style"]
        if s not in per_style:
            per_style[s] = {"total_in_folder": 0, "tested": 0, "top1": 0, "top3": 0, "matched": 0}
        per_style[s]["total_in_folder"] += 1

    for rec in results_map.values():
        s = rec["true_style"]
        if s not in per_style:
            per_style[s] = {"total_in_folder": 0, "tested": 0, "top1": 0, "top3": 0, "matched": 0}
        per_style[s]["tested"] += 1
        if rec["top1_ok"]:
            per_style[s]["top1"] += 1
        if rec["top3_ok"]:
            per_style[s]["top3"] += 1
        if rec["match_found"]:
            per_style[s]["matched"] += 1

    summary_rows: list[list] = []
    tot_folder = tot_tested = tot_t1 = tot_t3 = tot_m = 0
    for style_name, d in per_style.items():
        if d["total_in_folder"] == 0 and d["tested"] == 0:
            summary_rows.append([style_name, 0, 0, 0, "-", 0, "-", 0])
            continue
        t = d["tested"]
        p1 = f"{(d['top1'] / t) * 100:.1f}%" if t else "-"
        p3 = f"{(d['top3'] / t) * 100:.1f}%" if t else "-"
        summary_rows.append(
            [style_name, d["total_in_folder"], t, d["top1"], p1, d["top3"], p3, d["matched"]]
        )
        tot_folder += d["total_in_folder"]
        tot_tested += t
        tot_t1 += d["top1"]
        tot_t3 += d["top3"]
        tot_m += d["matched"]

    tot_p1 = f"{(tot_t1 / tot_tested) * 100:.1f}%" if tot_tested else "-"
    tot_p3 = f"{(tot_t3 / tot_tested) * 100:.1f}%" if tot_tested else "-"
    summary_rows.append(
        ["TOPLAM", tot_folder, tot_tested, tot_t1, tot_p1, tot_t3, tot_p3, tot_m]
    )

    # History rows (most recent first or ordered by index)
    history_rows: list[list] = []
    for idx in sorted(results_map.keys()):
        r = results_map[idx]
        badge = "✅ DOĞRU" if r["top1_ok"] else ("🟡 TOP-3" if r["top3_ok"] else "❌ YANLIŞ")
        history_rows.append(
            [
                idx + 1,
                r["true_style"],
                r["filename"],
                r["top1_name"],
                f"{r['top1_conf'] * 100:.1f}%",
                ", ".join(r["top3_names"]),
                badge,
                r["dip_mode"],
                r["match_label"],
            ]
        )

    return summary_rows, history_rows


def save_results_csv(state: dict) -> str:
    folder = Path(state.get("folder", DEFAULT_DATASET_DIR)).expanduser()
    if not folder.exists():
        return ""
    csv_path = folder / "batch_test_results.csv"
    results_map: dict[int, dict] = state.get("results", {})
    if not results_map:
        return str(csv_path)

    fieldnames = [
        "index",
        "true_style",
        "folder",
        "filename",
        "path",
        "top1_pred",
        "top1_conf",
        "top3_preds",
        "top1_ok",
        "top3_ok",
        "dip_mode",
        "match_found",
        "match_label",
    ]
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for idx in sorted(results_map.keys()):
            r = results_map[idx]
            writer.writerow(
                {
                    "index": idx + 1,
                    "true_style": r["true_style"],
                    "folder": r["folder"],
                    "filename": r["filename"],
                    "path": r["path"],
                    "top1_pred": r["top1_name"],
                    "top1_conf": round(r["top1_conf"], 4),
                    "top3_preds": " | ".join(r["top3_names"]),
                    "top1_ok": r["top1_ok"],
                    "top3_ok": r["top3_ok"],
                    "dip_mode": r["dip_mode"],
                    "match_found": r["match_found"],
                    "match_label": r["match_label"],
                }
            )
    return str(csv_path)


def _format_status(state: dict, interval: float, extra_note: str = "") -> str:
    items = state.get("items", [])
    idx = state.get("index", -1)
    total = len(items)
    running = state.get("running", False)
    results_map = state.get("results", {})
    tested = len(results_map)
    t1_ok = sum(1 for r in results_map.values() if r["top1_ok"])
    acc_str = f"{(t1_ok / tested) * 100:.1f}% ({t1_ok}/{tested})" if tested else "-"

    run_badge = f"▶ Çalışıyor ({int(interval)} sn aralık)" if running else "⏸ Duraklatıldı / Beklemede"
    if total == 0:
        return f"**Durum:** {run_badge} | Klasörde görsel bulunamadı. {extra_note}"

    if 0 <= idx < total and idx in results_map:
        r = results_map[idx]
        verdict = (
            "✅ **DOĞRU**"
            if r["top1_ok"]
            else ("🟡 **TOP-3'TE**" if r["top3_ok"] else "❌ **YANLIŞ**")
        )
        return (
            f"**Durum:** {run_badge} | **Görsel:** `{idx + 1} / {total}` | "
            f"**Genel Top-1:** `{acc_str}`\n\n"
            f"**Dosya:** `{r['folder']}/{r['filename']}`  \n"
            f"**Gerçek Akım:** `{r['true_style']}` → **Tahmin:** `{r['top1_name']}` "
            f"(`{r['top1_conf'] * 100:.1f}%`) {verdict}  \n"
            f"**DIP Modu:** `{r['dip_mode']}` | **Dataset Eşleşmesi:** `{r['match_label']}`"
            + (f"\n\n{extra_note}" if extra_note else "")
        )

    return (
        f"**Durum:** {run_badge} | **Taranan görsel:** `{total}` | "
        f"**Genel Top-1:** `{acc_str}` {extra_note}"
    )


def _evaluate_index(
    state: dict,
    target_idx: int,
    use_dip: bool,
    auto_dip: bool,
    dip_steps: list[str],
    use_sift: bool,
    match_threshold: float,
    interval: float,
):
    items = state.get("items", [])
    if not items or target_idx < 0 or target_idx >= len(items):
        state["running"] = False
        summary_rows, history_rows = build_summary_tables(state)
        return (
            state,
            gr.Timer(value=float(interval), active=False),
            _format_status(state, interval, "Tüm görseller tamamlandı veya klasör boş."),
            None,
            None,
            {},
            "",
            None,
            [],
            summary_rows,
            history_rows,
        )

    state["index"] = target_idx
    item = items[target_idx]
    try:
        rgb = load_rgb_image(item["path"])
    except Exception as exc:
        state["last_rgb"] = None
        summary_rows, history_rows = build_summary_tables(state)
        return (
            state,
            gr.Timer(value=float(interval), active=bool(state["running"])),
            _format_status(state, interval, f"⚠️ Görsel okunamadı: `{item['filename']}` ({exc})"),
            None,
            None,
            {},
            "",
            None,
            [],
            summary_rows,
            history_rows,
        )

    state["last_rgb"] = rgb
    ev = evaluate_single_rgb(
        rgb,
        use_dip=use_dip,
        auto_dip=auto_dip,
        dip_steps=dip_steps,
        use_sift=use_sift,
        match_threshold=match_threshold,
    )

    true_norm = _norm_label(item["true_style"])
    top1_ok = _norm_label(ev["top1_name"]) == true_norm
    top3_ok = any(_norm_label(n) == true_norm for n in ev["top3_names"])

    state["results"][target_idx] = {
        "true_style": item["true_style"],
        "folder": item["folder"],
        "filename": item["filename"],
        "path": item["path"],
        "top1_name": ev["top1_name"],
        "top1_conf": ev["top1_conf"],
        "top3_names": ev["top3_names"],
        "top1_ok": top1_ok,
        "top3_ok": top3_ok,
        "dip_mode": ev["dip_mode"],
        "match_found": ev["match_found"],
        "match_label": ev["match_label"],
    }

    csv_path = save_results_csv(state)
    summary_rows, history_rows = build_summary_tables(state)

    # Son görsele geldiysek timer'ı durdur
    is_last = target_idx >= len(items) - 1
    if is_last and state["running"]:
        state["running"] = False
        extra = f"🎉 Tüm {len(items)} görsel tamamlandı! CSV kaydedildi: `{csv_path}`"
    else:
        extra = f"CSV güncel: `{csv_path}`" if csv_path else ""

    return (
        state,
        gr.Timer(value=float(interval), active=bool(state["running"])),
        _format_status(state, interval, extra),
        rgb,
        ev["processed_img"],
        ev["label_predictions"],
        ev["card_html"],
        ev["matched_ref_img"],
        ev["stage_gallery"],
        summary_rows,
        history_rows,
    )


def build_batch_app() -> gr.Blocks:
    with gr.Blocks(title="ArtLens — 14 Akım Toplu Test") as demo:
        state = gr.State(_empty_state())
        timer = gr.Timer(value=30.0, active=False)

        gr.Markdown(
            "# ArtLens — Kişisel 14 Akım Toplu Test & Canlı Deneme\n"
            "Klasördeki 14 akım görsellerini belirlediğin aralıkla (varsayılan **30 sn**) "
            "otomatik dener. **Sayfa hiç kilitlenmez:** çalışırken duraklatabilir, DIP "
            "ayarlarıyla oynayıp aynı görseli anında yeniden deneyebilir veya **Serbest Deneme** "
            "sekmesine geçip istediğin görseli inceleyebilirsin."
        )

        with gr.Tabs():
            # ==================== TAB 1: OTOMATİK TOPLU TEST ====================
            with gr.Tab("Otomatik 14 Akım Testi"):
                with gr.Row():
                    folder_input = gr.Textbox(
                        label="Test Veri Seti Ana Klasörü (içinde 14 akım alt klasörü)",
                        value=DEFAULT_DATASET_DIR,
                        scale=4,
                    )
                    style_filter = gr.Dropdown(
                        label="Akım Filtresi",
                        choices=["Tümü"] + CANONICAL_STYLES,
                        value="Tümü",
                        scale=2,
                    )
                    interval_input = gr.Number(
                        label="Aralık (saniye)",
                        value=30,
                        minimum=2,
                        maximum=300,
                        precision=0,
                        scale=1,
                    )
                    scan_btn = gr.Button("📂 Klasörü Tara", variant="secondary", scale=1)

                with gr.Row():
                    start_btn = gr.Button("▶ Başlat / Devam Et", variant="primary")
                    pause_btn = gr.Button("⏸ Duraklat", variant="secondary")
                    prev_btn = gr.Button("⏮ Önceki", variant="secondary")
                    next_btn = gr.Button("⏭ Sonraki", variant="secondary")
                    rerun_btn = gr.Button("🔄 Bu Görseli Yeni Ayarlarla Tekrar Dene", variant="secondary")

                with gr.Accordion("Canlı DIP & Eşleştirme Ayarları (Çalışırken İstediğin An Değiştir)", open=True):
                    with gr.Row():
                        dip_cb = gr.Checkbox(label="Apply DIP preprocessing", value=True)
                        auto_dip_cb = gr.Checkbox(label="Auto-select DIP steps", value=True)
                        sift_cb = gr.Checkbox(label="Use SIFT top-50 verification", value=True)
                        threshold_sl = gr.Slider(
                            minimum=0.40,
                            maximum=0.95,
                            step=0.05,
                            value=MATCH_THRESHOLD,
                            label="CNN Similarity threshold",
                        )
                    dip_steps_cbg = gr.CheckboxGroup(
                        choices=ALL_STEPS,
                        value=list(ALL_STEPS),
                        label="Manual DIP steps (Auto-select kapalıyken kullanılır)",
                    )

                status_md = gr.Markdown(
                    "**Durum:** Hazır. Görselleri 14 akım klasörüne koyduktan sonra **📂 Klasörü Tara** → **▶ Başlat**'a bas."
                )

                with gr.Row():
                    orig_img = gr.Image(label="Orijinal Görsel", type="numpy")
                    proc_img = gr.Image(label="DIP İşlenmiş Görsel", type="numpy")

                with gr.Row():
                    style_label = gr.Label(num_top_classes=3, label="Art Style Predictions")
                    card_html = gr.HTML(label="Artwork Information")
                    ref_img = gr.Image(label="Matched Reference Artwork (data/images/)", type="numpy")

                stages_gallery = gr.Gallery(
                    label="DIP Step-by-Step Stages",
                    columns=7,
                    height=180,
                    object_fit="contain",
                )

                gr.Markdown("### Canlı 14 Akım Karnesi")
                summary_df = gr.Dataframe(
                    headers=[
                        "Akım",
                        "Klasörde",
                        "Denenen",
                        "Top-1 Doğru",
                        "Top-1 %",
                        "Top-3 Doğru",
                        "Top-3 %",
                        "Dataset Eşleşen",
                    ],
                    interactive=False,
                )

                gr.Markdown("### Denenen Görseller Geçmişi (İstediğin satıra tıklayıp o görsele geri dönebilirsin)")
                history_df = gr.Dataframe(
                    headers=[
                        "#",
                        "Gerçek Akım",
                        "Dosya",
                        "Tahmin Top-1",
                        "Güven",
                        "Top-3",
                        "Sonuç",
                        "DIP Modu",
                        "Eşleşme",
                    ],
                    interactive=False,
                )

            # ==================== TAB 2: SERBEST DENEME (SANDBOX) ====================
            with gr.Tab("Serbest Deneme (Arka Plan Akarken Oyna)"):
                gr.Markdown(
                    "Toplu test diğer sekmede kendi hızında akarken (veya duraklatılmışken), "
                    "şu anki görseli tek tıkla buraya kopyalayıp veya yeni görsel yükleyip "
                    "DIP ayarlarını özgürce deneyebilirsin."
                )
                with gr.Row():
                    copy_curr_btn = gr.Button(
                        "📥 Toplu Testteki Şu Anki Görseli Buraya Kopyala", variant="secondary"
                    )
                    sb_run_btn = gr.Button("⚡ Analiz Et", variant="primary")

                with gr.Row():
                    with gr.Column():
                        sb_img_in = gr.Image(
                            type="numpy",
                            image_mode="RGB",
                            sources=["upload", "webcam"],
                            label="Deneme Görseli",
                        )
                        sb_dip_cb = gr.Checkbox(label="Apply DIP preprocessing", value=True)
                        sb_auto_cb = gr.Checkbox(label="Auto-select DIP steps", value=True)
                        sb_steps_cbg = gr.CheckboxGroup(
                            choices=ALL_STEPS,
                            value=list(ALL_STEPS),
                            label="Manual DIP steps",
                        )
                        sb_sift_cb = gr.Checkbox(label="Use SIFT top-50 verification", value=True)
                        sb_thr_sl = gr.Slider(
                            minimum=0.40,
                            maximum=0.95,
                            step=0.05,
                            value=MATCH_THRESHOLD,
                            label="CNN Similarity threshold",
                        )
                    with gr.Column():
                        sb_mode_md = gr.Markdown("")
                        sb_proc_out = gr.Image(label="Processed Image", type="numpy")
                        sb_style_out = gr.Label(num_top_classes=3, label="Art Style Predictions")
                        sb_card_out = gr.HTML(label="Artwork Information")
                        sb_ref_out = gr.Image(label="Matched Reference Artwork", type="numpy")

                sb_stages_out = gr.Gallery(
                    label="DIP Stages (Sandbox)",
                    columns=7,
                    height=180,
                    object_fit="contain",
                )

        # -------------------- EVENT HANDLERS --------------------
        common_outputs = [
            state,
            timer,
            status_md,
            orig_img,
            proc_img,
            style_label,
            card_html,
            ref_img,
            stages_gallery,
            summary_df,
            history_df,
        ]
        settings_inputs = [dip_cb, auto_dip_cb, dip_steps_cbg, sift_cb, threshold_sl, interval_input]

        def on_scan(folder, s_filter, interval):
            items = scan_dataset_folder(folder, s_filter)
            new_state = _empty_state(folder)
            new_state["items"] = items
            summary_rows, history_rows = build_summary_tables(new_state)
            note = (
                f"Toplam **{len(items)}** görsel bulundu. Başlatmak için **▶ Başlat / Devam Et**'e bas."
                if items
                else f"`{folder}` altında görsel bulunamadı. 14 akım klasörünün içine `.jpg/.png` dosyalarını koyup tekrar tara."
            )
            return (
                new_state,
                gr.Timer(value=float(interval), active=False),
                _format_status(new_state, interval, note),
                None,
                None,
                {},
                "",
                None,
                [],
                summary_rows,
                history_rows,
            )

        def on_start(st, folder, s_filter, use_dip, auto_dip, dip_steps, use_sift, thr, interval):
            if not st.get("items") or st.get("folder") != folder:
                items = scan_dataset_folder(folder, s_filter)
                st = _empty_state(folder)
                st["items"] = items
            if not st["items"]:
                summary_rows, history_rows = build_summary_tables(st)
                return (
                    st,
                    gr.Timer(value=float(interval), active=False),
                    _format_status(st, interval, "Klasörde görsel yok!"),
                    None,
                    None,
                    {},
                    "",
                    None,
                    [],
                    summary_rows,
                    history_rows,
                )
            st["running"] = True
            next_idx = st["index"] + 1 if st["index"] + 1 < len(st["items"]) else 0
            return _evaluate_index(st, next_idx, use_dip, auto_dip, dip_steps, use_sift, thr, interval)

        def on_pause(st, interval):
            st["running"] = False
            return (
                st,
                gr.Timer(value=float(interval), active=False),
                _format_status(st, interval, "Duraklatıldı — ayarları değiştirip tekrar deneyebilirsin."),
            )

        def on_tick(st, use_dip, auto_dip, dip_steps, use_sift, thr, interval):
            if not st.get("running") or not st.get("items"):
                return (
                    st,
                    gr.Timer(value=float(interval), active=False),
                    gr.update(),
                    gr.update(),
                    gr.update(),
                    gr.update(),
                    gr.update(),
                    gr.update(),
                    gr.update(),
                    gr.update(),
                    gr.update(),
                )
            next_idx = st["index"] + 1
            if next_idx >= len(st["items"]):
                st["running"] = False
                summary_rows, history_rows = build_summary_tables(st)
                return (
                    st,
                    gr.Timer(value=float(interval), active=False),
                    _format_status(st, interval, "🎉 Tüm görseller tamamlandı!"),
                    gr.update(),
                    gr.update(),
                    gr.update(),
                    gr.update(),
                    gr.update(),
                    gr.update(),
                    summary_rows,
                    history_rows,
                )
            return _evaluate_index(st, next_idx, use_dip, auto_dip, dip_steps, use_sift, thr, interval)

        def on_step(delta):
            def _fn(st, use_dip, auto_dip, dip_steps, use_sift, thr, interval):
                if not st.get("items"):
                    return _evaluate_index(st, -1, use_dip, auto_dip, dip_steps, use_sift, thr, interval)
                cur = st["index"]
                target = max(0, min(len(st["items"]) - 1, (0 if cur < 0 else cur + delta)))
                return _evaluate_index(st, target, use_dip, auto_dip, dip_steps, use_sift, thr, interval)

            return _fn

        def on_rerun(st, use_dip, auto_dip, dip_steps, use_sift, thr, interval):
            if not st.get("items") or st["index"] < 0:
                return _evaluate_index(st, -1, use_dip, auto_dip, dip_steps, use_sift, thr, interval)
            return _evaluate_index(st, st["index"], use_dip, auto_dip, dip_steps, use_sift, thr, interval)

        def on_history_select(evt: gr.SelectData, st, use_dip, auto_dip, dip_steps, use_sift, thr, interval):
            if not st.get("items") or evt is None:
                return (
                    st,
                    gr.Timer(value=float(interval), active=bool(st.get("running"))),
                    gr.update(),
                    gr.update(),
                    gr.update(),
                    gr.update(),
                    gr.update(),
                    gr.update(),
                    gr.update(),
                    gr.update(),
                    gr.update(),
                )
            row_idx = evt.index[0] if isinstance(evt.index, (list, tuple)) else int(evt.index)
            sorted_keys = sorted(st.get("results", {}).keys())
            if 0 <= row_idx < len(sorted_keys):
                target = sorted_keys[row_idx]
                st["running"] = False  # inceleme için otomatik duraklat
                return _evaluate_index(st, target, use_dip, auto_dip, dip_steps, use_sift, thr, interval)
            return (
                st,
                gr.Timer(value=float(interval), active=bool(st.get("running"))),
                gr.update(),
                gr.update(),
                gr.update(),
                gr.update(),
                gr.update(),
                gr.update(),
                gr.update(),
                gr.update(),
                gr.update(),
            )

        def on_interval_change(st, interval):
            return gr.Timer(value=max(2.0, float(interval or 30)), active=bool(st.get("running")))

        def on_copy_to_sandbox(st):
            return st.get("last_rgb")

        def on_sandbox_run(img, use_dip, auto_dip, dip_steps, use_sift, thr):
            if img is None:
                gr.Warning("Önce bir görsel yükle veya toplu testten kopyala.")
                return "", None, {}, "", None, []
            ev = evaluate_single_rgb(img, use_dip, auto_dip, dip_steps, use_sift, thr)
            mode_text = f"**Kullanılan DIP Modu:** `{ev['dip_mode']}` | **Eşleşme:** `{ev['match_label']}`"
            return (
                mode_text,
                ev["processed_img"],
                ev["label_predictions"],
                ev["card_html"],
                ev["matched_ref_img"],
                ev["stage_gallery"],
            )

        scan_btn.click(
            fn=on_scan,
            inputs=[folder_input, style_filter, interval_input],
            outputs=common_outputs,
        )
        start_btn.click(
            fn=on_start,
            inputs=[state, folder_input, style_filter] + settings_inputs,
            outputs=common_outputs,
        )
        pause_btn.click(
            fn=on_pause,
            inputs=[state, interval_input],
            outputs=[state, timer, status_md],
        )
        prev_btn.click(
            fn=on_step(-1),
            inputs=[state] + settings_inputs,
            outputs=common_outputs,
        )
        next_btn.click(
            fn=on_step(1),
            inputs=[state] + settings_inputs,
            outputs=common_outputs,
        )
        rerun_btn.click(
            fn=on_rerun,
            inputs=[state] + settings_inputs,
            outputs=common_outputs,
        )
        timer.tick(
            fn=on_tick,
            inputs=[state] + settings_inputs,
            outputs=common_outputs,
        )
        interval_input.change(
            fn=on_interval_change,
            inputs=[state, interval_input],
            outputs=[timer],
        )
        history_df.select(
            fn=on_history_select,
            inputs=[state] + settings_inputs,
            outputs=common_outputs,
        )

        # Sandbox events
        copy_curr_btn.click(fn=on_copy_to_sandbox, inputs=[state], outputs=[sb_img_in])
        sb_run_btn.click(
            fn=on_sandbox_run,
            inputs=[sb_img_in, sb_dip_cb, sb_auto_cb, sb_steps_cbg, sb_sift_cb, sb_thr_sl],
            outputs=[sb_mode_md, sb_proc_out, sb_style_out, sb_card_out, sb_ref_out, sb_stages_out],
        )
        sb_img_in.change(
            fn=on_sandbox_run,
            inputs=[sb_img_in, sb_dip_cb, sb_auto_cb, sb_steps_cbg, sb_sift_cb, sb_thr_sl],
            outputs=[sb_mode_md, sb_proc_out, sb_style_out, sb_card_out, sb_ref_out, sb_stages_out],
        )

    return demo


def main() -> None:
    parser = argparse.ArgumentParser(description="ArtLens 14-style local batch tester")
    parser.add_argument("--port", type=int, default=7861, help="Port to run on (default: 7861)")
    parser.add_argument("--share", action="store_true", help="Create public Gradio link")
    args = parser.parse_args()

    demo = build_batch_app()
    demo.launch(server_port=args.port, share=args.share)


if __name__ == "__main__":
    main()
