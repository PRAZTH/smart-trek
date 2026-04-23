from flask import Flask, jsonify
from flask_cors import CORS
import requests
import os

# Updated Import: This tells Python to look inside the backend folder
try:
    from backend.model import get_recommendations
except ImportError:
    # This fallback allows it to still work locally if you run from inside /backend
    from model import get_recommendations

app = Flask(__name__)
CORS(app)

@app.route('/recommend/<name>', methods=['GET'])
def recommend(name):
    try:
        results = get_recommendations(name)
        
        if not results:
            return jsonify([]), 200

        for trek in results:
            try:
                weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={trek['lat']}&longitude={trek['lon']}&current_weather=true"
                response = requests.get(weather_url, timeout=5)
                
                if response.status_code == 200:
                    data = response.json()
                    current = data.get('current_weather', {})
                    trek['current_temp'] = current.get('temperature', "N/A")
                    trek['weather_code'] = current.get('weathercode', 0)
                else:
                    trek['current_temp'] = "N/A"
                    trek['weather_code'] = 0
                    
            except requests.exceptions.RequestException as e:
                print(f"Weather API error: {e}")
                trek['current_temp'] = "N/A"
                trek['weather_code'] = 0

        return jsonify(results)

    except Exception as e:
        print(f"Server Error: {e}")
        return jsonify({"error": "Internal Server Error", "details": str(e)}), 500

if __name__ == '__main__':
    # Render assigns a port dynamically via an environment variable
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)