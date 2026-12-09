from django.db import migrations, models


def populate_file_names(apps, schema_editor):
    Report = apps.get_model("reports", "Report")
    for report in Report.objects.all().iterator():
        name = report.file.name.rsplit("/", 1)[-1] if report.file else "generated_report"
        report.file_name = name or "generated_report"
        report.report_type = "PDF" if str(name).lower().endswith(".pdf") else "CSV"
        report.save(update_fields=["file_name", "report_type"])


def reverse_metadata(apps, schema_editor):
    pass


class Migration(migrations.Migration):
    dependencies = [
        ("reports", "0001_initial"),
    ]

    operations = [
        migrations.RenameField(
            model_name="report",
            old_name="report_file",
            new_name="file",
        ),
        migrations.AddField(
            model_name="report",
            name="report_type",
            field=models.CharField(
                choices=[("PDF", "PDF Report"), ("CSV", "CSV Report")],
                default="PDF",
                max_length=10,
            ),
        ),
        migrations.AddField(
            model_name="report",
            name="file_name",
            field=models.CharField(default="generated_report", max_length=255),
        ),
        migrations.RunPython(populate_file_names, reverse_metadata),
    ]
