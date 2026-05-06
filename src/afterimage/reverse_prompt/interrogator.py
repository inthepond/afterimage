"""Reverse prompt generation — describe an image's visual style."""

from __future__ import annotations

from pathlib import Path

from afterimage.core.models import ReversePromptResult


def generate_reverse_prompt(
    image_path: Path, method: str = "clip_interrogator"
) -> ReversePromptResult:
    """Generate a reverse prompt for an image.

    Methods:
        - "clip_interrogator": Uses CLIP Interrogator for tag-based descriptions
        - "vlm": Uses a local vision-language model (e.g., moondream)
    """
    if method == "clip_interrogator":
        return _clip_interrogator(image_path)
    elif method == "vlm":
        return _vlm_describe(image_path)
    else:
        raise ValueError(f"Unknown method: {method}")


def _clip_interrogator(image_path: Path) -> ReversePromptResult:
    """Use CLIP Interrogator for style analysis."""
    try:
        from clip_interrogator import Config, Interrogator

        ci_config = Config(clip_model_name="ViT-L-14/openai")
        ci_config.apply_low_vram_defaults()
        ci = Interrogator(ci_config)

        from PIL import Image
        img = Image.open(image_path).convert("RGB")

        # Generate full prompt
        prompt = ci.interrogate(img)
        # Generate fast tags
        tags = ci.interrogate_fast(img)

        style_tags = [t.strip() for t in tags.split(",") if t.strip()]

        return ReversePromptResult(
            image_id=0,  # Caller will set this
            method="clip_interrogator",
            description=prompt,
            style_tags=style_tags,
            prompt_suggestion=prompt,
        )
    except ImportError:
        # Fallback: use CLIP model directly for basic description
        return _basic_clip_describe(image_path)


def _basic_clip_describe(image_path: Path) -> ReversePromptResult:
    """Basic reverse prompt using the already-loaded CLIP/SigLIP model."""
    from afterimage.embedding.encoder import EmbeddingEncoder

    encoder = EmbeddingEncoder()

    # Test against a set of aesthetic/style descriptors
    style_candidates = [
        "minimalist", "maximalist", "brutalist", "organic", "geometric",
        "warm", "cool", "moody", "bright", "dark", "vintage", "modern",
        "film noir", "vaporwave", "cyberpunk", "art deco", "art nouveau",
        "impressionist", "abstract", "photorealistic", "illustration",
        "watercolor", "oil painting", "digital art", "photography",
        "high contrast", "low contrast", "saturated", "desaturated",
        "soft light", "hard light", "golden hour", "blue hour",
        "portrait", "landscape", "still life", "architectural",
    ]

    image_embedding = encoder.encode_image(image_path)
    text_embeddings = encoder.encode_texts(style_candidates)

    import numpy as np
    similarities = np.dot(text_embeddings, image_embedding)
    top_indices = np.argsort(similarities)[::-1][:10]

    style_tags = [style_candidates[i] for i in top_indices]
    description = f"This image has a {', '.join(style_tags[:5])} aesthetic."
    prompt = ", ".join(style_tags[:8])

    return ReversePromptResult(
        image_id=0,
        method="clip_interrogator",
        description=description,
        style_tags=style_tags,
        prompt_suggestion=prompt,
    )


def _vlm_describe(image_path: Path) -> ReversePromptResult:
    """Use a local vision-language model for natural description."""
    try:
        from transformers import AutoModelForCausalLM, AutoTokenizer
        from PIL import Image

        model_id = "vikhyatk/moondream2"
        model = AutoModelForCausalLM.from_pretrained(model_id, trust_remote_code=True)
        tokenizer = AutoTokenizer.from_pretrained(model_id)

        img = Image.open(image_path).convert("RGB")

        enc_image = model.encode_image(img)
        description = model.answer_question(enc_image, "Describe the visual style, mood, and aesthetic of this image in detail.", tokenizer)
        prompt = model.answer_question(enc_image, "Generate a text-to-image prompt that would recreate this image.", tokenizer)

        return ReversePromptResult(
            image_id=0,
            method="vlm",
            description=description,
            style_tags=[],
            prompt_suggestion=prompt,
        )
    except ImportError:
        return _basic_clip_describe(image_path)
