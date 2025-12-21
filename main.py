from schedule import every, repeat, run_pending
from time import sleep
from os import getenv
import tempfile
from contextlib import contextmanager

import requests
import pywikibot
from scripts import archivebot

CONFIG_URL = getenv('ARCHIVEBOT_CONFIG_URL', None)
assert CONFIG_URL is not None, "ARCHIVEBOT_CONFIG_URL environment variable must be set!"


@contextmanager
def empty_sites():
    """Empty pywikibot._sites and pywikibot._url_cache cache on entry point. From pywikibot/tests/utils.py"""
    pywikibot._sites = {}
    pywikibot._url_cache = {}
    yield


def call_archivebot(pages: list[str], templates: list[str]) -> None:
    args = []

    temp_file = None
    if len(pages) > 0:
        temp_file = tempfile.NamedTemporaryFile(mode='w')
        for page in pages:
            temp_file.write(f"{page}\n")
        temp_file.flush()

        args.append('-file:' + temp_file.name)

    args.extend(templates)

    try:
        archivebot.main(*args)
    finally:
        if temp_file is not None:
            temp_file.close()


def run_archivebot() -> None:
    json_fetch_response = requests.get(
        CONFIG_URL,
        timeout=10,
        headers={
            'User-Agent': '1F616EMO-bot automatic archive pre-fetch <root@1f616emo.xyz>'
        })
    json_fetch_response.raise_for_status()
    config = json_fetch_response.json()

    if config["enable"] is not True:
        pywikibot.warning("Disabled from configuration.")
        return

    pages = config.get("pages", [])
    templates = config.get("templates", [])

    pywikibot.info("Got pages: " + str(pages))
    pywikibot.info("Got templates: " + str(templates))
    with empty_sites():
        return call_archivebot(pages, templates)


@repeat(every(20).minutes)
def repeat_archivebot() -> None:
    pywikibot.info("Running scheduled archivebot...")
    try:
        run_archivebot()
    except Exception:
        pywikibot.exception()
    pywikibot.info("Scheduled run END")


# Run it immediately on startup
pywikibot.info("Running archivebot for the first time...")
try:
    run_archivebot()
except Exception:
    pywikibot.exception()
pywikibot.info("First run END")

while True:
    run_pending()
    sleep(1)
