from flask_wtf import FlaskForm
from flask_wtf.file import FileAllowed, FileField
from wtforms import DecimalField, SelectField, StringField, SubmitField, TextAreaField
from wtforms.validators import DataRequired, Length, NumberRange


class AuctionForm(FlaskForm):
    title = StringField(
        "Title",
        validators=[DataRequired(), Length(min=3, max=160)],
    )
    description = TextAreaField(
        "Description",
        validators=[DataRequired(), Length(min=10)],
    )
    starting_price = DecimalField(
        "Starting price",
        places=2,
        validators=[DataRequired(), NumberRange(min=0.01)],
    )
    end_time = StringField("Auction end time")
    category_id = SelectField(
        "Category",
        coerce=int,
        validators=[DataRequired()],
    )
    image = FileField(
        "Item image",
        validators=[
            FileAllowed(
                {"jpg", "jpeg", "png", "gif", "webp"},
                "Only JPG, JPEG, PNG, GIF, and WebP images are allowed.",
            )
        ],
    )
    submit = SubmitField("Create auction")

    @property
    def category(self):
        return self.category_id

    @property
    def image_file(self):
        return self.image


# A concise alias for callers that use the item-oriented name.
AuctionItemForm = AuctionForm