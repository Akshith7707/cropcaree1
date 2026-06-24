import io
from pathlib import Path

from utils.disease import disease_dic

BASE_DIR = Path(__file__).resolve().parent.parent.parent
MODEL_PATH = BASE_DIR / "models" / "plant_disease_model.pth"

DISEASE_CLASSES = [
    "Apple___Apple_scab",
    "Apple___Black_rot",
    "Apple___Cedar_apple_rust",
    "Apple___healthy",
    "Blueberry___healthy",
    "Cherry_(including_sour)___Powdery_mildew",
    "Cherry_(including_sour)___healthy",
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot",
    "Corn_(maize)___Common_rust_",
    "Corn_(maize)___Northern_Leaf_Blight",
    "Corn_(maize)___healthy",
    "Grape___Black_rot",
    "Grape___Esca_(Black_Measles)",
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)",
    "Grape___healthy",
    "Orange___Haunglongbing_(Citrus_greening)",
    "Peach___Bacterial_spot",
    "Peach___healthy",
    "Pepper,_bell___Bacterial_spot",
    "Pepper,_bell___healthy",
    "Potato___Early_blight",
    "Potato___Late_blight",
    "Potato___healthy",
    "Raspberry___healthy",
    "Soybean___healthy",
    "Squash___Powdery_mildew",
    "Strawberry___Leaf_scorch",
    "Strawberry___healthy",
    "Tomato___Bacterial_spot",
    "Tomato___Early_blight",
    "Tomato___Late_blight",
    "Tomato___Leaf_Mold",
    "Tomato___Septoria_leaf_spot",
    "Tomato___Spider_mites Two-spotted_spider_mite",
    "Tomato___Target_Spot",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus",
    "Tomato___Tomato_mosaic_virus",
    "Tomato___healthy",
]

_model = None


def _torch_ready():
    try:
        import torch  # noqa: F401
        import torchvision  # noqa: F401
        return True
    except ImportError:
        return False


def model_available():
    return MODEL_PATH.exists() and _torch_ready()


def _get_transform():
    from torchvision import transforms

    return transforms.Compose([
        transforms.Resize(256),
        transforms.ToTensor(),
    ])


def _load_model():
    global _model
    if _model is None:
        import torch
        from utils.model import ResNet9

        if not MODEL_PATH.exists():
            raise FileNotFoundError("Disease model file not found.")
        _model = ResNet9(3, len(DISEASE_CLASSES))
        _model.load_state_dict(torch.load(MODEL_PATH, map_location=torch.device("cpu")))
        _model.eval()
    return _model


def predict_disease_from_image(image_bytes):
    import torch
    from PIL import Image

    model = _load_model()
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    tensor = _get_transform()(image)
    batch = torch.unsqueeze(tensor, 0)

    with torch.no_grad():
        outputs = model(batch)
        probabilities = torch.softmax(outputs, dim=1)
        confidence, prediction_idx = torch.max(probabilities, dim=1)

    label = DISEASE_CLASSES[prediction_idx.item()]
    confidence_pct = round(confidence.item() * 100, 2)
    info = disease_dic.get(label, "No extra information available for this label.")
    return label, confidence_pct, info
