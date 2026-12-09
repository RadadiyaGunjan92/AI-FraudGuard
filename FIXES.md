# Fixes applied in this build

- Fixed the `reports_report.report_file` -> `file` schema mismatch with a real `0002` migration.
- Added `report_type` and `file_name` fields and synchronized the bundled SQLite database.
- Fixed Report History so every CSV/PDF export is actually persisted and can be viewed/downloaded later.
- Fixed the broken `dashboard` URL reference in the reusable Back button.
- Added strict HTTP/HTTPS validation to the URL scanner and improved hostname/IP detection.
- Improved URL risk indicators and score handling.
- Added an OCR upload form with image validation and a 10 MB size limit.
- Removed the hard-coded-only Tesseract path; OCR now checks configuration, PATH, and common Windows locations.
- Improved OCR error messages so missing Tesseract/model problems do not produce an unhandled page error.
- Made the ML probability extraction robust to the saved classifier's class ordering.
- Cleaned duplicate media settings and added upload-size settings.
- Removed the bundled Windows virtual environment and generated Python cache files; setup now creates a fresh environment.
- Updated README with setup, migration, OCR, model, and report-history instructions.

## Validation performed in this environment

- All Python source files pass `compileall` syntax validation.
- The bundled SQLite database was inspected and aligned with the current `Report` model.
- The report migration sequence is present and the bundled database records `reports.0002_report_metadata_and_file` as applied.

A full Django runtime test could not be executed in this Linux build environment because the uploaded project contains a Windows virtual environment and this environment has no network access to install Django. The project is therefore packaged with the existing Windows-independent source, database, model artifacts, and an updated setup process.
- Reworked application Back buttons to use explicit hierarchy targets instead of fragile browser referrer/history behavior.
- Fixed the PDF report View flow: it now opens an application PDF viewer page with a working Back button; the raw PDF is served through a dedicated endpoint.
- Fixed CSV report viewing/back navigation and stale-record redirects.
- Fixed admin delete actions so stale IDs return to the same admin records page instead of raising a 404.
- Added a complete MySQL database dump at `database/fake_job_detection_mysql.sql` and switched the default DB configuration to MySQL.
\n- Removed the machine-specific `.env` file from the distributable ZIP; kept `.env.example` with safe placeholders and SQLite as the default.\n- Corrected setup documentation: the ZIP does not contain a MySQL dump, and migrations create the schema.\n- Revalidated Python syntax with `compileall` and checked rendered-template references; full Django runtime checks require installing project dependencies.\n