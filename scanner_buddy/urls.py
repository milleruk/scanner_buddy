from django.urls import re_path
from . import views


app_name = 'scanner_buddy'



urlpatterns = [
    re_path(r'^$', views.BuddyView.as_view(), name='view'),
    re_path(r'^leaderboard', views.BuddyViewLeaderboard.as_view(), name='leaderboard'),
    re_path(r'^find-diff', views.BuddyViewResults.as_view(), name='diff'),
]
