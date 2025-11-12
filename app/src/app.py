from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
import requests
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///weather.db'
db = SQLAlchemy(app)

class Weather(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    city = db.Column(db.String(50))
    temperature = db.Column(db.Float)
    windspeed = db.Column(db.Float)
    winddirection = db.Column(db.Float)
    weathercode = db.Column(db.Integer)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

with app.app_context():
    db.create_all()

@app.route('/log', methods=['POST'])
def log_weather():
    city = "CustomCity"
    lat, lon = 50.0, 50.0  # coordinates
    url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
    res = requests.get(url).json()
    current = res.get("current_weather", {})

    temperature = current.get("temperature")
    windspeed = current.get("windspeed")
    winddirection = current.get("winddirection")
    weathercode = current.get("weathercode")

    record = Weather(
        city=city,
        temperature=temperature,
        windspeed=windspeed,
        winddirection=winddirection,
        weathercode=weathercode
    )
    db.session.add(record)
    db.session.commit()

    return jsonify({
        "status": "logged",
        "temperature": temperature,
        "windspeed": windspeed,
        "winddirection": winddirection,
        "weathercode": weathercode
    })

@app.route('/history', methods=['GET'])
def get_history():
    entries = Weather.query.order_by(Weather.timestamp.desc()).all()
    return jsonify([
        {
            "city": e.city,
            "temperature": e.temperature,
            "windspeed": e.windspeed,
            "winddirection": e.winddirection,
            "weathercode": e.weathercode,
            "time": e.timestamp.isoformat()
        } for e in entries
    ])

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)