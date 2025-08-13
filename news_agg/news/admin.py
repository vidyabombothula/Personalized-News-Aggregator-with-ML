
from django.contrib import admin
from .models import Article, Category, Click, UserPreference, Bookmark
@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    list_display = ('title','source','published_at','category','sentiment','topic')
    search_fields = ('title','description','source','topic','sentiment')
    list_filter = ('category','sentiment','source')
admin.site.register(Category)
admin.site.register(Click)
admin.site.register(UserPreference)
admin.site.register(Bookmark)
