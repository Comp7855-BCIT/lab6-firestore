# Lab 6 — Firestore Persistence

_Printable worksheet: `Lab-06-Firestore.docx`._

> **Note on the starter app:** this repository includes a **working in-memory
> Flask login/profile app** (`app.py`, `requirements.txt`, `templates/`) based
> on Lab 5. Run `python app.py` and log in with `student` / `secret`. Your job
> in Lab 6 is to replace the in-memory `profiles` dictionary with Firestore.
> The 2026 classroom starter repository is archived; the Markdown guide below
> is the canonical task description.

## Overview

In Lab 5, profiles were stored **in memory** (a Python dictionary), so data
disappeared whenever the server restarted. In Lab 6, keep the same Flask UX and
JSON API, but store and retrieve user profile data in **Google Cloud
Firestore**.

You will practice:

- Connecting a Flask app to Firestore
- Reading and writing documents
- Keeping HTML form routes and JSON API routes consistent
- Basic server-side validation and normalization

## Firestore Setup (Firebase Console)

1. Go to <https://console.firebase.google.com/>.
2. Create (or select) a Firebase project.
3. **Build → Firestore Database → Create database**.
   - Start in **test mode** for development (or use locked-down rules if
     required).
4. **Project settings → Service accounts → Generate new private key**.
   - Download the JSON key file and store it safely on your computer.
   - **Do not commit it to GitHub.**

### Configure credentials (Windows example)

Firestore clients look for credentials via `GOOGLE_APPLICATION_CREDENTIALS`.

**Option A (recommended) — current terminal session (PowerShell):**

```powershell
$env:GOOGLE_APPLICATION_CREDENTIALS = "C:\path\to\serviceAccountKey.json"
```

**Option B — set permanently (PowerShell):**

```powershell
setx GOOGLE_APPLICATION_CREDENTIALS "C:\path\to\serviceAccountKey.json"
```

Close and reopen your terminal after `setx`.

## Data Model

Use a Firestore collection named `profiles`:

- **Collection:** `profiles`
- **Document ID:** the username (e.g. `student`)
- **Fields:**
  - `first_name` (string)
  - `last_name` (string)
  - `student_id` (string)
  - (optional) `updated_at` (timestamp)

## Required Coding Tasks

### Task 1: Initialize Firestore

In `app.py`, create a Firestore client. Two common approaches are acceptable:

**Approach 1 — `firebase-admin`:**

- Initialize the Admin SDK once.
- Use `firestore.client()` to get a client.

**Approach 2 — `google-cloud-firestore` directly:**

- `from google.cloud import firestore`
- `firestore.Client()`

Either approach works as long as your app can read and write documents.

### Task 2: Replace In-Memory Storage With Firestore

In Lab 5, the app used a dictionary like `profiles = {}`. In Lab 6, your
profile routes should instead:

- **GET** profile data from Firestore (`profiles/{username}`)
- **POST** profile data to Firestore (`set` or `update`)

### Task 3: Keep Validation + Normalization

Keep (or implement) these helper functions:

- `get_current_user()`
- `validate_profile_data(first_name, last_name, student_id)`
- `normalize_profile_data(first_name, last_name, student_id)`

Validation requirements (same as Lab 5 unless instructed otherwise):

- All fields required
- `student_id` must be numeric

### Task 4: Update the HTML Profile Route

Update `/profile` so it works like Lab 5, backed by Firestore:

- **GET:** if logged in, fetch the existing profile from Firestore and render
  `profile.html` with existing values (if any).
- **POST:** validate, save to Firestore, redirect to `/`; on error, re-render
  `profile.html` with the error and form values.

### Task 5: Update the JSON API Endpoint

Update `/api/profile` so it reads/writes Firestore.

Required behaviors:

- If not logged in: return `401` JSON error.
- **GET:** return `{ "username": "...", "profile": { ... } }`.
  - If the profile doesn't exist yet, return an empty profile object or `null`
    (choose one and be consistent).
- **POST:**
  - Require `Content-Type: application/json`, otherwise return `415`.
  - Validate and save to Firestore.
  - On success: return `200` with
    `{ "message": "...", "profile": { ... } }`.
  - On validation error: return `400` with `{ "error": "..." }`.

## Run the App

```bash
python app.py
```

Visit <http://127.0.0.1:5000/> and log in with the demo user (`student` /
`secret`) if using the starter.

## Quick Test Checklist

- Restart Flask → the profile is still there (persistence verified).
- Submit an invalid `student_id` → validation error shown.
- `/api/profile` returns `401` if not logged in.
- `/api/profile` GET reflects what the HTML form saved.

## Troubleshooting

- **"Default credentials were not found" / permission errors:** confirm
  `GOOGLE_APPLICATION_CREDENTIALS` is set in the same terminal running Flask,
  the JSON path is correct, and Firestore is enabled for the project.
- **Firestore rules blocking reads/writes:** a database in locked mode may deny
  your client; test mode is easier for development.
- **Data not showing up:** in the Firebase console check **Firestore → Data**
  for the `profiles` collection and the `student` document.

## Worksheet to Submit

Save your completed answers/screenshots as a PDF named
`Lastname_Firstname_Lab6.pdf` and upload to the Lab 6 dropbox by the end of
Week 6:

- Answers to Activity 1
- Screenshot of your Firestore database after you created the first document
- Screenshot of your **create profile** route
- Screenshot of your **get profile** route
- Screenshot of your **update profile** route
- Screenshot of your **delete profile** route

Never submit your service account key JSON. Keep it in `.gitignore` and never
commit it.
