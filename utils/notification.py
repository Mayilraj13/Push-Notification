from flask_mail import Message
from extensions import mail
from flask import url_for, current_app
from itsdangerous import URLSafeTimedSerializer


def send_verification_email(user):
    serializer = URLSafeTimedSerializer(current_app.secret_key)
    token = serializer.dumps(user.email, salt='email-verify')

    verify_url = url_for('auth.verify_email', token=token, _external=True)
    subject = "Email Verification"
    body = f"Hello {user.full_name}, please click the link to verify your email: {verify_url}"

    msg = Message(subject, recipients=[user.email])
    msg.body = body
    mail.send(msg)
