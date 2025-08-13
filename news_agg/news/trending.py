
from datetime import timedelta
from django.utils import timezone
from django.db.models import Count
from .models import Article

def trending_topics(limit=10, hours=24):
    since = timezone.now() - timedelta(hours=hours)
    qs = Article.objects.filter(published_at__gte=since).exclude(topic="")
    return (qs.values('topic')
              .annotate(c=Count('id'))
              .order_by('-c')[:limit])
