from urllib.parse import urlsplit

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Count, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import BookmarkForm, ImportBookmarksForm, SearchForm
from .models import Bookmark, Profile, Tag
from .utils import normalize_url, parse_bookmarks_html


# Create your views here.
@login_required
def create_bookmark(request):
    if request.method == "POST":
        form=BookmarkForm(request.POST, user=request.user)

        if form.is_valid():
            try:
                with transaction.atomic():
                    bookmark=form.save(commit=False)
                    bookmark.user=request.user
                    bookmark.save()
                    form.save_m2m()
            except IntegrityError as error:
                if is_duplicate_bookmark_error(error):
                    form.add_error(
                        "url",
                        "You have already bookmarked this URL."
                    )
                else:
                    raise
            else:
                return redirect("bookmark_list")
    else:
        form=BookmarkForm(user=request.user)

    return render(request, "bookmarks/create_bookmark.html", {"form": form})

def is_duplicate_bookmark_error(exception):
    cause=exception.__cause__
    if cause is None:
        return False
    diagnostic = getattr(cause, "diag", None)
    constraint_name= getattr(diagnostic, "constraint_name", None)

    return constraint_name == "unique_bookmark_per_user"


@login_required
def bookmark_list(request):
    bookmarks=Bookmark.objects.filter(
        user=request.user
    ).prefetch_related("tags").order_by("-created_at")
    paginator=Paginator(bookmarks, 10)
    page_number=request.GET.get("page")
    page_obj=paginator.get_page(page_number)

    return render(
        request,
        "bookmarks/bookmark_list.html",
        {"page_obj": page_obj, "bookmarks": page_obj}
    )

@login_required
def edit_bookmark(request, pk):
    bookmark=get_object_or_404(Bookmark, pk=pk, user=request.user)
    if request.method == "POST":
        form=BookmarkForm(request.POST, instance=bookmark, user=request.user)

        if form.is_valid():
            form.save()
            return redirect("bookmark_list")

    else:
        form=BookmarkForm(instance=bookmark, user=request.user)

    return render(request, "bookmarks/edit_bookmark.html", {"form": form})

@login_required
def delete_bookmark(request, pk):
    bookmark=get_object_or_404(
        Bookmark,
        pk=pk,
        user=request.user
    )
    if request.method=="POST":
        bookmark.delete()
        return redirect("bookmark_list")

    return render(
        request,
        "bookmarks/delete_bookmark.html",
        {"bookmark": bookmark}
    )

@login_required
@require_POST
def toggle_visibility(request, pk):
    bookmark=get_object_or_404(Bookmark, pk=pk, user=request.user)
    bookmark.is_public=not bookmark.is_public
    bookmark.save(update_fields=["is_public", "updated_at"])

    if request.headers.get("HX-Request") == "true":
        return render(
            request,
            "bookmarks/partials/visibility_toggle.html",
            {"bookmark": bookmark},
        )
    return redirect("bookmark_list")

def bookmark_detail(request, pk):
    visible = Q(is_public=True)
    if request.user.is_authenticated:
        visible |= Q(user=request.user)

    bookmark = get_object_or_404(
        Bookmark.objects.select_related('user').prefetch_related('tags'),
        visible,
        pk=pk,
    )
    is_owner = request.user.is_authenticated and bookmark.user_id == request.user.id
    author_profile = None

    if request.user.is_authenticated and not is_owner:
        author_profile, _ = Profile.objects.get_or_create(user=bookmark.user)
        my_profile, _ = Profile.objects.get_or_create(user=request.user)
        author_profile.is_following = my_profile.following.filter(
            pk=author_profile.pk
        ).exists()

    return render(
        request,
        'bookmarks/bookmark_detail.html',
        {'bookmark': bookmark, 'is_owner': is_owner, 'author_profile': author_profile},
    )

def public_view(request):
    bookmarks=Bookmark.objects.filter(
        is_public=True
    ).select_related("user").prefetch_related("tags").order_by("-created_at")

    paginator=Paginator(bookmarks, 10)
    page_number=request.GET.get("page")
    page_obj=paginator.get_page(page_number)

    return render(
        request,
        "bookmarks/public_bookmark_list.html",
        {"page_obj": page_obj, "bookmarks": page_obj}
    )

def search_bookmarks(request):
    form = SearchForm(request.GET or None)
    results = Bookmark.objects.none()
    search_query = ""

    if form.is_valid():
        search_query = form.cleaned_data["query"]

        visible = Q(is_public=True)
        if request.user.is_authenticated:
            visible |= Q(user=request.user)

        results = Bookmark.objects.filter(visible)

        for term in search_query.split()[:8]:
            results = results.filter(
                Q(title__icontains=term)
                | Q(description__icontains=term)
                | Q(url__icontains=term)
                | Q(tags__name__icontains=term)
            )

        results = (
            results.select_related("user")
            .prefetch_related("tags")
            .distinct()
            .order_by("-created_at", "-pk")
        )

    paginator = Paginator(results, 10)
    page_obj = paginator.get_page(request.GET.get("page"))

    return render(
        request,
        "bookmarks/search_results.html",
        {"page_obj": page_obj, "form": form, "search_query": search_query},
    )

