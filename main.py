from schedule import every, repeat, run_pending
from time import sleep
from os import getenv
import tempfile

import requests
from scripts import archivebot

CONFIG_URL = getenv('ARCHIVEBOT_CONFIG_URL', None)
assert CONFIG_URL is not None, "ARCHIVEBOT_CONFIG_URL environment variable must be set!"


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

    return archivebot.main(*args)


def run_archivebot() -> None:
    json_fetch_response = requests.get(
        CONFIG_URL,
        timeout=10,
        headers={
            'User-Agent': '1F616EMO-bot automatic archive pre-fetch <root@1f616emo.xyz>'
        })
    json_fetch_response.raise_for_status()
    config = json_fetch_response.json()

    if config["enabled"] is not True:
        print("WARNING: Disabled from configuration.")
        return

    pages = config.get("pages", [])
    templates = config.get("templates", [])

    print("INFO: Got pages: ", pages)
    print("INFO: Got templates: ", templates)
    return call_archivebot(pages, templates)


@repeat(every(20).minutes)
def repeat_archivebot() -> None:
    print("INFO: Running scheduled archivebot...")
    try:
        run_archivebot()
    except Exception as e:
        print(f"ERROR: Runtime error: {e}")


# Run it immediately on startup
run_archivebot()

while True:
    run_pending()
    sleep(1)
