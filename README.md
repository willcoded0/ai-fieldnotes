# William Hall | Applied AI portfolio

[Live Django site](https://ai-fieldnotes.onrender.com/) · [Project index](https://ai-fieldnotes.onrender.com/projects/)

Six case studies cover R Study Buddy (Chatbase), an n8n job-search workflow, a two-agent LangChain application, The Bhojwaninator (Google Veo), a scikit-learn game-rating classifier, and Rally Pickleball (Django). Every detail page describes the problem, tools, features, contribution, challenge and lesson, with a visual and an external link where available.

## Run locally
```sh
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py test
.venv/bin/python manage.py runserver
```

`journal/models.py` defines the project records. Data migrations seed all six. Django views select records and render templates; authenticated staff can edit records at `/admin/` after running `manage.py createsuperuser` locally. Visitors do not need an account.

Render runs `bash build.sh` and `bash start.sh`. The free instance uses ephemeral SQLite; committed data migrations are the source of truth. The site does not collect visitor submissions.

Mountain photograph: Unsplash image `photo-1464822759023-fed622ff2c3b`. Barlow Condensed and Newsreader licenses are in `static/type/`.
