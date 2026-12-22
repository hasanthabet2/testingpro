from django import forms

from .validators import validate_password_length


class StyledForm(forms.Form):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class", "form-control")



class LoginForm(StyledForm):
    email = forms.EmailField(label="Email", max_length=100)
    password = forms.CharField(
        widget=forms.PasswordInput,
        label="Password",
        strip=False
    )


class ChangePasswordForm(StyledForm):
    current_password = forms.CharField(
        widget=forms.PasswordInput,
        strip=False
    )
    new_password = forms.CharField(
        min_length=8,
        max_length=16,
        widget=forms.PasswordInput,
        strip=False
    )
    confirm_password = forms.CharField(
        min_length=8,
        max_length=16,
        widget=forms.PasswordInput,
        strip=False
    )

    def clean(self):
        cleaned = super().clean()

        if cleaned.get("new_password") != cleaned.get("confirm_password"):
            raise forms.ValidationError("Passwords do not match.")

        if cleaned.get("new_password"):
            validate_password_length(cleaned["new_password"])

        return cleaned
