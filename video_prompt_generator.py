
import json
import os

INPUT_FILE = "output/video_campaign.json"
OUTPUT_DIR = "output/prompts"

def generate_prompt(data, variation):
    product = data["product"]
    audience = data["target_audience"]
    style = data["video_style"]

    hooks = [
        "Pernah mengalami masalah seperti ini?",
        "Jangan buru-buru beli sebelum melihat ini!",
        "Ternyata banyak orang belum tahu produk ini.",
        "Kalau kamu sedang mencari produk seperti ini, simak!"
    ]

    return {
        "video_number": variation + 1,
        "product": product,
        "duration": "10 seconds",
        "aspect_ratio": "9:16",
        "resolution": "720p",
        "style": style,
        "target_audience": audience,
        "google_flow_prompt": f"""
Create a realistic 10-second vertical 9:16 UGC affiliate video.

Product: {product}

Opening hook: {hooks[variation]}

Scene 1 (0-3 seconds):
Presenter delivers a strong curiosity hook.

Scene 2 (3-7 seconds) - PRODUCT INTRODUCTION:
Show the product clearly with natural hand movements.
Keep the original product packaging, logo, colors and shape unchanged.

Scene 3 (7-10 seconds) - CALL TO ACTION:
Presenter delivers a natural affiliate call to action.

Visual style: {style}.
Natural lighting, realistic smartphone camera,
clear Indonesian speech, accurate lip synchronization.
No exaggerated claims, no invented product specifications.
720p quality.
"""
    }

def main():
    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    results = []

    for i in range(4):
        prompt = generate_prompt(data, i)
        results.append(prompt)

        filename = f"video_prompt_{i+1}.json"

        with open(
            os.path.join(OUTPUT_DIR, filename),
            "w",
            encoding="utf-8"
        ) as f:
            json.dump(prompt, f, indent=2, ensure_ascii=False)

    print("RAKA AI VIDEO PROMPT GENERATOR SUCCESS")
    print("Total prompts generated:", len(results))

if __name__ == "__main__":
    main()
