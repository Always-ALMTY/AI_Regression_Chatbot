
import json
from pathlib import Path


def save_results_to_json(test_results, output_file):

    output_path = Path(output_file)

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(test_results, file, indent=4)

    print(f"Regression data saved to: {output_path}")
