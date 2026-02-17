from time import time, sleep
from os import getenv
import tempfile
import signal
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


# https://stackoverflow.com/a/31464349
class GracefulKiller:
    kill_now = False

    def __init__(self):
        signal.signal(signal.SIGINT, self.exit_gracefully)
        signal.signal(signal.SIGTERM, self.exit_gracefully)

    def exit_gracefully(self, signum, frame):
        self.kill_now = True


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


def main_loop(killer):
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
        call_archivebot(pages, templates)

    now = int(time())
    repeat_interval = config["repeat_interval"]
    repeat_offset = config["repeat_offset"]
    next_time = now + repeat_interval - \
        ((now - repeat_offset) % repeat_interval)
    pywikibot.info(f"Waiting for {next_time - now} seconds before next run...")

    while not killer.kill_now and time() < next_time:
        sleep(1)


if __name__ == "__main__":
    killer = GracefulKiller()
    while not killer.kill_now:
        pywikibot.info("Entering loop...")
        main_loop(killer)
