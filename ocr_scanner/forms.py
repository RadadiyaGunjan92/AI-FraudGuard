from django import forms


class OCRUploadForm(forms.Form):
    image = forms.ImageField(
        label="Job / Internship image",
        widget=forms.ClearableFileInput(attrs={
            "accept": "image/*",
        }),
    )

    def clean_image(self):
        image = self.cleaned_data["image"]
        if image.size > 10 * 1024 * 1024:
            raise forms.ValidationError("Image must be 10 MB or smaller.")
        return image
