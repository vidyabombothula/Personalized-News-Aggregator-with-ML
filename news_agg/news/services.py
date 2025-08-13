
import re
import requests
from django.conf import settings
from django.utils.dateparse import parse_datetime
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from .models import Article, Category
analyzer = SentimentIntensityAnalyzer()

NEWS_ENDPOINT = "https://newsapi.org/v2/top-headlines"
EVERYTHING_ENDPOINT = "https://newsapi.org/v2/everything"

STOP = set('the a an to for of and or in on with from by is are this that it its as at into over after before about via more you your'.split())

def guess_topic(title):
    words = re.findall(r"[A-Za-z]{3,}", (title or ""))
    for w in words:
        lw = w.lower()
        if lw not in STOP:
            return lw.capitalize()
    return ""

def analyze_sentiment(text):
    if not text: return ""
    s = analyzer.polarity_scores(text)
    comp = s.get('compound',0)
    return 'pos' if comp >= 0.2 else ('neg' if comp <= -0.2 else 'neu')

def upsert_articles(articles, category_hint=None):
    saved = []
    for a in articles:
        url = a.get('url')
        if not url: continue
        title = a.get('title') or ''
        description = a.get('description') or ''
        sentiment = analyze_sentiment(f"{title}. {description}")
        topic = guess_topic(title)
        defaults = dict(
            source=(a.get('source') or {}).get('name') or '',
            author=a.get('author') or '',
            title=title,
            description=description,
            urlToImage=a.get('urlToImage'),
            published_at=parse_datetime(a.get('publishedAt')) if a.get('publishedAt') else None,
            content=a.get('content') or '',
            sentiment=sentiment,
            topic=topic,
        )
        obj, _ = Article.objects.update_or_create(url=url, defaults=defaults)
        if category_hint:
            cat, _ = Category.objects.get_or_create(name=category_hint)
            if obj.category_id is None:
                obj.category = cat; obj.save(update_fields=['category'])
        saved.append(obj)
    return saved

def fetch_top_headlines(country='in', category=None, page_size=50):
    key = settings.NEWSAPI_KEY
    if not key: return []
    params = {'apiKey': key, 'pageSize': page_size, 'country': country}
    if category: params['category'] = category
    r = requests.get(NEWS_ENDPOINT, params=params, timeout=20)
    r.raise_for_status()
    data = r.json().get('articles', [])
    return upsert_articles(data, category_hint=category)

def search_everything(q, page_size=50, language='en', sortBy='publishedAt'):
    key = settings.NEWSAPI_KEY
    if not key: return []
    params = {'apiKey': key, 'q': q, 'pageSize': page_size, 'language': language, 'sortBy': sortBy}
    r = requests.get(EVERYTHING_ENDPOINT, params=params, timeout=20)
    r.raise_for_status()
    return upsert_articles(r.json().get('articles', []))
