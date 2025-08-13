
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import Paginator
from django.http import HttpResponseRedirect, JsonResponse
from django.db.models import Q
from .models import Article, Category, Click, UserPreference, Bookmark
from .services import fetch_top_headlines, search_everything
from .ml import recommend_for_user
from .forms import PreferenceForm
from .trending import trending_topics

def _apply_search_filter(qs, request):
    q = request.GET.get('q') or ''
    cat = request.GET.get('category') or ''
    sent = request.GET.get('sentiment') or ''
    src = request.GET.get('source') or ''
    if q: qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q))
    if cat: qs = qs.filter(category__name__iexact=cat)
    if sent: qs = qs.filter(sentiment=sent)
    if src: qs = qs.filter(source__iexact=src)
    return qs

def home(request):
    # ensure cache has something if NEWSAPI available
    if Article.objects.count() < 40:
        for cat in ['technology','business','sports','science','entertainment','health']:
            try: fetch_top_headlines(country='in', category=cat, page_size=20)
            except Exception: pass

    qs = Article.objects.order_by('-published_at','-fetched_at')
    qs = _apply_search_filter(qs, request)

    articles = list(qs[:300])
    if request.user.is_authenticated:
        clicks = Click.objects.filter(user=request.user).select_related('article').order_by('-clicked_at')[:60]
        clicked_articles = [c.article for c in clicks]
        ordered_ids = recommend_for_user(articles, clicked_articles, top_k=100)
        id_to_article = {a.id:a for a in articles}
        articles = [id_to_article[i] for i in ordered_ids if i in id_to_article]

        # Boost by preferences
        prefs, _ = UserPreference.objects.get_or_create(user=request.user)
        kw = [k.strip().lower() for k in (prefs.keywords or '').split(',') if k.strip()]
        if prefs.categories.exists() or kw:
            boosted, normal = [], []
            for a in articles:
                score = 0
                if a.category_id and prefs.categories.filter(id=a.category_id).exists(): score += 1
                text = f"{a.title} {a.description or ''}".lower()
                if any(k in text for k in kw): score += 1
                (boosted if score>0 else normal).append(a)
            articles = boosted + normal

    # pagination + infinite scroll
    page = int(request.GET.get('page', '1'))
    paginator = Paginator(articles, 12)
    page_obj = paginator.get_page(page)
    ctx = {
        'articles': page_obj.object_list,
        'page': page,
        'has_next': page_obj.has_next(),
        'next_page': page+1 if page_obj.has_next() else None,
        'categories': Category.objects.all(),
        'trending': trending_topics(),
    }
    if request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.GET.get('ajax'):
        return render(request, 'news/_cards.html', ctx)
    return render(request, 'news/home.html', ctx)

@login_required
def preferences(request):
    prefs, _ = UserPreference.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = PreferenceForm(request.POST, instance=prefs)
        if form.is_valid():
            form.save(); return redirect('home')
    else:
        form = PreferenceForm(instance=prefs)
    return render(request, 'news/preferences.html', {'form': form})

def track_click(request, pk):
    article = get_object_or_404(Article, pk=pk)
    if request.user.is_authenticated:
        Click.objects.get_or_create(user=request.user, article=article)
    return HttpResponseRedirect(article.url)

@login_required
def bookmark_toggle(request, pk):
    article = get_object_or_404(Article, pk=pk)
    bm, created = Bookmark.objects.get_or_create(user=request.user, article=article)
    if not created:
        bm.delete()
    return redirect('home')

@login_required
def bookmarks(request):
    bms = Bookmark.objects.filter(user=request.user).select_related('article').order_by('-created_at')
    articles = [b.article for b in bms]
    return render(request, 'news/bookmarks.html', {'articles': articles})

def signup(request):
    if request.user.is_authenticated: return redirect('home')
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save(); login(request, user); return redirect('home')
    else:
        form = UserCreationForm()
    return render(request, 'news/signup.html', {'form': form})
