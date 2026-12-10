# William Hall | Field Notes

Independent Django recreation of the AI portfolio assignment. Start locally:

```sh
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py runserver 127.0.0.1:8765
```

`manage.py test` verifies the archive. Use `manage.py createsuperuser` and `/admin/` to edit entries. Migration 0002 seeds a fresh database. For Render set DJANGO_DEBUG=0 and DJANGO_SECRET_KEY to a generated secret, install requirements and collectstatic during build, then start with `python manage.py migrate && gunicorn config.wsgi`. Use persistent storage or a persistent database before editing production content. No deployment or remote repository is created automatically.

## Sources and outstanding work
- Portfolio chatbot: `~/Projects/portfolio`, including Git history and chatbot deployment notes.
- n8n: `~/Downloads/Job_Search_Agent_n8n_backup_20261006_1611.json`. The raw export is intentionally excluded.
- LangChain: `~/houston-job-agent/agent.py` and README. Private credentials are excluded.
- Ratings classifier: `~/ml/game_ratings2.py`, `game_predictions.csv`, `confusion_matrix.png`.
- Rally: `~/Projects/pickleball-league`. No player records are included.
- Google AI Studio: The Bhojwaninator. William confirmed substantial storyboarding and roughly half the video generation, mainly with Google Veo plus some Gemini. A reference contact sheet exists in `~/Documents/Bhojwaninator-Pitch/assets/source-contact.jpg`. It is not the finished clip and is not copied to the public site. Recover the final video and confirm the interview reflections before submission. Review the reconstructed first-person case reflections for accuracy.

Mountain photograph: Unsplash image `photo-1464822759023-fed622ff2c3b`. Barlow Condensed and Newsreader are distributed with their OFL licenses in `static/type/`.
