from flask_wtf import FlaskForm
from wtforms.fields import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Length, Email, EqualTo, ValidationError


def ascii_email_check(form, field):
    try:
        field.data.encode("ascii")
    except UnicodeEncodeError:
        raise ValidationError("Email must contain only English characters (ASCII).")

class RegisterForm(FlaskForm):
    username = StringField(label="Username", validators=[
        DataRequired(message="This field cannot be left empty."),
        Length(min=6, max=30, message="Username must be between 6 and 30 characters.")
    ])

    email = StringField(label="Email", validators=[
        DataRequired(message="This field cannot be left empty."),
        Email(message="Please enter a valid email address."),
        ascii_email_check
    ])

    password = PasswordField(label="Password", validators=[
        DataRequired(message="This field cannot be left empty."),
        Length(min=6, max=30, message="Password must be between 6 and 30 characters.")
    ])

    two_password = PasswordField(label="Confirm Password", validators=[
        DataRequired(message="This field cannot be left empty."),
        EqualTo(fieldname='password', message="Passwords do not match.")
    ])

    submit = SubmitField(label="Register")

class ResendEmailForm(FlaskForm):
    email = StringField(label="Email", validators=[
        DataRequired(message="This field cannot be left empty."),
        Email(message="Please enter a valid email address.")
    ])
        
    submit = SubmitField(label="ResendMail")