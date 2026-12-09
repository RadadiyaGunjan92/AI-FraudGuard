# from django import forms
# from django.contrib.auth.models import User
# from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm


# class RegisterForm(UserCreationForm):
#     email = forms.EmailField(
#         required=True,
#         widget=forms.EmailInput(
#             attrs={"class": "form-control", "placeholder": "Email address"}
#         ),
#     )
#     first_name = forms.CharField(
#         required=True,
#         widget=forms.TextInput(
#             attrs={"class": "form-control", "placeholder": "First name"}
#         ),
#     )
#     last_name = forms.CharField(
#         required=True,
#         widget=forms.TextInput(
#             attrs={"class": "form-control", "placeholder": "Last name"}
#         ),
#     )

#     class Meta:
#         model = User
#         fields = [
#             "first_name",
#             "last_name",
#             "username",
#             "email",
#             "password1",
#             "password2",
#         ]

#     def __init__(self, *args, **kwargs):
#         super().__init__(*args, **kwargs)
#         for name in self.fields:
#             self.fields[name].widget.attrs.setdefault("class", "form-control")
#         self.fields["username"].widget.attrs["placeholder"] = "Username"
#         self.fields["password1"].widget.attrs["placeholder"] = "Password"
#         self.fields["password2"].widget.attrs["placeholder"] = "Confirm password"


# class ProfileUpdateForm(forms.ModelForm):
#     class Meta:
#         model = User
#         fields = ["first_name", "last_name", "username", "email"]
#         widgets = {
#             "first_name": forms.TextInput(attrs={"class": "form-control"}),
#             "last_name": forms.TextInput(attrs={"class": "form-control"}),
#             "username": forms.TextInput(attrs={"class": "form-control"}),
#             "email": forms.EmailInput(attrs={"class": "form-control"}),
#         }


# class CustomPasswordChangeForm(PasswordChangeForm):
#     old_password = forms.CharField(
#         label="Current password",
#         widget=forms.PasswordInput(
#             attrs={"class": "form-control", "placeholder": "Current password"}
#         ),
#     )
#     new_password1 = forms.CharField(
#         label="New password",
#         widget=forms.PasswordInput(
#             attrs={"class": "form-control", "placeholder": "New password"}
#         ),
#     )
#     new_password2 = forms.CharField(
#         label="Confirm new password",
#         widget=forms.PasswordInput(
#             attrs={"class": "form-control", "placeholder": "Confirm new password"}
#         ),
#     )








# =========================================================
# accounts/forms.py
# COMPLETE FILE
# =========================================================

from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm


class RegisterForm(UserCreationForm):

    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(
            attrs={
                "class": "form-control",
                "placeholder": "Email address",
                "autocomplete": "email",
            }
        ),
    )

    first_name = forms.CharField(
        required=True,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "First name",
            }
        ),
    )

    last_name = forms.CharField(
        required=True,
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Last name",
            }
        ),
    )

    class Meta:
        model = User
        fields = [
            "first_name",
            "last_name",
            "username",
            "email",
            "password1",
            "password2",
        ]

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("An account with this email address already exists.")
        return email

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError("This username is already in use. Please choose another.")
        return username

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for name in self.fields:
            self.fields[name].widget.attrs.setdefault(
                "class",
                "form-control"
            )

        self.fields["username"].widget.attrs["placeholder"] = "Username"
        self.fields["password1"].widget.attrs["placeholder"] = "Password"
        self.fields["password2"].widget.attrs["placeholder"] = "Confirm password"


class ProfileUpdateForm(forms.ModelForm):

    class Meta:
        model = User
        fields = [
            "first_name",
            "last_name",
            "username",
            "email",
        ]

        widgets = {
            "first_name": forms.TextInput(
                attrs={"class": "form-control"}
            ),
            "last_name": forms.TextInput(
                attrs={"class": "form-control"}
            ),
            "username": forms.TextInput(
                attrs={"class": "form-control"}
            ),
            "email": forms.EmailInput(
                attrs={"class": "form-control"}
            ),
        }


class CustomPasswordChangeForm(PasswordChangeForm):

    old_password = forms.CharField(
        label="Current Password",
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Enter current password",
                "autocomplete": "current-password",
            }
        ),
    )

    new_password1 = forms.CharField(
        label="New Password",
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Enter new password",
                "autocomplete": "new-password",
            }
        ),
    )

    new_password2 = forms.CharField(
        label="Confirm New Password",
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Confirm new password",
                "autocomplete": "new-password",
            }
        ),
    )

# =========================================================
# FORGOT PASSWORD
# =========================================================

class ForgotPasswordForm(forms.Form):

    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(
            attrs={
                "class": "form-control",
                "placeholder": "Enter your registered email",
                "autocomplete": "email",
            }
        ),
    )


# =========================================================
# RESET PASSWORD
# =========================================================

class ResetPasswordForm(forms.Form):

    new_password = forms.CharField(
        label="New password",
        required=True,
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Enter new password",
                "autocomplete": "new-password",
            }
        ),
    )

    confirm_password = forms.CharField(
        label="Confirm password",
        required=True,
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Confirm new password",
                "autocomplete": "new-password",
            }
        ),
    )

    def clean(self):

        cleaned_data = super().clean()

        password = cleaned_data.get("new_password")
        confirm = cleaned_data.get("confirm_password")

        if password and confirm and password != confirm:
            raise forms.ValidationError(
                "New password and confirm password do not match."
            )

        if password and len(password) < 8:
            raise forms.ValidationError(
                "Password must contain at least 8 characters."
            )

        return cleaned_data