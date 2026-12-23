
import json
import os

def load_campaign():
    with open("campaign.json", "r", encoding="utf-8") as file:
        return json.load(file)

def generate_video_campaign(campaign):
    product = campaign["product_name"]
    audience = campaign["target_audience"]
    problem = campaign["main_problem"]
    benefit = campaign["main_benefit"]
    duration = campaign["video_duration"]
    style = campaign["video_style"]

    result = {
        "product": product,
        "target_audience": audience,
        "duration": duration,
        "video_style": style,
        "scenes": [
            {
                "scene": 1,
                "duration": "0-3 detik",
                "type": "HOOK",
                "prompt": f"Tampilkan situasi yang menggambarkan masalah: {problem}. Visual menarik dan realistis."
            },
            {
                "scene": 2,
                "duration": "3-7 detik",
                "type": "PRODUCT INTRODUCTION",
                "prompt": f"Tampilkan produk {product} secara jelas dan natural. Tonjolkan manfaat: {benefit}."
            },
            {
                "scene": 3,
                "duration": "7-10 detik",
                "type": "CALL TO ACTION",
                "prompt": f"Presenter mengajak {audience} melihat produk dan mengecek detailnya."
            }
        ]
    }

    return result

def main():
    campaign = load_campaign()
    output = generate_video_campaign(campaign)

    os.makedirs("output", exist_ok=True)

    with open("output/video_campaign.json", "w", encoding="utf-8") as file:
        json.dump(output, file, indent=2, ensure_ascii=False)

    print("RAKA VIDEO PRODUCTION ENGINE SUCCESS")
    print(json.dumps(output, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
