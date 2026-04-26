"""Flask web app for the microscope size calculator project."""

from __future__ import annotations

import os
from pathlib import Path
from uuid import uuid4

from flask import Flask, flash, render_template, request, url_for
from werkzeug.utils import secure_filename

from core import calculate_real_size, format_breakdown, get_supported_microscopes, get_supported_units
from database import fetch_records, init_db, save_record

PROJECT_DIR = Path(__file__).resolve().parent
UPLOAD_FOLDER = PROJECT_DIR / "static" / "uploads"
ALLOWED_IMAGE_TYPES = {"png", "jpg", "jpeg", "gif", "bmp", "webp"}

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-secret-key")
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024


# I create what the app needs at startup so first run is smooth.
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
init_db()


def allowed_file(filename: str) -> bool:
    # Quick check so only image uploads are accepted.
    if "." not in filename:
        return False
    file_extension = filename.rsplit(".", 1)[1].lower()
    return file_extension in ALLOWED_IMAGE_TYPES


def fresh_form_state() -> dict[str, str]:
    # One place for defaults keeps GET and POST behavior consistent.
    return {
        "username": "",
        "measured": "",
        "microscope": get_supported_microscopes()[0],
        "unit": "um",
    }


def render_home(
    form_state: dict[str, str],
    calc_result=None,
    breakdown_text: str | None = None,
    preview_image_url: str | None = None,
):
    # I made this tiny helper so I do not repeat render_template blocks.
    return render_template(
        "index.html",
        microscopes=get_supported_microscopes(),
        units=get_supported_units(),
        form_data=form_state,
        result=calc_result,
        breakdown=breakdown_text,
        uploaded_image_url=preview_image_url,
        records=fetch_records(limit=50),
    )


@app.route("/", methods=["GET", "POST"])
def index():
    # I keep form values in one dict so the page can repopulate fields.
    form_state = fresh_form_state()

    calc_result = None
    breakdown_text = None
    preview_image_url = None

    if request.method == "POST":
        user_name = request.form.get("username", "").strip()
        measured_text = request.form.get("measured", "").strip()
        scope_name = request.form.get("microscope", "")
        unit_name = request.form.get("unit", "")

        form_state.update(
            {
                "username": user_name,
                "measured": measured_text,
                "microscope": scope_name,
                "unit": unit_name,
            }
        )

        if not user_name:
            flash("Please enter your username first.", "error")
            return render_home(form_state, calc_result, breakdown_text, preview_image_url)

        try:
            measured_mm = float(measured_text)
            calc_result = calculate_real_size(measured_mm, scope_name, unit_name)

            image_upload = request.files.get("image")
            saved_image_rel_path = None

            # If an image is attached, I save it to static/uploads.
            if image_upload and image_upload.filename:
                if not allowed_file(image_upload.filename):
                    raise ValueError("Only image files are allowed: png, jpg, jpeg, gif, bmp, webp.")

                safe_name = secure_filename(image_upload.filename)
                file_suffix = Path(safe_name).suffix.lower()
                new_file_name = f"{uuid4().hex}{file_suffix}"
                final_path = UPLOAD_FOLDER / new_file_name
                image_upload.save(final_path)

                saved_image_rel_path = f"uploads/{new_file_name}"
                preview_image_url = url_for("static", filename=saved_image_rel_path)

            save_record(
                username=user_name,
                measured_size_mm=calc_result.measured_size_mm,
                real_size_mm=calc_result.real_size_mm,
                microscope_type=calc_result.microscope_type,
                output_unit=calc_result.output_unit,
                image_path=saved_image_rel_path,
            )

            breakdown_text = format_breakdown(calc_result)
            flash("Done. Your calculation has been saved.", "success")
        except ValueError as err:
            flash(str(err), "error")

    return render_home(form_state, calc_result, breakdown_text, preview_image_url)


@app.route("/health")
def health() -> tuple[dict[str, str], int]:
    return {"status": "ok"}, 200


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)
