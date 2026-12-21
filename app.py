"""ArtLens Gradio application entry point.

Connects DIP preprocessing (`src/preprocess.py`), art style classification
(`src/style_model.py`), artwork matching (`src/matcher.py`), and cached
dataset metadata (`src/metadata.py`) through `src/pipeline.py`.
"""

import argparse

import gradio as gr

from src.card import make_card
from src.pipeline import (
    MATCH_THRESHOLD,
    _downscale_if_needed,
    analyze,
    load_reference_artwork,
)
from src.preprocess import ALL_STEPS, auto_select_dip_steps, ellipse_display, find_painting, preprocess_stages


def run_analysis(
    img,
    use_dip: bool,
    dip_steps: list[str] | None = None,
    match_threshold: float | None = None,
    use_sift: bool = True,
    auto_dip: bool = True,
):
    if img is None:
        gr.Warning("Please upload or capture an artwork image first.")
        return None, {}, "", None, []

    resized = _downscale_if_needed(img)
    effective_steps = dip_steps
    if use_dip and auto_dip:
        effective_steps, _ = auto_select_dip_steps(resized)

    processed_img, result = analyze(
        img,
        use_dip=use_dip,
        dip_steps=effective_steps,
        match_threshold=match_threshold,
        use_sift=use_sift,
        auto_dip=False,
    )

    # Oval/tondo kırpımı: modeller beyaz köşeli görüntüyü kullanır; arayüzde kırpılan alan
    # daha belirgin görünsün diye köşeler yalnızca gösterimde siyah yapılır.
    display_img = processed_img
    if use_dip and effective_steps and "perspective" in effective_steps:
        det = find_painting(resized)
        if det is not None and det["kind"] == "ellipse":
            display_img = ellipse_display(processed_img)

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
    card_styles = [
        (item["name"], item["confidence"]) for item in styles_list
    ]

    if "style_error" in result:
        gr.Warning(result["style_error"])
    if "match_error" in result:
        gr.Warning(result["match_error"])
    if "metadata_error" in result:
        gr.Warning(result["metadata_error"])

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

    return display_img, label_predictions, card_html, matched_ref_img, stage_gallery


def build_app() -> gr.Blocks:
    with gr.Blocks(title="ArtLens") as demo:
        gr.Markdown(
            "# ArtLens\n"
            "Upload or capture an artwork to run DIP preprocessing, art style "
            "classification, and artwork matching."
        )

        with gr.Row():
            with gr.Column(min_width=280):
                image_input = gr.Image(
                    type="numpy",
                    image_mode="RGB",
                    sources=["upload", "webcam"],
                    webcam_options=gr.WebcamOptions(
                        mirror=False,
                        constraints={"video": {"facingMode": {"ideal": "environment"}}},
                    ),
                    label="Artwork Image",
                )
                dip_checkbox = gr.Checkbox(
                    label="Apply DIP preprocessing",
                    value=True,
                )
                with gr.Accordion("Advanced (DIP Steps, SIFT & Threshold)", open=False):
                    auto_dip_checkbox = gr.Checkbox(
                        label="Auto-select DIP steps based on image type",
                        value=True,
                    )
                    dip_steps_group = gr.CheckboxGroup(
                        choices=list(ALL_STEPS),
                        value=list(ALL_STEPS),
                        label="Manual DIP steps (used when Auto-select is off)",
                    )
                    sift_checkbox = gr.Checkbox(
                        label="Use SIFT top-50 verification (if data/images/ exists)",
                        value=True,
                    )
                    threshold_slider = gr.Slider(
                        minimum=0.30,
                        maximum=0.95,
                        step=0.01,
                        value=MATCH_THRESHOLD,
                        label="Match similarity threshold",
                    )
                analyze_button = gr.Button("Analyze", variant="primary")

            with gr.Column(min_width=280):
                processed_output = gr.Image(
                    type="numpy",
                    label="Processed Image",
                )
                style_output = gr.Label(
                    num_top_classes=3,
                    label="Art Style Predictions",
                )
                card_output = gr.HTML(label="Artwork Card")
                matched_ref_output = gr.Image(
                    type="numpy",
                    label="Matched Reference Artwork (from data/images/)",
                )

        with gr.Accordion("DIP Step-by-Step Stages", open=False):
            stages_gallery = gr.Gallery(
                label="DIP Preprocessing Stages",
                columns=3,
                height="auto",
            )

        analyze_button.click(
            fn=run_analysis,
            inputs=[
                image_input,
                dip_checkbox,
                dip_steps_group,
                threshold_slider,
                sift_checkbox,
                auto_dip_checkbox,
            ],
            outputs=[processed_output, style_output, card_output, matched_ref_output, stages_gallery],
        )

    return demo


def main():
    parser = argparse.ArgumentParser(description="Launch the ArtLens Gradio app.")
    parser.add_argument(
        "--share",
        action="store_true",
        default=False,
        help="Create a public Gradio share link (disabled by default).",
    )
    args = parser.parse_args()

    demo = build_app()
    demo.launch(share=args.share)


if __name__ == "__main__":
    main()
