"""Download pretrained PlantVillage ResNet9 weights (~26 MB)."""

from pathlib import Path
import urllib.request

MODEL_URL = (
    "https://raw.githubusercontent.com/MGJillaniMughal/"
    "Harvestify-Full-End-to-End-Project/main/models/plant_disease_model.pth"
)
OUTPUT_PATH = Path(__file__).resolve().parent.parent / "models" / "plant_disease_model.pth"


def main():
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    if OUTPUT_PATH.exists():
        print(f"Already exists: {OUTPUT_PATH}")
        return

    print(f"Downloading model to {OUTPUT_PATH} ...")
    urllib.request.urlretrieve(MODEL_URL, OUTPUT_PATH)
    print("Done.")


if __name__ == "__main__":
    main()
