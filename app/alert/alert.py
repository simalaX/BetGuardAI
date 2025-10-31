import africastalking
import os
from dotenv import load_dotenv

load_dotenv()

username = os.getenv("AFRICASTALKING_USERNAME=sandbox")
api_key = os.getenv("AFRICASTALKING_API_KEY=atsk_f8659df548e012edbbdc3f678a6e63921bbda0590aa2e4d45268b2dcc198e057995cda90")
environment = os.getenv("AFRICASTALKING_ENVIRONMENT", "sandbox")

africastalking.initialize(username, api_key)

sms = africastalking.SMS

def send_alert_sms(phone_number, message):
    try:
        response = sms.send(message, [phone_number])
        print("SMS sent:", response)
        return True
    except Exception as e:
        print("SMS sending failed:", e)
        return False 
