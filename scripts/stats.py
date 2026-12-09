"""Statistici săptămânale pentru site-ul esense-apps -> stats.json (în rădăcina depozitului).

Rulează în GitHub Actions (.github/workflows/statistici.yml), o dată pe săptămână. Citește:
  - Google Play: rapoartele lunare din Cloud Storage-ul contului de dezvoltator
      stats/installs/installs_<pachet>_<AAAALL>_overview.csv  -> descărcări, instalări active
      sales/salesreport_<AAAALL>.zip                          -> cumpărări în aplicație (doar numărul)
  - Stripe: plățile finalizate prin linkul de plată eActivitati (doar numărul)
  - contorul anonim de instalări web, din Worker-ul Cloudflare: /stats (<id> = iPhone, <id>_android = Android web)

Variabile (GitHub -> Settings -> Secrets and variables -> Actions):
  GPLAY_SA_JSON   (secret) cheia JSON a contului de serviciu Google, invitat în Play Console
  GPLAY_BUCKET    (secret) ex. pubsite_prod_rev_01234567890123456789
  STRIPE_KEY      (secret) cheie restricționată rk_live_..., doar Checkout Sessions: Read
  STRIPE_LINK     ID-ul linkului de plată (plink_...)
  COUNTER_URL     adresa Worker-ului, ex. https://eactivitati-plata.silviuinf.workers.dev

Dacă o sursă nu merge (cheie lipsă, eroare), valorile ei rămân cele din stats.json de săptămâna trecută.
Nu se publică sume de bani, doar numere."""
import csv, datetime, io, json, os, re, sys, zipfile
import urllib.request, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'stats.json')
APPS = [a for a in json.load(open(os.path.join(ROOT, 'apps.json'), encoding='utf-8'))['apps']]
PAID_APP = 'eactivitati'   # singura aplicație cu versiune completă plătită

old = {}
if os.path.exists(OUT):
    try:
        old = json.load(open(OUT, encoding='utf-8'))
    except Exception:
        old = {}
old_apps = {a['id']: a for a in old.get('apps', [])}


def log(*a):
    print(*a, file=sys.stderr)


def num(v):
    try:
        return int(float(str(v).replace(',', '').strip()))
    except Exception:
        return None


# ---------- Google Play ----------
def read_csv(data):
    for enc in ('utf-16', 'utf-8-sig', 'utf-8'):
        try:
            return list(csv.DictReader(io.StringIO(data.decode(enc))))
        except Exception:
            continue
    return []


def play_stats():
    sa, bucket = os.environ.get('GPLAY_SA_JSON'), os.environ.get('GPLAY_BUCKET', '').replace('gs://', '').strip('/').split('/')[0]
    if not sa or not bucket:
        raise RuntimeError('lipsesc GPLAY_SA_JSON / GPLAY_BUCKET')
    from google.cloud import storage
    from google.oauth2 import service_account
    creds = service_account.Credentials.from_service_account_info(json.loads(sa))
    b = storage.Client(credentials=creds, project=creds.project_id).bucket(bucket)
    res = {}
    for a in APPS:
        pkg = a['package']
        downloads = 0; any_dl = False; last = None
        blobs = sorted(b.list_blobs(prefix=f'stats/installs/installs_{pkg}_'), key=lambda x: x.name)
        for bl in blobs:
            if not bl.name.endswith('_overview.csv'):
                continue
            rows = read_csv(bl.download_as_bytes())
            for r in rows:
                # „Install events” = descărcări/instalări (inclusiv reinstalări); coloanele vechi, ca rezervă
                v = num(r.get('Install events'))
                if v is None:
                    v = num(r.get('Daily User Installs'))
                if v is not None:
                    downloads += v; any_dl = True
            if rows:
                last = rows[-1]
        res[a['id']] = {
            'downloads': downloads if any_dl else None,
            'active': num(last.get('Active Device Installs')) if last else None,
        }
        log(f'play {pkg}: {len(blobs)} rapoarte, {res[a["id"]]}')
    # cumpărări în aplicație: comenzi „Charged”, minus cele rambursate
    pkg_paid = next(a['package'] for a in APPS if a['id'] == PAID_APP)
    charged, refunded = set(), set()
    for bl in b.list_blobs(prefix='sales/salesreport_'):
        if not bl.name.endswith('.zip'):
            continue
        with zipfile.ZipFile(io.BytesIO(bl.download_as_bytes())) as z:
            for n in z.namelist():
                for r in read_csv(z.read(n)):
                    if (r.get('Product ID') or r.get('Package ID') or '').strip() != pkg_paid:
                        continue
                    st = (r.get('Financial Status') or '').strip().lower()
                    oid = r.get('Order Number') or r.get('Order number')
                    if st == 'charged':
                        charged.add(oid)
                    elif st == 'refund':
                        refunded.add(oid)
    res['_play_purchases'] = len(charged - refunded)
    log(f'play cumpărări {pkg_paid}: {res["_play_purchases"]}')
    return res


