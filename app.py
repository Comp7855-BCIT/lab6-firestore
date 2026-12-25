"""Lab 6 starter — Flask Login + Profile, currently using in-memory storage.

This is a working Lab 5-style Flask app. In Lab 6, your job is to replace the
in-memory `profiles` dictionary with Google Cloud Firestore. See README.md and
Lab-06-Firestore.docx for the full task and worksheet.
"""

import os

from flask import Flask, jsonify, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY", "dev-secret-key")

dummy_user = {"username": "student", "password": "secret"}

# TODO (Lab 6): replace this in-memory store with Firestore collection `profiles`
profiles: dict[str, dict] = {}


def get_current_user():
    """Return the logged-in username from the session, or None."""
    if session.get("logged_in"):
        return session.get("username")
    return None


def validate_profile_data(first_name, last_name, student_id):
    """Return None if valid, or an error message string."""
    if not first_name or not str(first_name).strip():
        return "First name is required."
    if not last_name or not str(last_name).strip():
        return "Last name is required."
    if not student_id or not str(student_id).strip():
        return "Student ID is required."
    if not str(student_id).strip().isdigit():
        return "Student ID must be numeric."
    return None


def normalize_profile_data(first_name, last_name, student_id):
    """Trim whitespace and return a clean profile dictionary."""
    return {
        "first_name": str(first_name).strip(),
        "last_name": str(last_name).strip(),
        "student_id": str(student_id).strip(),
    }


@app.route("/")
def home():
    current_user = get_current_user()
    if current_user:
        return render_template("dashboard.html", username=current_user)
    return redirect(url_for("login"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    if username == dummy_user["username"] and password == dummy_user["password"]:
        session["logged_in"] = True
        session["username"] = username
        return redirect(url_for("home"))
    return render_template("login.html", error="Invalid credentials. Try again.")


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))


@app.route("/profile", methods=["GET", "POST"])
def profile():
    current_user = get_current_user()
    if not current_user:
        return redirect(url_for("login"))

    if request.method == "POST":
        first_name = request.form.get("first_name", "")
        last_name = request.form.get("last_name", "")
        student_id = request.form.get("student_id", "")
        error = validate_profile_data(first_name, last_name, student_id)
        if error:
            profile_data = {
                "first_name": first_name,
                "last_name": last_name,
                "student_id": student_id,
            }
            return render_template("profile.html", error=error, profile=profile_data)

        profiles[current_user] = normalize_profile_data(first_name, last_name, student_id)
        return redirect(url_for("home"))

    return render_template("profile.html", profile=profiles.get(current_user, {}))


@app.route("/api/profile", methods=["GET", "POST", "DELETE"])
def api_profile():
    current_user = get_current_user()
    if not current_user:
        return jsonify({"error": "Unauthorized"}), 401

    if request.method == "GET":
        return jsonify(
            {"username": current_user, "profile": profiles.get(current_user)}
        )

    if request.method == "DELETE":
        profiles.pop(current_user, None)
        return jsonify({"message": "Profile deleted."})

    if not request.is_json:
        return jsonify({"error": "Content-Type must be application/json"}), 415

    payload = request.get_json(silent=True) or {}
    first_name = payload.get("first_name", "")
    last_name = payload.get("last_name", "")
    student_id = payload.get("student_id", "")

    error = validate_profile_data(first_name, last_name, student_id)
    if error:
        return jsonify({"error": error}), 400

    profiles[current_user] = normalize_profile_data(first_name, last_name, student_id)
    return jsonify(
        {
            "message": "Profile saved.",
            "profile": profiles[current_user],
        }
    )


if __name__ == "__main__":
    app.run(debug=True, port=5000)
