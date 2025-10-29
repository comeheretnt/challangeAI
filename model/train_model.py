import tensorflow as tf
from tensorflow.keras.preprocessing.image import ImageDataGenerator
from tensorflow.keras import layers, models
from tensorflow.keras.callbacks import EarlyStopping, ReduceLROnPlateau, ModelCheckpoint
import os
import json
import matplotlib.pyplot as plt
import numpy as np

# Kiểm tra dataset
BASE_DIR = os.path.join(os.path.dirname(__file__), '..', 'data', 'train')
IMG_SIZE = (224, 224)
BATCH_SIZE = 32
EPOCHS = 50  # Tăng epochs để có accuracy tốt hơn

print("🔍 Checking dataset...")
if not os.path.exists(BASE_DIR):
    print(f" Dataset directory not found: {BASE_DIR}")
    exit(1)

# Kiểm tra các thư mục con
subdirs = [d for d in os.listdir(BASE_DIR) if os.path.isdir(os.path.join(BASE_DIR, d))]
print(f" Found {len(subdirs)} classes: {subdirs}")

if len(subdirs) == 0:
    print(" No class directories found!")
    exit(1)

# Enhanced data augmentation
train_datagen = ImageDataGenerator(
    rescale=1./255,
    rotation_range=30,
    zoom_range=0.3,
    width_shift_range=0.2,
    height_shift_range=0.2,
    horizontal_flip=True,
    vertical_flip=True,
    brightness_range=[0.8, 1.2],
    shear_range=0.2,
    validation_split=0.2
)

print(" Loading training data...")
train_gen = train_datagen.flow_from_directory(
    BASE_DIR,
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    subset='training',
    class_mode='categorical'
)

print(" Loading validation data...")
val_gen = train_datagen.flow_from_directory(
    BASE_DIR,
    target_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    subset='validation',
    class_mode='categorical'
)

print(f" Training samples: {train_gen.samples}")
print(f" Validation samples: {val_gen.samples}")
print(f" Classes: {train_gen.class_indices}")

# Improved CNN architecture with Transfer Learning
base_model = tf.keras.applications.MobileNetV2(
    input_shape=(*IMG_SIZE, 3),
    include_top=False,
    weights='imagenet'
)

# Freeze base model layers
base_model.trainable = False

# Add custom classification head
model = models.Sequential([
    base_model,
    layers.GlobalAveragePooling2D(),
    layers.Dropout(0.2),
    layers.Dense(512, activation='relu'),
    layers.BatchNormalization(),
    layers.Dropout(0.3),
    layers.Dense(256, activation='relu'),
    layers.Dropout(0.2),
    layers.Dense(train_gen.num_classes, activation='softmax')
])

# Compile model
model.compile(
    optimizer=tf.keras.optimizers.Adam(learning_rate=0.001),
    loss='categorical_crossentropy',
    metrics=['accuracy']
)

# Callbacks
callbacks = [
    EarlyStopping(patience=10, restore_best_weights=True),
    ReduceLROnPlateau(factor=0.5, patience=5, min_lr=1e-7),
    ModelCheckpoint(
        filepath=os.path.join(os.path.dirname(__file__), 'best_model.h5'),
        save_best_only=True,
        monitor='val_accuracy'
    )
]

print(" Starting training...")
print("=" * 50)

# Train the model
history = model.fit(
    train_gen,
    epochs=EPOCHS,
    validation_data=val_gen,
    callbacks=callbacks,
    verbose=1
)

# Save model and class indices
model_path = os.path.join(os.path.dirname(__file__), 'food_model.h5')
model.save(model_path)

class_indices_path = os.path.join(os.path.dirname(__file__), 'class_indices.json')
with open(class_indices_path, 'w') as f:
    json.dump(train_gen.class_indices, f)

print(f" Model saved at: {model_path}")
print(f" Class indices saved at: {class_indices_path}")

# Plot training history
plt.figure(figsize=(15, 5))

plt.subplot(1, 3, 1)
plt.plot(history.history['accuracy'], label='Training Accuracy')
plt.plot(history.history['val_accuracy'], label='Validation Accuracy')
plt.title('Model Accuracy')
plt.xlabel('Epoch')
plt.ylabel('Accuracy')
plt.legend()

plt.subplot(1, 3, 2)
plt.plot(history.history['loss'], label='Training Loss')
plt.plot(history.history['val_loss'], label='Validation Loss')
plt.title('Model Loss')
plt.xlabel('Epoch')
plt.ylabel('Loss')
plt.legend()

plt.subplot(1, 3, 3)
# Plot learning rate if available
if 'lr' in history.history:
    plt.plot(history.history['lr'])
    plt.title('Learning Rate')
    plt.xlabel('Epoch')
    plt.ylabel('Learning Rate')
    plt.yscale('log')

plt.tight_layout()
plt.savefig(os.path.join(os.path.dirname(__file__), 'training_history.png'))
print(" Training history saved as training_history.png")

# Test model
print("\n Testing model...")
test_loss, test_acc = model.evaluate(val_gen, verbose=0)
print(f" Final validation accuracy: {test_acc:.4f}")
print(f" Final validation loss: {test_loss:.4f}")

# Generate classification report
from sklearn.metrics import classification_report
import numpy as np

print("\n Generating classification report...")
val_gen.reset()
predictions = model.predict(val_gen, verbose=0)
predicted_classes = np.argmax(predictions, axis=1)
true_classes = val_gen.classes

class_names = list(train_gen.class_indices.keys())
report = classification_report(true_classes, predicted_classes, target_names=class_names)
print(report)

print("\n🎉 Training completed successfully!")
