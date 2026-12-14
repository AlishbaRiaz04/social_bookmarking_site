from django.urls import path
from . import views

urlpatterns=[
    path("create/", views.create_bookmark, name="create_bookmark"),
    path("", views.bookmark_list, name="bookmark_list"),
]