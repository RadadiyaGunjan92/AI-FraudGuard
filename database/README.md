# AI FraudGuard database

The application uses Django migrations to create the schema.

Recommended MySQL database name:

`AI_FraudGuard_DB`

Set these values in `.env`:

```text
DB_ENGINE=mysql
MYSQL_DATABASE=AI_FraudGuard_DB
MYSQL_USER=root
MYSQL_PASSWORD=YOUR_MYSQL_PASSWORD
MYSQL_HOST=127.0.0.1
MYSQL_PORT=3306
```

Then run:

```text
python manage.py migrate
python manage.py seed_demo_data
```

`seed_demo_data` preserves all users and replaces only Job/Prediction/Flag, URL scan and OCR scan data with the controlled 3+3+3 demo set.
