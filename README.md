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

## Personal portfolio assistant

Every public page includes an accessible **Ask about William** chat widget. It
reuses the existing self-hosted personal assistant, not the separate R Study
Buddy course project. Django's CSRF-protected `POST /api/assistant/` forwards a
bounded question/history to the dedicated homelab portfolio-chat endpoint. The
existing backend supplies William's public resume context and runs Qwen on his
GPU VM. Public project titles and summaries supplement that context so the bot
can also discuss this site's coursework. No private grades or server credentials
are sent, and conversations are not saved by this Django application.

The bridge uses a fixed upstream URL, validates roles and message sizes, limits
requests per browser, and falls back to clearly labeled, non-generative lookups
from published portfolio/resume facts if the homelab is offline. That fallback
does not pretend to be a live AI model and declines unpublished/private facts.
The original AI connection is retried after a brief outage cooldown. The browser
renders replies as text, keeps only a short in-memory
history and preserves the question after a failure. Gunicorn uses four threads
so a model request does not block all page loads. The backend requires the
existing `gpu-portfolio` VM (114) to be running. It shares a GPU with VM113, so
never stop another running guest just to start it.

Run `python manage.py test` to exercise page/widget coverage plus request
validation, CSRF, upstream errors, conversation context and throttling.
Run `node scripts/test-assistant.mjs` for dependency-free widget behavior tests.

Mountain photograph: Unsplash image `photo-1464822759023-fed622ff2c3b`. Barlow Condensed and Newsreader licenses are in `static/type/`.

### Dedicated Chatbase mode

The portfolio guide defaults to the repurposed R Study Buddy public embed ID.
The R case keeps its original evaluation example rather than linking to the retired tutor.
Set `PORTFOLIO_CHATBASE_ID` to another public embed ID to override the default,
or set it explicitly to an empty string to use the local assistant. Invalid IDs
also select the local assistant. Never use an API key here.

Before publishing, confirm the agent answers as William’s portfolio guide.
After deployment, open “Ask about William” and test a project-specific question
and a follow-up. An iframe rendering by itself is not proof of a model response.
