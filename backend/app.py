from flask import Flask, jsonify
from flask_cors import CORS  # <--- 1. Import CORS
import requests
from model import get_recommendations

app = Flask(__name__)
CORS(app)  # <--- 2. Enable CORS for all routes

@app.route('/recommend/<name>', methods=['GET'])
def recommend(name):
    try:
        # Get recommendations from our ML model
        results = get_recommendations(name)
        
        # Add Live Weather for each recommendation
        for trek in results:
            weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={trek['lat']}&longitude={trek['lon']}&current_weather=true"
            response = requests.get(weather_url).json()
            
            # Use .get() to avoid crashes if API fails
            trek['current_temp'] = response.get('current_weather', {}).get('temperature', "N/A")
            trek['weather_code'] = response.get('current_weather', {}).get('weathercode', 0)

        return jsonify(results)
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # '0.0.0.0' is correct—it lets your phone connect to your laptop
    app.run(debug=True, host='0.0.0.0', port=5000)