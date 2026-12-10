'''
This Python script creates the Razorpay order from the saved order items,
reuses the gateway order on retry and verifies the payment on 
server
'''
import os,re
import hmac
import secrets
import requests
from flask import request,session,abort,Blueprint,current_app
from werkzeug.exceptions import HTTPException
from database.connection import DatabaseConnection
checkout = Blueprint("checkout",__name__)
RAZORPAY_API = "https://api.razorpay.com/v1"
@checkout.errorhandler(HTTPException)
def checkout_error(error):
    return {'error':error.description},error.code
@checkout.errorhandler(requests.RequestException)
def razorpay_unavailable(error):
    current_app.logger.warning(
        "Razorpay request failed : %s",type(error).__name__
    )
    return {"error":"Razorpay is temporarily "
    "unavailable.Try later"},502
def razorpay_keys():
    key_id = os.getenv("RAZORPAY_KEY_ID","")
    key_secret = os.getenv("RAZORPAY_KEY_SECRET","")
    if not key_id.startswith("rzp_test") or not key_secret:
        abort(503,description="Configure the Razorpay Test Mode keys")
    return key_id,key_secret
