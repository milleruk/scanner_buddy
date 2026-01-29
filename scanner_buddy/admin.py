import csv
from django.http import HttpResponse
from django.contrib import admin
from .models import Bookmark
from .leaderboard import calculate_leaderboard


class ExportCsvMixin:
    
    # From: https://books.agiliq.com/projects/django-admin-cookbook/en/latest/export.html
    def export_as_csv(self, request, queryset):

        meta = self.model._meta

        leaderboard = calculate_leaderboard(queryset)

        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename={}.csv'.format(meta)
        writer = csv.writer(response)

        writer.writerow(['character', 'days', 'probed'])
        for character, details in leaderboard.items():
            row = writer.writerow([character, details['days'], details['probed']])

        return response

    export_as_csv.short_description = "Export Leaderboard"


@admin.register(Bookmark)
class LeaderboardAdmin(admin.ModelAdmin, ExportCsvMixin):
    date_hierarchy = 'timestamp'
    list_display = ('timestamp', 'character', 'system', 'bookmark')
    actions = ["export_as_csv"]
