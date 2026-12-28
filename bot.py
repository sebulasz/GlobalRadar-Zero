import os, json, hashlib, re, html
import urllib.request
import urllib.parse
import urllib.error
import xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime, timezone

STATE = Path('state.json')

def clean(s):
    return ' '.join(html.unescape(
        re.sub(r'<[^>]+>', ' ', s or '')
    ).split())

def fetch(url):
    req = urllib.request.Request(
        url, headers={'User-Agent': 'GlobalRadarZero/1.0'}
    )
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read(5000000)

def telegram(token, method, params):
    data = urllib.parse.urlencode(params).encode()
    url = 'https://api.telegram.org/bot' + token + '/' + method
    try:
        with urllib.request.urlopen(url, data=data, timeout=25) as r:
            result = json.load(r)
            if not result.get('ok'):
                raise RuntimeError('Telegram rejected request')
            return result
    except urllib.error.HTTPError as e:
        try:
            description = json.loads(e.read()).get('description', '')
        except Exception:
            description = 'Unknown error'
        description = description.replace(token, '[HIDDEN]')
        raise RuntimeError(
            f'Telegram {method}: HTTP {e.code} - {description}'
        ) from None
    except urllib.error.URLError:
        raise RuntimeError('Telegram connection failed') from None
    except Exception as e:
        raise RuntimeError(
            f'Telegram {method}: {type(e).__name__}'
        ) from None

def send(token, chat, message):
    telegram(token, 'sendMessage', {
        'chat_id': chat,
        'text': message,
        'disable_web_page_preview': 'true'
    })

def main():
    token = os.environ.get('TELEGRAM_BOT_TOKEN', '').strip()
    chat = os.environ.get('TELEGRAM_CHAT_ID', '').strip()

    if not token:
        raise RuntimeError('Missing TELEGRAM_BOT_TOKEN')
    if not chat:
        raise RuntimeError('Missing TELEGRAM_CHAT_ID')
    if not re.fullmatch(r'\d+:[A-Za-z0-9_-]+', token):
        raise RuntimeError('Invalid token format')

    print('Checking Telegram token...')
    telegram(token, 'getMe', {})
    print('Token OK')

    print('Checking Telegram channel...')
    telegram(token, 'getChat', {'chat_id': chat})
    print('Channel OK')

    config = json.loads(Path('feeds.json').read_text())
    seen = json.loads(STATE.read_text()) if STATE.exists() else []
    known = set(seen)
    sent = 0
    successful = 0

    for feed in config['feeds']:
        if sent >= config['max_messages']:
            break
        try:
            root = ET.fromstring(fetch(feed['url']))
            successful += 1
        except Exception as e:
            print('Feed unavailable:', feed['name'], type(e).__name__)
            continue

        count = 0
        for item in root.findall('.//item')[:25]:
            title = clean(item.findtext('title'))
            link = (item.findtext('link') or '').strip()

            if not title or not link.startswith(('https://', 'http://')):
                continue

            key = hashlib.sha256(
                re.sub(r'\W+', '', title.casefold()).encode()
            ).hexdigest()

            if key in known:
                continue

            message = f"🌍 {feed['name']}\n\n{title[:500]}\n\n{link[:2000]}"
            send(token, chat, message)

            seen.append(key)
            known.add(key)
            sent += 1
            count += 1

            STATE.write_text(json.dumps(seen[-5000:], indent=2) + '\n')

            if count >= config['max_per_feed'] or sent >= config['max_messages']:
                break

    if not successful:
        raise RuntimeError('No feed available')

    print(f'Sent {sent} messages at {datetime.now(timezone.utc).isoformat()}')

if __name__ == '__main__':
    main()
