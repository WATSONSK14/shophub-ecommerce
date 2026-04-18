from itsdangerous import URLSafeTimedSerializer
from flask import current_app
from itsdangerous import BadSignature, SignatureExpired


EMAIL_VERIFICATION_SALT = "email-verification"
PASSWORD_RESET_SALT = "password-reset"
USERNAME_SEND_SALT = "username-send"

def generate_verification_token(email, salt):
    serializer = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
    return serializer.dumps(email, salt=salt)

def confirm_verification_token(token, salt, expiration):
    serializer = URLSafeTimedSerializer(current_app.config["SECRET_KEY"])
    try:
        email = serializer.loads(
            token,
            salt=salt,
            max_age=expiration
        )
    except (BadSignature, SignatureExpired):
        return None
    return email