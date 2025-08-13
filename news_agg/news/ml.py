
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel

def recommend_for_user(articles, clicked_articles, top_k=50):
    if not articles: return []
    df = pd.DataFrame([{'id':a.id, 'text':f"{a.title} {a.description or ''}"} for a in articles])
    vectorizer = TfidfVectorizer(stop_words='english', max_features=6000)
    tfidf = vectorizer.fit_transform(df['text'])
    if not clicked_articles:
        return [a.id for a in articles][:top_k]
    clicked_df = pd.DataFrame([{'id':a.id, 'text':f"{a.title} {a.description or ''}"} for a in clicked_articles])
    clicked_tfidf = vectorizer.transform(clicked_df['text'])
    sim = linear_kernel(clicked_tfidf, tfidf).mean(axis=0).A1
    df['score'] = sim
    rec_ids = df.sort_values('score', ascending=False)['id'].tolist()
    return rec_ids[:top_k]
