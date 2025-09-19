# realtime_dashboard.py
# pip install dash plotly pandas joblib

import dash
from dash import dcc, html, Input, Output
import pandas as pd
import joblib, random, datetime

# Load model + vectorizer
model = joblib.load("phishing_model.pkl")
vectorizer = joblib.load("vectorizer.pkl")

# Sample incoming messages (simulate emails/URLs)
messages = [
    "Verify your account immediately at http://fakebank-login.com",
    "Win a free iPhone, click now!",
    "Meeting scheduled at 10 AM tomorrow in conference room.",
    "Your account has been locked. Reset password at http://secure-update-paypal.com",
    "Invoice for your recent purchase is attached.",
    "Click here for free gift cards!"
]

history = []

# Initialize app
app = dash.Dash(__name__)

# Layout
app.layout = html.Div([
    html.H1("🚨 Real-Time Phishing Detection Dashboard"),
    html.Div(id="live-alert", style={"fontWeight": "bold", "color": "red"}),

    # Interval component for real-time updates
    dcc.Interval(
        id='interval-component',
        interval=1000,  # 1 second
        n_intervals=0
    ),

    html.Hr(),
    html.H3("Detection History"),
    dcc.Graph(id="history-graph")
])

# Detection function
def detect_phishing(text):
    X_test = vectorizer.transform([text])
    prediction = model.predict(X_test)[0]
    return "Phishing Detected" if prediction == 1 else "Safe"

# Callback for real-time alerts
@app.callback(
    [Output("live-alert", "children"),
     Output("history-graph", "figure")],
    [Input("interval-component", "n_intervals")]
)
def update_alerts(n):
    # Simulate incoming message
    text = random.choice(messages)
    result = detect_phishing(text)
    timestamp = datetime.datetime.now().strftime("%H:%M:%S")

    # Keep history (limit to last 50 messages to avoid memory issues)
    history.append({"time": timestamp, "text": text, "status": result})
    if len(history) > 50:
        history.pop(0)

    df = pd.DataFrame(history)

    alert_msg = f"[{timestamp}] {result}: {text}"

    fig = {
        "data": [
            {
                "x": df["time"],
                "y": (df["status"] == "Phishing Detected").astype(int).cumsum(),
                "type": "line",
                "name": "Phishing Count"
            },
            {
                "x": df["time"],
                "y": (df["status"] == "Safe").astype(int).cumsum(),
                "type": "line",
                "name": "Safe Count"
            }
        ],
        "layout": {"title": "Phishing vs Safe Over Time", "xaxis": {"title": "Time"}, "yaxis": {"title": "Count"}}
    }

    return alert_msg, fig

# Run server
if __name__ == "__main__":
    app.run(debug=True)