# ---------- Stripe ----------
def stripe_purchases():
    key, link = os.environ.get('STRIPE_KEY'), os.environ.get('STRIPE_LINK')
    if not key or not link:
        raise RuntimeError('lipsesc STRIPE_KEY / STRIPE_LINK')
    n, after = 0, None
    while True:
        q = {'payment_link': link, 'status': 'complete', 'limit': 100}
        if after:
            q['starting_after'] = after
        req = urllib.request.Request('https://api.stripe.com/v1/checkout/sessions?' + urllib.parse.urlencode(q),
                                     headers={'Authorization': 'Bearer ' + key})
        d = json.load(urllib.request.urlopen(req, timeout=30))
        n += sum(1 for s in d['data'] if s.get('payment_status') == 'paid' and s.get('livemode'))
        if not d.get('has_more'):
            return n
        after = d['data'][-1]['id']


# ---------- instalări web (iPhone) ----------
def web_installs():
    url = os.environ.get('COUNTER_URL', '').rstrip('/')
    if not url:
        raise RuntimeError('lipsește COUNTER_URL')
    # Cloudflare respinge agentul implicit „Python-urllib” (403), deci trimitem un nume propriu
    req = urllib.request.Request(url + '/stats', headers={'User-Agent': 'esense-apps-stats/1.0'})
    return json.load(urllib.request.urlopen(req, timeout=30))


def attempt(name, fn):
    try:
        return fn(), 'ok'
    except Exception as e:
        log(f'{name}: {e}')
        return None, 'eroare'


play, s_play = attempt('google play', play_stats)
# cifre puse de mână (play_manual.json), folosite doar cât timp citirea automată din Google Play nu merge
if play is None and os.path.exists(os.path.join(ROOT, 'play_manual.json')):
    man = json.load(open(os.path.join(ROOT, 'play_manual.json'), encoding='utf-8'))
    play = {k: v for k, v in man.get('apps', {}).items()}
    play['_play_purchases'] = man.get('purchases_play')
    s_play = 'manual'
    log('google play: folosesc play_manual.json')
web_paid, s_stripe = attempt('stripe', stripe_purchases)
web, s_web = attempt('instalari web', web_installs)

out_apps = []
for a in APPS:
    o = old_apps.get(a['id'], {})
    p = (play or {}).get(a['id']) or {}
    row = {
        'id': a['id'], 'name': a['name'],
        'downloads': p.get('downloads') if play else o.get('downloads'),
        'active': p.get('active') if play else o.get('active'),
        'web_installs': (web or {}).get(a['id'], 0) if web is not None else o.get('web_installs'),                       # iPhone (/app/)
        'android_web_installs': (web or {}).get(a['id'] + '_android', 0) if web is not None else o.get('android_web_installs'),   # Android web (/web/)
    }
    if a['id'] == PAID_APP:
        op = o.get('purchases') or {}
        row['purchases'] = {
            'play': play['_play_purchases'] if play else op.get('play'),
            'web': web_paid if web_paid is not None else op.get('web'),
        }
    out_apps.append(row)


def total(key):
    vals = [r[key] for r in out_apps if r.get(key) is not None]
    return sum(vals) if vals else None


pur = next((r['purchases'] for r in out_apps if 'purchases' in r), {})
data = {
    'updated': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'),
    'sources': {'google_play': s_play, 'stripe': s_stripe, 'web': s_web},
    'totals': {
        'downloads': total('downloads'), 'active': total('active'), 'web_installs': total('web_installs'),
        'android_web_installs': total('android_web_installs'),
        'purchases': (pur.get('play') or 0) + (pur.get('web') or 0) if (pur.get('play') is not None or pur.get('web') is not None) else None,
    },
    'apps': out_apps,
}
json.dump(data, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
print(json.dumps(data, ensure_ascii=False, indent=2))
