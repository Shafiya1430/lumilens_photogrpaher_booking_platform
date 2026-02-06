"""
aws_app.py
AWS DynamoDB Integration Module for LumiLens Photographer Booking Platform

Includes:
- Users Table Operations
- Photographers Table Operations
- Bookings Table Operations
"""

import boto3
import uuid
from botocore.exceptions import ClientError

# ================= AWS CONFIG =================

AWS_REGION = "us-east-1"

dynamodb = boto3.resource("dynamodb", region_name=AWS_REGION)

# DynamoDB Tables
users_table = dynamodb.Table("LumiLens_Users")
photographers_table = dynamodb.Table("LumiLens_Photographers")
bookings_table = dynamodb.Table("LumiLens_Bookings")


# ================= USER OPERATIONS =================

def register_user(email, password):
    """Register a new user"""
    try:
        response = users_table.get_item(Key={"email": email})
        if "Item" in response:
            return False, "User already exists!"

        users_table.put_item(Item={
            "email": email,
            "password": password
        })

        return True, "User registered successfully!"

    except ClientError as e:
        return False, str(e)


def login_user(email, password):
    """Validate user login"""
    try:
        response = users_table.get_item(Key={"email": email})

        if "Item" not in response:
            return False

        return response["Item"]["password"] == password

    except ClientError:
        return False


# ================= PHOTOGRAPHER OPERATIONS =================

def get_all_photographers():
    """Fetch all photographers"""
    try:
        response = photographers_table.scan()
        return response.get("Items", [])

    except ClientError as e:
        print("Error fetching photographers:", e)
        return []


def get_photographer_by_id(photographer_id):
    """Fetch one photographer by ID"""
    try:
        response = photographers_table.get_item(
            Key={"photographer_id": photographer_id}
        )
        return response.get("Item")

    except ClientError as e:
        print("Error fetching photographer:", e)
        return None


# ================= BOOKING OPERATIONS =================

def create_booking(user_email, photographer_id, photographer_name, event_type, date):
    """Create a new booking"""
    try:
        booking_id = str(uuid.uuid4())

        bookings_table.put_item(Item={
            "booking_id": booking_id,
            "user_email": user_email,
            "photographer_id": photographer_id,
            "photographer_name": photographer_name,
            "event_type": event_type,
            "date": date,
            "status": "Confirmed"
        })

        return True, booking_id

    except ClientError as e:
        print("Error creating booking:", e)
        return False, None


def get_user_bookings(user_email):
    """Fetch bookings for logged-in user"""
    try:
        response = bookings_table.scan()
        all_bookings = response.get("Items", [])

        # Filter only user's bookings
        my_bookings = [b for b in all_bookings if b["user_email"] == user_email]

        return my_bookings

    except ClientError as e:
        print("Error fetching bookings:", e)
        return []
