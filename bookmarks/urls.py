from django.urls import path
from . import views
from .views import discover_users, toggle_visibility

urlpatterns=[
    path("create/", views.create_bookmark, name="create_bookmark"),
    path("", views.bookmark_list, name="bookmark_list"),
    path("edit/<int:pk>/", views.edit_bookmark, name="edit_bookmark" ),
    path("delete/<int:pk>/", views.delete_bookmark, name="delete_bookmark"),
    path("public/", views.public_view, name="public_bookmarks"),
    path("bookmark/<int:pk>/", views.bookmark_detail, name="bookmark_detail"),
    path("search/", views.search_bookmarks, name="search_bookmarks"),
    path("follow/<int:profile_id>/", views.follow_user, name="follow_user"),
    path("unfollow/<int:profile_id>/", views.unfollow_user, name="unfollow_user"),
    path("users/", views.discover_users, name="discover_users"),
    path("feed/", views.shared_feed, name="shared_feed"),
    path("register/", views.register, name="register"),
    path("import/", views.import_bookmarks, name="import_bookmarks"),
    path("toggle-visibility/<int:pk>/", views.toggle_visibility, name="toggle_visibility"),
    path('tag/<path:name>/', views.tag_bookmarks, name='tag_bookmarks'),
]



