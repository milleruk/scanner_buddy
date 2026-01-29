from datetime import datetime
from collections import defaultdict, OrderedDict
import logging

from django.contrib import messages
from django.shortcuts import get_object_or_404
from django.shortcuts import render, redirect
from django.views import View
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView, DeleteView
from django.contrib.auth.mixins import LoginRequiredMixin, PermissionRequiredMixin, AccessMixin
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from scanner_buddy.bookmark_tool import parse_probes, parse_bookmarks, _find_diff
from scanner_buddy.models import Bookmark, HallOfFame
from scanner_buddy.leaderboard import calculate_leaderboard

logger = logging.getLogger(__name__)


class BaseBuddyView(LoginRequiredMixin, PermissionRequiredMixin, AccessMixin, View):

    def handle_no_permission(self):
        # If the user doesn't have permission, just go back to dashboard
        return redirect('/dashboard')


class BuddyView(BaseBuddyView):
    template_name = 'scanner_buddy/index.html'
    permission_required = 'scanner_buddy.basic_access'

    def get(self, request):
        logger.debug("scanner_view called by user {}".format(request.user))

        return render(request, self.template_name, )


class BuddyViewResults(BaseBuddyView):
    template_name = 'scanner_buddy/results.html'
    permission_required = 'scanner_buddy.basic_access'

    def post(self, request):

        logger.debug("scanner_view_find_diff called by user {}".format(request.user))

        # Get the POST data and parse it
        post_data = request.POST
        bookmarks = parse_bookmarks(post_data.get('bookmark_list', '').split('\n'))
        probes = parse_probes(post_data.get('probe_list', '').split('\n'))

        # Find the difference in the lists
        present, gone, unscanned = _find_diff(bookmarks, probes)

        # Set the context and render results page
        context = {
            'gone': gone,
            'unscanned': sorted(unscanned)
        }

        return render(request, self.template_name, context)

    def get(self, request):
        # No Scan so fuck off back to menu
        return redirect('scanner_buddy:view')


class BuddyViewLeaderboard(BaseBuddyView):
    template_name = 'scanner_buddy/leaderboard.html'
    permission_required = 'scanner_buddy.basic_access'

    def get(self, request):
        logger.debug("scanner_viewleaderboard called by user {}".format(request.user))
        context = {
            'current_month_leaderboard': self.get_current_month_leaderboard(),
            'hall_of_fame': self.get_hall_of_fame(),
        }
        return render(request, self.template_name, context)

    def get_current_month_leaderboard(self):
        """ Retrieves the leaderboard for the current month """

        # TODO may want to look into caching this, could become expensive?

        # Get a date object corresponding to the start of the month
        start_of_month = datetime.today().replace(day=1, hour=0, minute=0, second=0, microsecond=0)

        bookmarks = Bookmark.objects.filter(timestamp__gte=start_of_month, system='Thera')

        return calculate_leaderboard(bookmarks)

    def get_hall_of_fame(self):
        rv = OrderedDict()
        for ranking in HallOfFame.objects.all().order_by('-days', '-probed'):
            rv[ranking.main_character] = {
                'days': ranking.days,
                'probed': ranking.probed,
            }
        return rv
