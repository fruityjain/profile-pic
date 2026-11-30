# Django Profile Images

User signup/login, profile picture upload, replace, remove, and a public profile page.

## Run it in VS Code

Open this folder in VS Code, then open the terminal (Ctrl + `).

**Windows (PowerShell):**
```powershell
python -m venv venv
venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open http://127.0.0.1:8000/ , click **Sign up**, then upload a picture.

If PowerShell blocks activation: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

## Pages
- `/signup/`, `/login/` - authentication
- `/profile/` - your page: upload, replace, remove picture; edit bio
- `/u/<username>/` - public profile page

## Optional
- Tests: `python manage.py test accounts`
- Admin: `python manage.py createsuperuser`, then /admin/

## How images are handled
- Validated: real image (Pillow), JPEG/PNG/GIF/WebP only, max 2 MB, max 25 megapixels.
- Processed: rotated per EXIF, metadata (incl. GPS) stripped, centre-cropped, resized to 400x400, saved as JPEG.
- Stored in `media/avatars/user_<id>/<random>.jpg`. The old file is deleted on replace, remove, or account deletion.
- Limits are set in `config/settings.py` (`MAX_AVATAR_SIZE`, `AVATAR_DIMENSION`, `MAX_AVATAR_PIXELS`).

## Setup Note
Configured Git version control and ignored local environment/cache files.
