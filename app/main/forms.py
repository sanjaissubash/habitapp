"""
Forms for the main blueprint:
- SignupForm, LoginForm
- HabitForm (for adding habits from the dashboard)
"""

from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    PasswordField,
    SubmitField,
    SelectField,
    IntegerField,
    TextAreaField,
)
from wtforms.validators import (
    DataRequired,
    Email,
    EqualTo,
    Length,
    NumberRange,
    Optional,
    ValidationError,
)

# Shared choices for select inputs
HABIT_TYPE_CHOICES = [("good", "Good"), ("bad", "Bad")]
HABIT_FREQ_CHOICES = [("daily", "Daily"), ("weekly", "Weekly"), ("monthly", "Monthly")]


class SignupForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    username = StringField("Username", validators=[Length(min=3, max=50)])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField(
        "Confirm Password", validators=[DataRequired(), EqualTo("password")]
    )
    submit = SubmitField("Sign Up")


class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired()])
    submit = SubmitField("Login")


class HabitForm(FlaskForm):
    """
    Add-habit form for the dashboard.
    Matches models.Habit fields + your conditional rules:
    - If type == 'good'  -> reward required
    - If type == 'bad'   -> cue required
    - If frequency in weekly/monthly -> purpose required
    """

    name = StringField("What is the habit?", validators=[DataRequired(), Length(max=200)])
    type = SelectField("Good or Bad?", choices=HABIT_TYPE_CHOICES, validators=[DataRequired()])
    frequency = SelectField("Frequency", choices=HABIT_FREQ_CHOICES, validators=[DataRequired()])

    count = IntegerField("Count", validators=[DataRequired(), NumberRange(min=1, message="Must be ≥ 1")])

    # Conditional / optional fields
    reward = StringField("Reward", validators=[Optional(), Length(max=255)])
    cue = StringField("Cue", validators=[Optional(), Length(max=255)])
    purpose = StringField("Purpose", validators=[Optional(), Length(max=255)])

    notes = TextAreaField("Notes (optional)", validators=[Optional(), Length(max=2000)])

    submit = SubmitField("Add Habit")

    def validate(self, extra_validators=None):
        """
        Custom cross-field validation for conditional requirements.
        """
        rv = super().validate(extra_validators=extra_validators)
        if not rv:
            return False

        # Enforce conditional fields
        if self.type.data == "good" and not (self.reward.data and self.reward.data.strip()):
            self.reward.errors.append("Reward is required for good habits.")
            return False

        if self.type.data == "bad" and not (self.cue.data and self.cue.data.strip()):
            self.cue.errors.append("Cue is required for bad habits.")
            return False

        if self.frequency.data in ("weekly", "monthly") and not (self.purpose.data and self.purpose.data.strip()):
            self.purpose.errors.append("Purpose is required for weekly/monthly habits.")
            return False

        return True

