
# Personalized News Aggregator with ML (Django + NewsAPI + Pandas)

Features:
- Aggregates news (NewsAPI) and caches in DB
- Personalized ranking using TF‑IDF (scikit‑learn) + click history + preference boosts
- Search & filters (query, category, source, sentiment)
- Sentiment analysis (VADER) and simple topic tags
- Trending topics (last 24h)
- Bookmarks (save/read later)
- Infinite scroll (AJAX) + responsive UI
- SQLite by default; admin to inspect data

## Quickstart (Windows-friendly)

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt

copy .env.example .env
# Put your NewsAPI key in .env (optional for UI; required to fetch live articles)

python news_agg/manage.py migrate
python news_agg/manage.py createsuperuser

# fetch some news (optional; requires NEWSAPI_KEY)
python news_agg/manage.py fetch_news --country in

python news_agg/manage.py runserver 8001
```

Open http://127.0.0.1:8001/

## Environment (.env)
```env
DEBUG=1
SECRET_KEY=dev-secret-key
ALLOWED_HOSTS=127.0.0.1,localhost
NEWSAPI_KEY=
```

## Notes
- Without NEWSAPI_KEY, app runs but feed will be empty until you add a key or run the command after adding it.
- Search is SQLite-friendly (icontains). You can switch to Postgres + full-text later.
