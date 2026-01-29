from celery import shared_task
import logging

from scanner_buddy.models import Bookmark, HallOfFame
from scanner_buddy.leaderboard import calculate_leaderboard


logger = logging.getLogger(__name__)


@shared_task
def calculate_hall_of_fame():
    logger.info("Running hall of fame leaderboard calculation")
    bookmarks = Bookmark.objects.all()
    logger.info("Parsing {} bookmarks".format(len(bookmarks)))

    hall_of_fame = calculate_leaderboard(bookmarks)
    for character, details in hall_of_fame.items():
        HallOfFame.objects.update_or_create(
            main_character=character,
            defaults={
              'days':details['days'],
              'probed':details['probed']
            }
        )