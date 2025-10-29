import os

# Đường dẫn cơ bản
BASE_DIR = os.path.abspath(os.path.dirname(__file__))

# Thư mục upload ảnh
UPLOAD_FOLDER = os.path.join(BASE_DIR, 'app', 'static', 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}

# API key cho Spoonacular (thay bằng key thật)
SPOONACULAR_API_KEY = "61140af6ba494a4e83d5f9af1f2b3048"

# Model configuration
MODEL_PATH = os.path.join(BASE_DIR, 'model', 'food_model.h5')
CLASS_INDICES_PATH = os.path.join(BASE_DIR, 'model', 'class_indices.json')

# Image processing
IMG_SIZE = (224, 224)
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)