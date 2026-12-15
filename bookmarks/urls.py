from django.urls import path
from . import views

urlpatterns=[
    path("create/", views.create_bookmark, name="create_bookmark"),
    path("", views.bookmark_list, name="bookmark_list"),
    path("edit/<int:pk>/", views.edit_bookmark, name="edit_bookmark" ),
    path("delete/<int:pk>/", views.delete_bookmark, name="delete_bookmark"),
    path("public/", views.public_view, name="public_bookmarks"),
    path("bookmark/<int:pk>/", views.bookmark_detail, name="bookmark_detail"),
    path("search/", views.search_bookmarks, name="search_bookmarks"),
]
