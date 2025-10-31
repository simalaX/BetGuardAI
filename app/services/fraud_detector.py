import numpy as np
from sklearn.ensemble import IsolationForest
from datetime import datetime, timedelta
from collections import deque
import africastalking


class FraudDetector:
    def _init_(self):  # Correct constructor
        #  Initialize ML model for anomaly detection
        self.model = IsolationForest(
            n_estimators=100, contamination=0.05, random_state=42
        )
        self.is_trained = False

        #  Store transaction timestamps for velocity checks
        self.transaction_times = deque(maxlen=20)

        # Initialize Africa's Talking (sandbox for now)
        africastalking.initialize(
            username="sandbox",  # keep this as "sandbox" for testing
            api_key="atsk_f8659df548e012edbbdc3f678a6e63921bbda0590aa2e4d45268b2dcc198e057995cda90"
        )
        self.sms = africastalking.SMS

    # ----------------------------------------------------
    #  Train Model
    # ----------------------------------------------------
    def train(self, transactions: list[float]):
        """Train the Isolation Forest model on historical transaction data."""
        if not transactions:
            raise ValueError("No transaction data provided for training")

        X = np.array(transactions).reshape(-1, 1)
        self.model.fit(X)
        self.is_trained = True
        print(" Model trained successfully.")

    # ----------------------------------------------------
    # Time-based Risk (Night-time transactions)
    # ----------------------------------------------------
    def _time_based_risk(self) -> float:
        """Adds risk if transaction happens at odd hours (e.g., 1AM - 5AM)."""
        current_hour = datetime.now().hour
        if 1 <= current_hour <= 5:
            print("⚠ Time-based risk applied (night transaction).")
            return 0.3  # moderate risk
        return 0.0

    # ----------------------------------------------------
    # Velocity Risk (Too many transactions quickly)
    # ----------------------------------------------------
    def _velocity_risk(self) -> float:
        """Adds risk if too many transactions occur within a short time."""
        now = datetime.now()
        self.transaction_times.append(now)
        recent = [t for t in self.transaction_times if now - t < timedelta(minutes=1)]

        if len(recent) > 5:  # More than 5 transactions per minute
            print("⚠ Velocity risk triggered.")
            return 0.4  # high risk
        return 0.0

    # ----------------------------------------------------
    #  SMS Alert
    # ----------------------------------------------------
    def _send_alert(self, amount: float, risk_score: float):
        """Sends SMS alert via Africa's Talking when fraud is detected."""
        message = (
            f" BetGuardAI Alert \n"
            f"Suspicious transaction detected!\n"
            f"Amount: KES {amount}\n"
            f"Risk Score: {risk_score}"
        )
        recipients = ["+254718902699"]  # Your admin or test phone number

        try:
            response = self.sms.send(message, recipients)
            print("SMS alert sent successfully:", response)
        except Exception as e:
            print(" SMS sending failed:", e)

    # ----------------------------------------------------
    #  Prediction Logic
    # ----------------------------------------------------
    def predict(self, amount: float) -> dict:
        """Predicts if a transaction is normal or anomalous."""
        if not self.is_trained:
            raise ValueError("Model not trained yet. Please train before predicting.")

        # ML anomaly detection
        X = np.array([[amount]])
        prediction = self.model.predict(X)[0]  # -1 = anomaly, 1 = normal
        ml_score = abs(self.model.decision_function(X)[0])

        # Add pattern-based risks
        time_risk = self._time_based_risk()
        velocity_risk = self._velocity_risk()

        # Combine risks
        total_risk = round(min(ml_score + time_risk + velocity_risk, 1.0), 3)
        is_anomaly = prediction == -1 or total_risk > 0.6

        # Send alert if suspicious
        if is_anomaly:
            self._send_alert(amount, total_risk)

        result = {
            "amount": amount,
            "is_anomaly": is_anomaly,
            "risk_score": total_risk,
            "details": {
                "ml_score": round(ml_score, 3),
                "time_risk": time_risk,
                "velocity_risk": velocity_risk
            }
        }

        print("🔍 Prediction result:", result)
        return result