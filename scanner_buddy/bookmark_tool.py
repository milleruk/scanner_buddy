from collections import defaultdict
import base64
import re
from datetime import datetime
from scanner_buddy.models import Bookmark

unparsed_books = []

# The regex for cleaning bookmarks and retrieving timestamps
RE_CLEAN_OUTPUT = re.compile(r"Coordinate[\s\t]+[A-Za-z0-9\-\t\s]+(?:20[12][0-9](?:\.[0-9]{2}){2}[\s\t]+[0-2][0-9]\:[0-5][0-9]\s)+-?")
RE_TIMESTAMP = re.compile(r"20[12][0-9](?:\.[0-9]{2}){2}[\s\t]+[0-2][0-9]\:[0-5][0-9]")
TIMESTAMP_FORMAT = "%Y.%m.%d %H:%M %Z"


def parse_bookmarks(bookmark_list):
    """ Parses a list of text that is copied from the V0lta Bookmarks folder """
    book_dict = {}
    for bookmark in bookmark_list:
        bookmark_split = bookmark.split()
        bookmark = ' '.join(bookmark_split)
        if len(bookmark_split) == 0:
            continue

        sig = bookmark_split[0].upper()
        if '-' in sig:
            sig = sig.split('-')[0]

        if len(sig) != 3:
            unparsed_books.append(bookmark)
            continue

        clean_bm = RE_CLEAN_OUTPUT.sub(' | ', bookmark)

        if clean_bm == bookmark:
            unparsed_books.append(bookmark)
            continue

        author = clean_bm.rsplit(' | ', 1)[1].strip()
        timestamp = RE_TIMESTAMP.search(bookmark).group(0) + ' GMT'
        timestamp = datetime.strptime(timestamp, TIMESTAMP_FORMAT)
        system = re.compile('Coordinate\s+[0-9A-Za-z]+\s').split(bookmark)[1].strip().split(' ', 1)[0]

        book_dict[sig] = clean_bm
        # TODO need to update this to django-ness
        create_bm_object(sig, system, author, timestamp, bookmark)
    return book_dict


def generate_id(sig, character, timestamp, system):
    return base64.b64encode('{}:{}:{}:{}'.format(sig, character, timestamp, system).encode()).decode()



def create_bm_object(sig, system, character, timestamp, bookmark):
    b_id = generate_id(sig, character, timestamp, system)
    bm = Bookmark(
            id=b_id,
            system=system,
            character=character,
            timestamp=timestamp,
            bookmark=bookmark
        )
    bm.save()


def parse_probes(probe_list):
    """ Parses a list of text that is copied from the Eve Probe Scanner list """
    probe_dict = {}
    for probe in probe_list:
        probe_split = probe.split()
        if len(probe_split) < 3 or probe_split[2] == 'Anomaly':
            continue

        sig = probe_split[0].split('-')[0].upper()
        if len(sig) != 3:
            # TODO this should raise an error probably...
            continue

        probe_dict[sig] = probe
    return probe_dict


def _find_diff(book_dict, probe_dict):
    present_books = []
    unscanned_probes = []
    gone_books = []

    # Check for bookmarks that no longer have a probe listing
    for sig, bookmark in book_dict.items():
        if sig in probe_dict:
            present_books.append(bookmark)
        else:
            gone_books.append(bookmark)

    # Check for probes that don't have a bookmark
    for sig, probe in probe_dict.items():
        if sig not in book_dict:
            unscanned_probes.append(sig)

    return present_books, gone_books, unscanned_probes

