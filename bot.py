import os, json, hashlib, re, html, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime, timezone

STATE = Path('state.json')
def clean(s):
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', s or '')).split())
def fetch(url):
    req = urllib.request.Request(url, headers={'User-Agent':'GlobalRadarZero/1.0'})
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read(5_000_000)
def send(token, chat, message):
    data = urllib.parse.urlencode({'chat_id':chat,'text':message,'link_preview_options':json.dumps({'is_disabled':True})}).encode()
    try:
        with urllib.request.urlopen('https://api.telegram.org/bot'+token+'/sendMessage', data=data, timeout=25) as r:
            if not json.load(r).get('ok'): raise RuntimeError('Telegram rejected message')
    except Exception:
        raise RuntimeError('Telegram delivery failed; check secrets and permissions') from None

def main():
    token, chat = os.environ['TELEGRAM_BOT_TOKEN'], os.environ['TELEGRAM_CHAT_ID']
    config = json.loads(Path('feeds.json').read_text())
    seen = json.loads(STATE.read_text()) if STATE.exists() else []
    known = set(seen); sent = 0; successful = 0
    for feed in config['feeds']:
        if sent >= config['max_messages']: break
        try:
            root = ET.fromstring(fetch(feed['url'])); successful += 1
        except Exception as e:
            print('Feed unavailable:', feed['name'], type(e).__name__); continue
        count = 0
        for item in root.findall('.//item')[:25]:
            title = clean(item.findtext('title')); link = (item.findtext('link') or '').strip()
            if not title or not link.startswith(('https://','http://')): continue
            key = hashlib.sha256(re.sub(r'\W+', '', title.casefold()).encode()).hexdigest()
            if key in known: continue
            message = f"🌍 {feed['name']}\n\n{title[:500]}\n\n{link[:2000]}"
            send(token, chat, message)
            seen.append(key); known.add(key); sent += 1; count += 1
            STATE.write_text(json.dumps(seen[-5000:], indent=2)+'\n')
            if count >= config['max_per_feed'] or sent >= config['max_messages']: break
    if not successful: raise RuntimeError('No feed available')
    print(f'Sent {sent} messages at {datetime.now(timezone.utc).isoformat()}')
if __name__ == '__main__': main()
