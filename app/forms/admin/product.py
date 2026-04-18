from flask_wtf import FlaskForm
from wtforms.fields import StringField, FloatField, IntegerField, SubmitField, SelectField
from wtforms.validators import DataRequired, Length, NumberRange
from flask_wtf.file import FileField, FileAllowed

class AdminProductForm(FlaskForm):
    name = StringField("Product Name", validators=[
        DataRequired(message="This field cannot be left blank."),
        Length(min=3, max=70, message="Please enter between 3 and 70 characters.")
    ])
    description = StringField("Product Description", validators=[
        DataRequired(message="This field cannot be left blank."),
        Length(min=10, max=500, message="Please enter between 10 and 500 characters.")
    ])
    price = FloatField("Product Price", validators=[
        DataRequired(message="This field cannot be left blank."),
        NumberRange(min=0.01, max=1000000, message="Price must be between 0.01 and 1,000,000.")
    ])
    stock = IntegerField("Stock Quantity", validators=[
        DataRequired(message="This field cannot be left blank."),
        NumberRange(min=0, max=1000000, message="Please enter a stock quantity between 0 and 1,000,000.")
    ])
    image = FileField("Product İmage", validators=[
        FileAllowed(["jpg", "jpeg", "png", "gif"], "You can only input image files.(jpg, jpeg, png, gif)")
    ])
    category_id = SelectField("Category", coerce=int, validators=[
        DataRequired(message="Please select a category.")
    ])

    submit = SubmitField("Upload İmage")