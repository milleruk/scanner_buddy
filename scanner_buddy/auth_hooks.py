from allianceauth.services.hooks import MenuItemHook, UrlHook

from allianceauth import hooks
from . import urls


class ScannerBuddyMenuItem(MenuItemHook):
    def __init__(self):
        MenuItemHook.__init__(self, 'Scanner Buddy',
                              'fa fa-clock-o fa-fw',
                              'scanner_buddy:view',
                              navactive=['scanner_buddy:'])

    def render(self, request):
        if request.user.has_perm('scanner_buddy.basic_access'):
            return MenuItemHook.render(self, request)
        return ''

@hooks.register('menu_item_hook')
def register_menu():
    return ScannerBuddyMenuItem()


@hooks.register('url_hook')
def register_urls():
    return UrlHook(urls, 'scanner_buddy', r'^scanner_buddy/')

