FROM python:3.14-alpine

COPY requirements.txt /tmp/requirements.txt
RUN apk add --no-cache --virtual .build-deps gcc libffi-dev musl-dev git && \
    pip install --no-cache-dir -r /tmp/requirements.txt && \
    rm /tmp/requirements.txt && \
    git clone --recurse-submodules --branch stable https://gerrit.wikimedia.org/r/pywikibot/core.git /pywikibot && \
    pip install --no-cache-dir -r /pywikibot/requirements.txt && \
    apk del .build-deps gcc libffi-dev musl-dev git

RUN mkdir /app/
COPY main.py /app/main.py
COPY entrypoint.sh /entrypoint.sh
COPY LICENSE /app/LICENSE
ENTRYPOINT ["/bin/sh", "/entrypoint.sh"]
