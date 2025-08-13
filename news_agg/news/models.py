
from django.db import models
from django.contrib.auth.models import User

class Category(models.Model):
    name = models.CharField(max_length=50, unique=True)
    def __str__(self): return self.name

class Article(models.Model):
    source = models.CharField(max_length=100, blank=True)
    author = models.CharField(max_length=100, blank=True)
    title = models.CharField(max_length=500)
    description = models.TextField(blank=True)
    url = models.URLField(unique=True)
    urlToImage = models.URLField(blank=True, null=True)
    published_at = models.DateTimeField(null=True, blank=True)
    content = models.TextField(blank=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True)
    sentiment = models.CharField(max_length=8, blank=True)  # pos|neu|neg
    topic = models.CharField(max_length=80, blank=True)     # simple derived topic/keyword
    fetched_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.title[:80]

class Click(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    article = models.ForeignKey(Article, on_delete=models.CASCADE)
    clicked_at = models.DateTimeField(auto_now_add=True)

class Bookmark(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    article = models.ForeignKey(Article, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        unique_together = ('user','article')

class UserPreference(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    categories = models.ManyToManyField(Category, blank=True)
    keywords = models.TextField(blank=True, help_text='Comma separated keywords')
    def __str__(self): return f"Prefs({self.user.username})"
