import tensorflow as tf
import numpy as np
from tensorflow.keras.preprocessing import image
import os
import json

class VietnameseFoodClassifier:
    def __init__(self):
        self.model_path = os.path.join(os.path.dirname(__file__), 'food_model.h5')
        self.class_indices_path = os.path.join(os.path.dirname(__file__), 'class_indices.json')
        
        # Check if model exists
        if not os.path.exists(self.model_path):
            print(f" Model not found at: {self.model_path}")
            print("Please train the model first by running: python model/train_model.py")
            self.model = None
            self.class_indices = {}
            self.class_names = {}
            return
            
        if not os.path.exists(self.class_indices_path):
            print(f" Class indices not found at: {self.class_indices_path}")
            self.model = None
            self.class_indices = {}
            self.class_names = {}
            return
        
        try:
            # Load model and class indices
            self.model = tf.keras.models.load_model(self.model_path)
            
            with open(self.class_indices_path, 'r') as f:
                self.class_indices = json.load(f)
            
            # Create reverse mapping
            self.class_names = {v: k for k, v in self.class_indices.items()}
            
            print(f" Model loaded successfully!")
            print(f" Classes: {self.class_indices}")
            
        except Exception as e:
            print(f" Error loading model: {e}")
            self.model = None
            self.class_indices = {}
            self.class_names = {}
        
        # Vietnamese dish names and descriptions
        self.dish_info = {
            'banh_cuon': {
                'vietnamese_name': 'Bánh Cuốn',
                'description': 'Steamed rice rolls filled with seasoned ground pork and wood ear mushrooms',
                'typical_ingredients': ['Rice flour', 'Ground pork', 'Wood ear mushrooms', 'Shallots', 'Fish sauce'],
                'calories_per_serving': 180
            },
            'banh_mi': {
                'vietnamese_name': 'Bánh Mì',
                'description': 'Vietnamese sandwich with crispy baguette, meat, pickled vegetables, and herbs',
                'typical_ingredients': ['Baguette', 'Pork pate', 'Pork belly', 'Pickled carrots', 'Cilantro', 'Cucumber'],
                'calories_per_serving': 350
            },
            'pho': {
                'vietnamese_name': 'Phở',
                'description': 'Vietnamese noodle soup with aromatic broth, rice noodles, and meat',
                'typical_ingredients': ['Rice noodles', 'Beef or chicken', 'Beef/chicken broth', 'Star anise', 'Cinnamon', 'Ginger', 'Onions', 'Cilantro', 'Bean sprouts'],
                'calories_per_serving': 400
            }
        }
    
    def predict_food(self, img_path, return_confidence=True):
        """Predict Vietnamese food from image"""
        if self.model is None:
            return None
            
        try:
            # Load and preprocess image
            img = image.load_img(img_path, target_size=(224, 224))
            img_array = image.img_to_array(img) / 255.0
            img_array = np.expand_dims(img_array, axis=0)
            
            # Make prediction
            predictions = self.model.predict(img_array, verbose=0)
            predicted_class_idx = np.argmax(predictions[0])
            confidence = float(predictions[0][predicted_class_idx])
            
            # Get class name
            predicted_class = self.class_names[predicted_class_idx]
            
            if return_confidence:
                return {
                    'class': predicted_class,
                    'vietnamese_name': self.dish_info[predicted_class]['vietnamese_name'],
                    'confidence': confidence,
                    'description': self.dish_info[predicted_class]['description'],
                    'ingredients': self.dish_info[predicted_class]['typical_ingredients'],
                    'calories': self.dish_info[predicted_class]['calories_per_serving']
                }
            else:
                return predicted_class
                
        except Exception as e:
            print(f"Error in prediction: {e}")
            return None
    
    def get_top_predictions(self, img_path, top_k=3):
        """Get top K predictions with confidence scores"""
        if self.model is None:
            return []
            
        try:
            img = image.load_img(img_path, target_size=(224, 224))
            img_array = image.img_to_array(img) / 255.0
            img_array = np.expand_dims(img_array, axis=0)
            
            predictions = self.model.predict(img_array, verbose=0)[0]
            
            # Get top K predictions
            top_indices = np.argsort(predictions)[-top_k:][::-1]
            
            results = []
            for idx in top_indices:
                class_name = self.class_names[idx]
                confidence = float(predictions[idx])
                results.append({
                    'class': class_name,
                    'vietnamese_name': self.dish_info[class_name]['vietnamese_name'],
                    'confidence': confidence
                })
            
            return results
            
        except Exception as e:
            print(f"Error in top predictions: {e}")
            return []

# Global classifier instance
classifier = VietnameseFoodClassifier()

def predict_food(img_path):
    """Simple function for backward compatibility"""
    result = classifier.predict_food(img_path)
    return result['class'] if result else 'unknown'

def predict_food_detailed(img_path):
    """Get detailed prediction with confidence and info"""
    return classifier.predict_food(img_path)

def get_top_predictions(img_path, top_k=3):
    """Get top K predictions"""
    return classifier.get_top_predictions(img_path, top_k)