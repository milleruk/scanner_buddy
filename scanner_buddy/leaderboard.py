from collections import defaultdict, OrderedDict
import logging

from allianceauth.eveonline.models import EveCharacter
from allianceauth.authentication.models import CharacterOwnership, UserProfile

logger = logging.getLogger(__name__)


def calculate_leaderboard(bookmarks):
    """
    Given a list of Bookmark objects, calculates the leaderboard based on unique days scanned by individuals
    """
    days = defaultdict(set)
    probed = defaultdict(int)

    # Record all the unique days and total probes per char
    for bookmark in bookmarks:
        day = bookmark.timestamp.day
        month = bookmark.timestamp.month

        character = get_main(bookmark.character)
        if not character:
            # This could get spammy?
            # logger.debug("{} has no registered main".format(bookmark.character))
            continue

        if (day, month) not in days[character]:
            days[character].add((day, month))
        probed[character] += 1

    # Create an ordered dict representing the leaderboard
    return OrderedDict(
        (k, {'days': len(v), 'probed': probed[k]})
        for k, v in sorted(days.items(), key=lambda x: (-len(x[1]), -probed[x[0]]))
    )


def get_main(character_name):
    """ Finds the main of a character name """
    character = get_object_or_None(EveCharacter, character_name=character_name)
    if not character:
        return None

    char_ownership = get_object_or_None(CharacterOwnership, character_id=character.id)
    if not char_ownership:
        logger.error("{} has no record in CharacterOwnership.".format(character))
        return None

    user_profile = get_object_or_None(UserProfile, user_id=char_ownership.user_id)
    if not user_profile:
        logger.error("{} has no record in UserProfile".format(char_ownership))
        return None

    main_char = EveCharacter.objects.get(id=user_profile.main_character_id)
    return main_char


def get_object_or_None(cls, *args, **kwargs):
    """
    Uses get() to return an object or None if the object does not exist.

    klass may be a Model, Manager, or QuerySet object. All other passed
    arguments and keyword arguments are used in the get() query.

    Note: Like with get(), a MultipleObjectsReturned will be raised if
    more than one object is found.

    Stolen from https://stackoverflow.com/a/4722983/5072675
    """
    try:
        return cls.objects.get(*args, **kwargs)
    except cls.DoesNotExist:
        return None