@login_required
@require_POST
def follow_user(request, profile_id):
    target_profile=get_object_or_404(Profile, pk=profile_id)
    current_profile=Profile.objects.get_or_create(user=request.user)[0]

    if current_profile!=target_profile:
         current_profile.following.add(target_profile)
    target_profile.is_following = current_profile != target_profile

    if request.headers.get("HX-Request")=="true":
        return render(
            request,
            "bookmarks/partials/follow_button.html",
            {"profile": target_profile}
        )

    return redirect("public_bookmarks")

@login_required
@require_POST
def unfollow_user(request, profile_id):
    target_profile=get_object_or_404(Profile, pk=profile_id)
    current_profile=Profile.objects.get_or_create(user=request.user)[0]

    current_profile.following.remove(target_profile)
    target_profile.is_following = False

    if request.headers.get("HX-Request") == "true":

        return render(
            request,
            "bookmarks/partials/follow_button.html",
            {"profile": target_profile}
        )

    return redirect("public_bookmarks")

@login_required
def discover_users(request):
    current_profile, _ = Profile.objects.get_or_create(
        user=request.user
    )

    profiles = (
        Profile.objects.exclude(user=request.user)
        .select_related("user")
        .annotate(
            public_bookmark_count=Count(
                "user__bookmarks",
                filter=Q(user__bookmarks__is_public=True),
            )
        )
        .order_by("user__username")
    )

    paginator=Paginator(profiles, 10)
    page_obj=paginator.get_page(request.GET.get("page"))

    following_ids = set(current_profile.following.values_list("id", flat=True))
    for profile in page_obj:
        profile.is_following = profile.id in following_ids

    return render(
        request,
        "bookmarks/discover_users.html",
        {"page_obj": page_obj}
    )

@login_required
def shared_feed(request):
    current_profile, _ =Profile.objects.get_or_create(user=request.user)
    following_profiles=current_profile.following.all()

    bookmarks=Bookmark.objects.filter(
        user__profile__in=following_profiles,
        is_public=True,
    ).select_related("user").prefetch_related("tags").order_by("-created_at", "-pk")

    paginator=Paginator(bookmarks, 10)
    page_number=request.GET.get("page")
    page_obj=paginator.get_page(page_number)

    return render(
        request,
        "bookmarks/shared_feed.html",
        {"page_obj": page_obj, "bookmarks": page_obj}
    )

def register(request):
    if request.user.is_authenticated:
        return redirect("bookmark_list")

    if request.method=="POST":
        form=UserCreationForm(request.POST)
        if form.is_valid():
            user=form.save()
            login(request, user)
            return redirect('bookmark_list')

    else:
        form=UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def import_bookmarks(request):
    if request.method == "POST":
        form = ImportBookmarksForm(request.POST, request.FILES)
        if form.is_valid():
            html_content = form.cleaned_data["html_file"].read().decode(
                "utf-8", errors="replace"
            )

            existing_urls = {
                normalize_url(u)
                for u in Bookmark.objects.filter(
                    user=request.user
                ).values_list("url", flat=True)
            }

            to_create = []
            skipped_count = 0

            parsed_bookmarks = parse_bookmarks_html(html_content)
            if not parsed_bookmarks:
                messages.warning(
                    request,
                    "No bookmarks were found in the uploaded HTML file."
                )
                return redirect("bookmark_list")

            for item in parsed_bookmarks:
                url = item["url"]
                parsed_url = urlsplit(url)

                if (
                    parsed_url.scheme not in ("http", "https")
                    or not parsed_url.netloc
                    or len(url) > 400
                    or url in existing_urls
                ):
                    skipped_count += 1
                    continue

                existing_urls.add(url)
                to_create.append(item)

            with transaction.atomic():
                created = Bookmark.objects.bulk_create([
                    Bookmark(
                        user=request.user,
                        title=item["title"][:200],
                        url=item["url"],
                        description=item["description"],
                        is_public=item["is_public"],
                    )
                    for item in to_create
                ])

                tags_by_name = {}
                for item in to_create:
                    for name in item["tags"]:
                        if name not in tags_by_name:
                            tags_by_name[name], _ = Tag.objects.get_or_create(
                                name__iexact=name, defaults={"name": name}
                            )

                Through = Bookmark.tags.through
                Through.objects.bulk_create(
                    [
                        Through(bookmark_id=bm.pk, tag_id=tags_by_name[name].pk)
                        for bm, item in zip(created, to_create)
                        for name in item["tags"]
                    ],
                    ignore_conflicts=True,
                )

            if created:
                messages.success(
                    request,
                    f"Imported {len(created)} bookmarks. "
                    f"Skipped {skipped_count} invalid or duplicate links."
                )
            else:
                messages.warning(
                    request,
                    f"No new bookmarks were imported. "
                    f"Skipped {skipped_count} invalid or duplicate links."
                )

            return redirect("bookmark_list")
    else:
        form = ImportBookmarksForm()

    return render(request, "bookmarks/import_bookmarks.html", {"form": form})

def tag_bookmarks(request, name):
    tag = get_object_or_404(Tag, name__iexact=name)

    visible = Q(is_public=True)
    if request.user.is_authenticated:
        visible |= Q(user=request.user)

    bookmarks = (
        Bookmark.objects.filter(visible, tags=tag)
        .select_related('user')
        .prefetch_related('tags')
        .order_by('-created_at', '-pk')
    )
    if not bookmarks.exists():
        raise Http404("Tag not found")

    page_obj = Paginator(bookmarks, 10).get_page(request.GET.get('page'))

    return render(request, 'bookmarks/tag_bookmarks.html', {'tag': tag, 'page_obj': page_obj})






