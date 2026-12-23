
import json
import os

INPUT_DIR = "output/prompts"
OUTPUT_FILE = "output/quality_report.json"

def check_prompt(data):
    errors = []

    if data.get("duration") != "10 seconds":
        errors.append("Invalid duration")

    if data.get("aspect_ratio") != "9:16":
        errors.append("Invalid aspect ratio")

    prompt = data.get("google_flow_prompt", "").lower()

    required = ["hook", "product introduction", "call to action"]

    for item in required:
        if item not in prompt:
            errors.append(f"Missing {item}")

    return errors

def main():
    reports = []
    
    if not os.path.exists(INPUT_DIR):
        raise FileNotFoundError(INPUT_DIR)

    files = sorted(
        f for f in os.listdir(INPUT_DIR)
        if f.endswith(".json")
    )

    for filename in files:
        path = os.path.join(INPUT_DIR, filename)

        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)

        errors = check_prompt(data)

        reports.append({
            "file": filename,
            "status": "PASS" if not errors else "FAIL",
            "errors": errors
        })

    total = len(reports)
    passed = sum(r["status"] == "PASS" for r in reports)

    result = {
        "engine": "RAKA AI Quality Control",
        "total_prompts": total,
        "passed": passed,
        "failed": total - passed,
        "overall_status": "PASS" if total == 4 and passed == 4 else "FAIL",
        "reports": reports
    }

    os.makedirs("output", exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print(json.dumps(result, indent=2, ensure_ascii=False))

    if result["overall_status"] != "PASS":
        raise SystemExit("RAKA QUALITY CONTROL FAILED")

    print("RAKA QUALITY CONTROL SUCCESS")

if __name__ == "__main__":
    main()
