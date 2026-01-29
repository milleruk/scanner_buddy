# Scanner Buddy plugin app for Alliance Auth

This is writen for a specific reason for a specific group dont excpet things to not change wildly or disapear completely without warning

![License](https://img.shields.io/badge/license-MIT-green) ![python](https://img.shields.io/badge/python-3.5-informational) ![django](https://img.shields.io/badge/django-2.2-informational)

## Features

- Parse scan signature from probes list and map against Corp Bookmarks

- Will show what sigs are needed to be probed down

- Will show leaderboard of stats for probing down sigs



## How to use it

To use this example as basis for your own development just fork this repo and then clone it on your dev machine.

You then should rename the app and then you can install it into your AA dev installation.

## Screenshots
### Main Page

![Here](https://i.imgur.com/0N5l9H4.png)

### Results Page

![Here](https://i.imgur.com/B5K75yt.png)

### Leaderboard Page

Work in progress




## Installing into AA

### 1. Install app

Install into AA virtual environment with PIP install from this repo:

```bash
pip install git+https://git.haresign.net/V0LTA/allianceauth-scanner-buddy
```

### 2. Configure AA settings

Configure your AA settings (`local.py`) as follows:

- Add `'scanner_buddy'` to `INSTALLED_APPS`


### 3. Finalize installation into AA

Run migrations & copy static files

```bash
python manage.py migrate
python manage.py collectstatic
```

Restart your supervisor services for AA

### 4. Setup permissions

Now you can access Alliance Auth and setup permissions for your users. See section **Permissions** below for details.

## Settings

Here is a list of available settings for this app. They can be configured by adding them to your AA settings file (`local.py`). If they are not set the defaults are used.

## Permissions

This is an overview of all permissions used by this app:

Name | Purpose | Code
-- | -- | --
Can access app | Basic Access to Plugin |  `auth.scanbuddy_view`

## Setup Hall Of Fame Task

The Hall of Fame leaderboard is likely an expensive task, and should be run periodically as a background task. In order to accomplish this you should setup a task in the scheduler. To do this, add this to the `CELERYBEAT_SCHEDULE` variable in `/home/allianceserver/myauth/myauth/settings/base.py`:

```py
    'hall_of_fame_leaderboard': {
        'task': 'scanner_buddy.tasks.calculate_hall_of_fame',
        'schedule': 21600,
    },
```
This will run the task every 6 hours from start of the server.

Note: you could also use celery.crontab
