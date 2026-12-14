from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .forms import BookmarkForm
from .models import Bookmark

# Create your views here.
@login_required
def create_bookmark(request):
    if request.method == "POST":
        form=BookmarkForm(request.POST, user=request.user)

        if form.is_valid():
            bookmark=form.save(commit=False)
            bookmark.user=request.user
            bookmark.save()
            form.save_m2m()
            return redirect("bookmark_list")
    else:
        form=BookmarkForm(user=request.user)

    return render(request, "bookmarks/create_bookmark.html", {"form": form})

@login_required
def bookmark_list(request):
    bookmarks=Bookmark.objects.filter(
        user=request.user
    ).order_by("-created_at")

    return render(request, "bookmarks/bookmark_list.html", {"bookmarks": bookmarks})


