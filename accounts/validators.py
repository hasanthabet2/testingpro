
import string

from django.core.exceptions import ValidationError

PASSWORD_MIN_LENGTH = 8
PASSWORD_MAX_LENGTH = 16


def validate_password_length(password):
    if not isinstance(password, str):
        raise ValidationError("Password must be text.")

    if not PASSWORD_MIN_LENGTH <= len(password) <= PASSWORD_MAX_LENGTH:
        raise ValidationError("Password must be between 8 and 16 characters.")

    if any(char.isspace() for char in password):
        raise ValidationError("Password must not contain whitespace.")

    if not any(char.isupper() for char in password):
        raise ValidationError("Password must contain an uppercase letter.")

    if not any(char.islower() for char in password):
        raise ValidationError("Password must contain a lowercase letter.")

    if not any(char.isdigit() for char in password):
        raise ValidationError("Password must contain a digit.")

    if not any(char in string.punctuation for char in password):
        raise ValidationError("Password must contain a special character.")

    return password


class PasswordLengthValidator:
    def validate(self, password, user=None):
        validate_password_length(password)

    def get_help_text(self):
        return (
            "Password must contain 8-16 characters, including an "
            "uppercase letter, a lowercase letter, a digit, "
            "and a special character, without whitespace."
        )
