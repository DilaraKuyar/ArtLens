"""ArtLens Gradio application entry point.

Connects DIP preprocessing (`src/preprocess.py`), ResNet50 art style
classification (`src/style_model.py`), artwork matching (`src/matcher.py`),
and cached dataset metadata (`src/metadata.py`) through `src/pipeline.py`.
"""

import argparse

import gradio as gr

from src.card import make_card
from src.pipeline import analyze


def run_analysis(img, use_dip: bool):
    if img is None:
        gr.Warning("Please upload or capture an artwork image first.")
        return None, {}, ""

    processed_img, result = analyze(img, use_dip=use_dip)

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
    if match.get("found"):
        card_html = make_card(
            match.get("id"),
            card_styles,
            similarity=match.get("similarity"),
            match_error=result.get("match_error"),
        )
    else:
        card_html = make_card(
            None,
            card_styles,
            similarity=None,
            match_error=result.get("match_error"),
        )

    return processed_img, label_predictions, card_html


def build_app() -> gr.Blocks:
    with gr.Blocks(title="ArtLens") as demo:
        gr.Markdown(
            "# ArtLens\n"
            "Upload or capture an artwork to run DIP preprocessing, ResNet50 art style "
            "classification, and artwork matching."
        )

        with gr.Row():
            with gr.Column(min_width=280):
                image_input = gr.Image(
                    type="numpy",
                    image_mode="RGB",
                    sources=["upload", "webcam"],
                    label="Artwork Image",
                )
                dip_checkbox = gr.Checkbox(
                    label="Apply DIP preprocessing",
                    value=False,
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

        analyze_button.click(
            fn=run_analysis,
            inputs=[image_input, dip_checkbox],
            outputs=[processed_output, style_output, card_output],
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
