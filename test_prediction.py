"""Optional manual smoke test for the bundled ML predictor.

Run directly with: python test_prediction.py
It is guarded so Django test discovery does not execute it.
"""

import os


def main():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    import django
    django.setup()
    from predictor import predict_job

    text = """
    Python Developer Intern at ABC Technologies. We are looking for a Python
    intern to work with Django, REST APIs and SQL. Fresher candidates are welcome.
    Apply through the official company careers website. No registration or training fee.
    """
    result = predict_job(text)
    print("\n================================")
    print(" AI FRAUDGUARD TEST")
    print("================================")
    print("Prediction         :", result["label"])
    print("Fraud Probability  :", result["fraud_score"], "%")
    print("Confidence         :", result["confidence"], "%")
    print("Risk               :", result["risk_level"])
    print("Fake Probability   :", result["fake_probability"])
    print("\nMessage:")
    print(result["message"])


if __name__ == "__main__":
    main()
