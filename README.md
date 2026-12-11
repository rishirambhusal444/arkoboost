# Arkoboost

Arkoboost is a Django web app for username/password accounts, YouTube tasks, and OCR-based handle records. A user's YouTube profile can be connected later; Google OAuth is not required to create an account or use the current manual-login flow.

## Live test site

- Web app: <https://arkoboost.onrender.com>
- Create an account at `/signup/` with a username and password.
- The free Render service may sleep when idle, so its first request after a pause can take longer.

## OCR and account data

- OCR is sent to OCR.Space using `OCRSPACE_API_KEY`.
- The app stores extracted handles and scan results in PostgreSQL. It does not keep submitted screenshots as user records.
- Set `DATABASE_URL` to the Neon PostgreSQL connection string in the hosting service.

## Deploy on Render

The `render.yaml` blueprint defines a free Python web service. It expects `DATABASE_URL` and `OCRSPACE_API_KEY` as environment variables. `DJANGO_SUPERUSER_PASSWORD` is optional; when supplied, the startup command can create the Django admin account. Normal users can sign up without an admin account.

Render's free service and Neon free database are subject to each provider's current limits. The web service does not have persistent local file storage.

## Android app

The `android/` folder contains a small Android WebView app that opens the live site. It includes Android's image picker for the OCR upload form. The app needs an internet connection and a working hosted site; the APK is a mobile wrapper, not an offline copy of the Django backend.

Open the `android/` folder in Android Studio and build the `app` debug variant, or run `gradlew.bat assembleDebug` from that folder. The generated test APK is at `android/app/build/outputs/apk/debug/app-debug.apk`.

## Run the Django app locally

1. Create and activate a Python virtual environment.
2. Install dependencies with `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and set local values, including a database URL and OCR.Space key if testing OCR.
4. Run `python manage.py migrate` and then `python manage.py runserver`.

Never commit `.env`, `.env.local`, database connection strings, or API keys.
