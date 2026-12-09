from django import forms
from django.contrib.auth import get_user_model

User = get_user_model()


# ============================================================
# ADMIN USER CREATE FORM
# ============================================================

class AdminUserCreateForm(forms.ModelForm):

    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Enter password",
            }
        ),
        required=True,
    )

    password_confirm = forms.CharField(
        label="Confirm Password",
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Confirm password",
            }
        ),
        required=True,
    )

    is_active = forms.BooleanField(
        label="Active Account",
        required=False,
        initial=True,
    )

    is_staff = forms.BooleanField(
        label="Staff / Administrator",
        required=False,
    )

    is_superuser = forms.BooleanField(
        label="Superuser",
        required=False,
    )

    class Meta:
        model = User

        fields = [
            "username",
            "first_name",
            "last_name",
            "email",
            "password",
            "password_confirm",
            "is_active",
            "is_staff",
            "is_superuser",
        ]

        widgets = {
            "username": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter username",
                }
            ),
            "first_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter first name",
                }
            ),
            "last_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter last name",
                }
            ),
            "email": forms.EmailInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter email address",
                }
            ),
        }

    def __init__(self, *args, can_manage_admins=False, **kwargs):
        super().__init__(*args, **kwargs)

        self.can_manage_admins = can_manage_admins

        # Normal staff admin cannot create another
        # staff/admin/superuser account.
        if not can_manage_admins:
            self.fields["is_staff"].initial = False
            self.fields["is_staff"].widget = forms.HiddenInput()

            self.fields["is_superuser"].initial = False
            self.fields["is_superuser"].widget = forms.HiddenInput()

    def clean_username(self):
        username = self.cleaned_data.get("username")

        if not username:
            return username

        if User.objects.filter(username__iexact=username).exists():
            raise forms.ValidationError(
                "A user with this username already exists."
            )

        return username

    def clean(self):
        cleaned_data = super().clean()

        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")

        if password and password_confirm:
            if password != password_confirm:
                raise forms.ValidationError(
                    "Password and confirm password do not match."
                )

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)

        password = self.cleaned_data.get("password")

        if password:
            user.set_password(password)

        # Security:
        # Normal staff admins cannot create admin accounts.
        if not self.can_manage_admins:
            user.is_staff = False
            user.is_superuser = False

        if commit:
            user.save()

        return user


# ============================================================
# ADMIN USER UPDATE FORM
# ============================================================

class AdminUserUpdateForm(forms.ModelForm):

    new_password = forms.CharField(
        label="New Password",
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Leave blank to keep current password",
            }
        ),
        required=False,
    )

    new_password_confirm = forms.CharField(
        label="Confirm New Password",
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Confirm new password",
            }
        ),
        required=False,
    )

    is_active = forms.BooleanField(
        label="Active Account",
        required=False,
    )

    is_staff = forms.BooleanField(
        label="Staff / Administrator",
        required=False,
    )

    is_superuser = forms.BooleanField(
        label="Superuser",
        required=False,
    )

    class Meta:
        model = User

        fields = [
            "username",
            "first_name",
            "last_name",
            "email",
            "new_password",
            "new_password_confirm",
            "is_active",
            "is_staff",
            "is_superuser",
        ]

        widgets = {
            "username": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter username",
                }
            ),
            "first_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter first name",
                }
            ),
            "last_name": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter last name",
                }
            ),
            "email": forms.EmailInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Enter email address",
                }
            ),
        }

    def __init__(
        self,
        *args,
        can_manage_admins=False,
        **kwargs
    ):
        super().__init__(*args, **kwargs)

        self.can_manage_admins = can_manage_admins

        # ----------------------------------------------------
        # Only superuser can manage staff/superuser roles.
        # ----------------------------------------------------
        if not can_manage_admins:

            self.fields["is_staff"].initial = self.instance.is_staff
            self.fields["is_staff"].widget = forms.HiddenInput()

            self.fields["is_superuser"].initial = self.instance.is_superuser
            self.fields["is_superuser"].widget = forms.HiddenInput()

    def clean_username(self):
        username = self.cleaned_data.get("username")

        if not username:
            return username

        existing_user = User.objects.filter(
            username__iexact=username
        ).exclude(
            pk=self.instance.pk
        ).first()

        if existing_user:
            raise forms.ValidationError(
                "A user with this username already exists."
            )

        return username

    def clean(self):
        cleaned_data = super().clean()

        new_password = cleaned_data.get("new_password")
        new_password_confirm = cleaned_data.get(
            "new_password_confirm"
        )

        if new_password or new_password_confirm:

            if not new_password:
                raise forms.ValidationError(
                    "Please enter the new password."
                )

            if not new_password_confirm:
                raise forms.ValidationError(
                    "Please confirm the new password."
                )

            if new_password != new_password_confirm:
                raise forms.ValidationError(
                    "New password and confirmation do not match."
                )

        # ----------------------------------------------------
        # Prevent normal staff from changing admin roles.
        # ----------------------------------------------------
        if not self.can_manage_admins:

            cleaned_data["is_staff"] = self.instance.is_staff
            cleaned_data["is_superuser"] = self.instance.is_superuser

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)

        new_password = self.cleaned_data.get("new_password")

        if new_password:
            user.set_password(new_password)

        # ----------------------------------------------------
        # Security:
        # Normal staff cannot modify admin privileges.
        # ----------------------------------------------------
        if not self.can_manage_admins:
            user.is_staff = self.instance.is_staff
            user.is_superuser = self.instance.is_superuser

        if commit:
            user.save()

        return user