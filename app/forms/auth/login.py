from flask_wtf import FlaskForm
from wtforms.fields import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Length, Email, EqualTo
from .register import ascii_email_check

class LoginForm(FlaskForm):
    username = StringField(label="Username", validators=[
        DataRequired(message="This field cannot be left empty."),
        Length(min=6, max=30, message="Username must be between 6 and 30 characters.")
    ])
    password = PasswordField(label="Password", validators=[
        DataRequired(message="This field cannot be left empty."),
        Length(min=6, max=30, message="Password must be between 6 and 30 characters.")
    ])
    submit = SubmitField(label="Login")

class ForgotPassword(FlaskForm):
    email = StringField(label="Email", validators=[
        DataRequired(message="This field cannot be left empty."),
        Email(message="Please enter a valid email address."),
        ascii_email_check
    ])
    submit = SubmitField(label="Reset Password")

class ResetPassword(FlaskForm):
    password = PasswordField(label="Password", validators=[
        DataRequired(message="This field cannot be left empty."),
        Length(min=6, max=30, message="Password must be between 6 and 30 characters.")
    ])

    two_password = PasswordField(label="Confirm Password", validators=[
        DataRequired(message="This field cannot be left empty."),
        EqualTo(fieldname='password', message="Passwords do not match.")
    ])

    submit = SubmitField(label="Confirm Password")

class ForgotUsername(FlaskForm):
    email = StringField(label="Email", validators=[
        DataRequired(message="This field cannot be left empty."),
        Email(message="Please enter a valid email address."),
        ascii_email_check
    ])

    password = PasswordField(label="Password", validators=[
        DataRequired(message="This field cannot be left empty."),
        Length(min=6, max=30, message="Password must be between 6 and 30 characters.")
    ])
    submit = SubmitField(label="Send Username")