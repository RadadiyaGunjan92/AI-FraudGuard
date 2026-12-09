from urllib.parse import urlparse

from django import forms


class URLScanForm(forms.Form):
    url = forms.URLField(
        label="Job / Internship URL",
        max_length=200,
        widget=forms.URLInput(
            attrs={
                "class": "form-control form-control-lg",
                "placeholder": "https://example.com/job",
                "autocomplete": "url",
            }
        ),
    )

    def clean_url(self):
        value = self.cleaned_data["url"].strip()
        parsed = urlparse(value)
        if parsed.scheme.lower() not in {"http", "https"}:
            raise forms.ValidationError("Only HTTP and HTTPS URLs can be scanned.")
        if not parsed.hostname:
            raise forms.ValidationError("Please enter a valid website URL.")
        return value
