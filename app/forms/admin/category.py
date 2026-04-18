from flask_wtf import FlaskForm
from wtforms.fields import StringField, SubmitField
from wtforms.validators import DataRequired, Length
from flask_wtf.file import FileField, FileAllowed

class AdminCategoryForm(FlaskForm):
    name = StringField("Category Name", validators=[
        DataRequired(message="This field cannot be empty"),
        Length(min=3, max=100, message="Category name must be between 3 and 100 characters")
    ])
    description = StringField("Description", validators=[
        DataRequired(message="This field cannot be empty"),
        Length(min=5, max=300, message="Description must be between 5 and 300 characters")
    ])
    image = FileField("Product İmage", validators=[
    FileAllowed(["jpg", "jpeg", "png", "gif"], "You can only input image files.(jpg, jpeg, png, gif)")
    ])

    submit = SubmitField("Add Category")