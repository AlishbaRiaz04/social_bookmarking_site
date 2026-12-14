from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.urls import reverse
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

def public_view(request):
    bookmarks=Bookmark.objects.filter(
        is_public=True
    ).order_by("-created_at")
    return render(request, "bookmarks/public_bookmark_list.html", {"bookmarks": bookmarks})




