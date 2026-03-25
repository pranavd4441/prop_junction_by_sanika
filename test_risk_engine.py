import json
from unittest import result
from riskengine.services import calculate_risk


def test_json(file_path):
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    print("\n==============================")
    print("Testing:", file_path)

    result = calculate_risk(data)

    print("Risk Score:", result.get("risk_score"))
    print("Risk Level:", result.get("risk_level"))
    print("Risk Factors:", result.get("risk_factors"))
    print("Recommended Docs:", result.get("recommended_documents"))


if __name__ == "__main__":

    # Add your test JSON files here
    test_files = [
        "seed_data/712_1.json",
        "seed_data/712_2.json",
        "seed_data/712_3.json",
        "seed_data/712_4.json",
        "seed_data/712_5.json",
        "seed_data/712_6.json"
    ]

    for file in test_files:
        test_json(file)