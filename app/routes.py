from flask import render_template, request, redirect, url_for, jsonify
from app import app
import os
import base64
from model.model_inference import predict_food_detailed, get_top_predictions
from api.spoonacular_api import get_detailed_ingredients, get_nutrition_info
from flask import send_from_directory

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in {'png', 'jpg', 'jpeg'}

@app.route("/", methods=["GET", "POST"])
def index():
    prediction = None
    ingredients = None
    nutrition = None
    file_path = None
    confidence = None
    image_data = None

    if request.method == "POST":
        if 'file' not in request.files:
            return redirect(request.url)

        file = request.files['file']

        if file.filename == '':
            return redirect(request.url)

        if file and allowed_file(file.filename):
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
            file.save(file_path)
        
            # Convert image to base64 for display
            if os.path.exists(file_path):
                with open(file_path, "rb") as image_file:
                    image_data = base64.b64encode(image_file.read()).decode('utf-8')

            # Get detailed prediction
            prediction_data = predict_food_detailed(file_path)
            if prediction_data:
                prediction = prediction_data['vietnamese_name']
                confidence = prediction_data['confidence']
                
                # Get detailed ingredients
                ingredients = get_detailed_ingredients(prediction_data['class'])
                
                # Get nutrition info
                nutrition = get_nutrition_info(prediction_data['class'])

    return render_template("index.html",
                         prediction=prediction,
                         ingredients=ingredients,
                         nutrition=nutrition,
                         confidence=confidence,
                         image_data=image_data)

@app.route("/predict", methods=["POST"])
def predict_api():
    """API endpoint for predictions"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if file and allowed_file(file.filename):
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
            file.save(file_path)
            
            # Get detailed prediction
            prediction_data = predict_food_detailed(file_path)
            if prediction_data:
                # Get additional data
                ingredients = get_detailed_ingredients(prediction_data['class'])
                nutrition = get_nutrition_info(prediction_data['class'])
                
                return jsonify({
                    'success': True,
                    'prediction': prediction_data,
                    'ingredients': ingredients,
                    'nutrition': nutrition
                })
            else:
                return jsonify({'error': 'Prediction failed'}), 500
        
        return jsonify({'error': 'Invalid file type'}), 400
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route("/top_predictions", methods=["POST"])
def top_predictions_api():
    """API endpoint for top K predictions"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file and allowed_file(file.filename):
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
            file.save(file_path)
            
            top_k = request.form.get('top_k', 3, type=int)
            predictions = get_top_predictions(file_path, top_k)
            
            return jsonify({
                'success': True,
                'predictions': predictions
            })
        
        return jsonify({'error': 'Invalid file type'}), 400
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)