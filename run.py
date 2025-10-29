from app import app

if __name__ == "__main__":
    print(" Starting Vietnamese Food Recognition App...")
    print("=" * 50)
    print(" Open your browser and go to: http://localhost:5000")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)