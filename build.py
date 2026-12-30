"""Pagina de prezentare eSense Apps (pentru depozitul GitHub „esense-apps”, GitHub Pages).
Generează index.html autonom: pictogramele și capturile sunt incluse în fișier (base64), deci se urcă un singur fișier.
Folosire:  python build.py      → index.html
Datele aplicațiilor (texte, stare, capturi) sunt în lista APPS de mai jos. Capturile le reface scripts/capturi_fise.py."""
import base64, io, os, re
from html import escape
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PLAY = 'https://play.google.com/store/apps/details?id='
TEST = 'https://play.google.com/apps/testing/'
PLAYLIST = 'https://www.youtube.com/playlist?list=PLQZA61Z1rzEw'   # playlist „app.googleplay”, toate prezentările video
FB = 'https://www.facebook.com/esenseapps'   # pagina de Facebook eSense Apps
ANDROID_WEB = True   # varianta web pentru Android (/web/, din C:/claude.web): True = apar butonul versiune.web (Android/Windows) și cifrele „Android/Windows (web)”
GROUP = 'https://groups.google.com/g/esense-testers'   # grupul Google = lista de testeri din Play Console

APPS = [
    dict(name='eActivitati', pkg='rev3.caen.ro', live=True, color='#3b82f6', emoji='🧾',
         icon=r'C:\claude.caen\caen-rev3-android\resources\icon.png',
         short='Coduri CAEN Rev.3: explorare, căutare și convertor Rev.2 → Rev.3, offline.',
         feats=['Toate codurile CAEN Rev.3, cu ce include și ce exclude fiecare clasă',
                'Convertor automat CAEN Rev.2 → Rev.3',
                'Activități cu regim special (autorizări)',
                'Utile: curs valutar zilnic BNR, bănci autorizate de BNR, linkuri către instituții publice, grupate pe categorii colorate',
                'Pe Acasă: căutare rapidă și ultimele noutăți pentru agenții economici',
                'Favorite, română / engleză, funcționează fără internet'],
         ss=r'C:\claude.ai\esense-apps\screenshots\eactivitati',
         shots=['01-acasa.jpg', '02-cautare-rev2.jpg', '03-fisa-clasei.jpg', '04-convertor.jpg', '05-utile.jpg'],
         video='https://youtu.be/8wpJM_Lphgg',
         privacy='https://silviuinf.github.io/eactivitati.github.io/privacy.html',
         ios='https://silviuinf.github.io/eactivitati.github.io/app/'),
    dict(name='eAutoSense', pkg='auto.sense.ro', live=True, color='#e0389b', emoji='🚗',
         icon=r'C:\claude.auto\store\icon-512.png',
         short='Mărci auto, rechemări în service, martori de bord și coduri OBD, service-uri, ITP și vulcanizări din toată România.',
         feats=['Peste 150 de mărci de mașini, camioane și motociclete',
                'Nou: Rechemări în service, cu verificare după seria VIN pe site-ul oficial, pentru 49 de mărci',
                'Martori de bord explicați: gravitate, cauze, ce trebuie să faci; inclusiv ADDW, EDR, electrice și hibride',
                'Nou: DTC / Simptom, cu 99 de coduri OBD, căutare după cod sau simptom, legate de martorii din bord',
                'Taxe de drum în Europa: vinietă, taxare pe distanță, poduri și tuneluri',
                'Service-uri, ITP și vulcanizări (inclusiv mobile), cu traseu din poziția ta',
                'Noutăți pentru șoferi și secțiunea Știați că / Curiozități'],
         ss=r'C:\claude.ai\esense-apps\screenshots\eautosense',
         shots=['02-masini.jpg', '07-rechemari.jpg', '03-martori-bord.jpg', '06-dtc-p0299.jpg', '05-servicii.jpg'],
         video='https://youtu.be/rQBsJknumDw',
         privacy='https://silviuinf.github.io/eautosense.github.io/privacy.html',
         ios='https://silviuinf.github.io/eautosense.github.io/app/'),
    dict(name='eDiscoverSense', pkg='ro.ediscoversense.app', live=True, color='#22a3d6', emoji='🗺️',
         icon=r'C:\claude.learn\discover-android\icon\icon-1024.png',
         short='Școli, muzee, farmacii, spitale, sport și parcuri din România, lângă tine.',
         feats=['„Lângă mine”: locurile utile din apropiere, de la cel mai apropiat',
                'Peste 5.400 de farmacii, spitale, urgențe și clinici',
                'Filtru nou: farmacii cu produse homeopate, dintr-o atingere',
                'Școli, muzee, teatre, parcuri, gări și piețe',
                'Știați că / Curiozități: lucruri interesante despre locuri',
                'Traseu în Google Maps; 5 limbi; fără cont'],
         ss=r'C:\claude.ai\esense-apps\screenshots\ediscoversense',
         shots=['01-scoli.jpg', '02-muzee.jpg', '03-farmacii.jpg', '04-farmacie-detaliu.jpg', '05-gari.jpg'],
         video='https://youtu.be/zUGsHX7mP1I',
         privacy='https://silviuinf.github.io/ediscoversense.github.io/privacy.html',
         ios='https://silviuinf.github.io/ediscoversense.github.io/app/'),
    dict(name='eDrinkSense', pkg='ro.edrinksense.app', live=True, color='#d08a3c', emoji='☕',
         icon=r'C:\claude.drinks\marci-android\icon\icon-1024.png',
         short='Mărci de cafea, ceai, cacao, apă, bere, vin și șampanie, produse tradiționale și o Enciclopedie cu peste 40 de rețete de băuturi.',
         feats=['Povestea a peste 700 de mărci: producător, istorie, premii',
                'Nou: Cacao și ciocolată – marii producători și mărcile celebre (Mars, Ferrero, Lindt, Nestlé…)',
                'Enciclopedie despre apă, cafea, ceai, cacao și tutun, pe capitole, cu glosar și surse',
                'Nou: peste 40 de rețete de băuturi din toată lumea, cu ingrediente, cantități și pași de preparare',
                'Toate cele 69 de ape minerale din România, pe hartă',
                '211 produse tradiționale din toată lumea, acum în Gastronomie',
                'Recomandări practice și Știați că / Curiozități / Descoperă',
                'Interfață în română, engleză și franceză'],
         ss=r'C:\claude.ai\esense-apps\screenshots\edrinksense',
         shots=['01-acasa.jpg', '02-cacao.jpg', '03-retete.jpg', '04-reteta-frappe.jpg', '05-traditionale-sarmale.jpg'],
         video='https://youtu.be/gpd_CqlfIXY',
         privacy='https://silviuinf.github.io/edrinksense.github.io/privacy.html',
         ios='https://silviuinf.github.io/edrinksense.github.io/app/'),
    dict(name='eQuizSense', pkg='ro.equizsense.app', live=False, nobtn=True, color='#f08a24', emoji='🎓',
         icon=r'C:\claude.culegeri\equizsense-android\icon\icon-1024.png',
         short='Peste 17.000 de probleme pentru admitere la facultate și rezidențiat: matematică, fizică, chimie, biologie.',
         feats=['Probleme din culegerile de admitere la facultate, pe capitole și subcapitole',
                'Secțiuni noi Rezidențiat și Magistratură: simulări, cazuri, grile de la ultimele sesiuni',
                'Fiecare problemă are răspunsul, iar multe au și rezolvarea',
                'Nou: Formule matematice pentru clasele V–XII, cu lecții explicate și exemple',
                'Nou: Tabel periodic interactiv: fișele celor 118 elemente, masă molară, comparații și exerciții',
                'Favorite, cu posibilitatea de a le trimite mai departe',
                'Teste cu scor, din toate materiile sau dintr-un capitol',
                'Știați că / Curiozități din științe',
                'Funcționează fără internet (offline)'],
         ss=r'C:\claude.ai\esense-apps\screenshots\equizsense',
         shots=['01-acasa.jpg', '02-rezolvare.jpg', '03-formule.jpg', '04-tabel-periodic.jpg', '05-rezidentiat.jpg'],
         video='https://youtu.be/llvjvf9Idkw',
         privacy='https://silviuinf.github.io/equizsense.github.io/privacy.html',
         ios='https://silviuinf.github.io/equizsense.github.io/app/'),
    dict(name='eZenythSense', pkg='', web='https://silviuinf.github.io/eZenythSense/index.html',
         live=False, hidden=True, color='#e6007e', emoji='🌿',
         icon=r'C:\claude.zenyth\zenyth-android\store\icon-512.png',
         short='Catalogul de suplimente Zenyth: categorii, produse, ingrediente și recomandări.',
         feats=['Peste 130 de produse Zenyth, pe categorii și afecțiuni',
                'Fiecare produs: ingrediente, indicații și mod de administrare',
                'Căutare rapidă după produs, ingredient sau indicație',
                'Pagina „Despre Zenyth”, cu povestea brandului',
                'Română, engleză, franceză, germană, italiană'],
         ss=r'C:\claude.zenyth\zenyth-android\store\screenshots',
         shots=['01-categorii.png', '02-categorie-produse.png', '03-fisa-produs.png', '04-ingrediente-indicatii.png', '06-english-tema-intunecata.png'],
         privacy='https://silviuinf.github.io/eZenythSense/privacy.html'),
]


def img64(path, width, fmt='JPEG', q=80):
    im = Image.open(path)
    im = im.convert('RGBA' if fmt == 'PNG' else 'RGB')
    im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, fmt, quality=q, optimize=True)
    return 'data:image/%s;base64,%s' % (fmt.lower(), base64.b64encode(b.getvalue()).decode())


# ultima versiune construită (build semnat) a fiecărei aplicații, din android/version.properties:
# VERSION_CODE crește DUPĂ fiecare build semnat, deci ultimul build are codul VERSION_CODE - 1
VERSION_FILES = {
    'auto.sense.ro': 'C:/claude.auto/auto-info-android/android/version.properties',
    'ro.edrinksense.app': 'C:/claude.drinks/marci-android/android/version.properties',
    'rev3.caen.ro': 'C:/claude.caen/caen-rev3-android/android/version.properties',
    'ro.ediscoversense.app': 'C:/claude.learn/discover-android/android/version.properties',
    'ro.equizsense.app': 'C:/claude.culegeri/equizsense-android/android/version.properties',
}
LUNI = ['ianuarie', 'februarie', 'martie', 'aprilie', 'mai', 'iunie', 'iulie', 'august', 'septembrie', 'octombrie', 'noiembrie', 'decembrie']


# versiunea PUBLICATĂ în Google Play: din numele fișierelor .aab puse în C:\claude.ai\version.app,
# ex. „eAutoSense @ 2026.v1.0.45.aab”; dacă o aplicație nu are fișier acolo, se folosește ultimul build semnat (version.properties)
PUBLISHED_DIR = 'C:/claude.ai/version.app'
PUBLISHED_NAME = {'auto.sense.ro': 'eAutoSense', 'ro.edrinksense.app': 'eDrinkSense', 'rev3.caen.ro': 'eActivitati',
                  'ro.ediscoversense.app': 'eDiscoverSense', 'ro.equizsense.app': 'eQuizSense'}


def published_version(pkg):
    name = PUBLISHED_NAME.get(pkg)
    if not name or not os.path.isdir(PUBLISHED_DIR):
        return None
    best = None
    for f in os.listdir(PUBLISHED_DIR):
        m = re.match(rf'^{re.escape(name)} @ (\d{{4}}\.v[\d.]+?\.(\d+))\.aab$', f)
        if m and (best is None or int(m.group(2)) > best[1]):
            best = (m.group(1), int(m.group(2)))
    return (best[0], '') if best else None


def app_version(pkg):
    """(eticheta, data): versiunea publicată (version.app) sau, altfel, ultimul build semnat; None dacă nu se găsește."""
    pub = published_version(pkg)
    if pub:
        return pub
    f = VERSION_FILES.get(pkg)
    if not f or not os.path.exists(f):
        return None
    props, when = {}, None
    with open(f, encoding='utf-8', errors='replace') as fh:
        lines = fh.read().splitlines()
    for line in lines:
        line = line.strip()
        if line.startswith('#'):
            m = re.match(r'#\w{3} (\w{3}) (\d{2}) [\d:]+ \w+ (\d{4})$', line)   # #Tue Dec 08 16:31:39 EET 2026 = data ultimului build
            if m:
                mon = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'].index(m.group(1))
                when = (int(m.group(3)), mon, int(m.group(2)))
        elif '=' in line:
            k, v = line.split('=', 1); props[k.strip()] = v.strip()
    code = int(props.get('VERSION_CODE', '1')) - 1
    if code < 1 or not when:
        return None
    return f"{when[0]}.v{props.get('VERSION_NAME', '1.0')}.{code}", f'{when[2]} {LUNI[when[1]]} {when[0]}'


def card(a, i):
    icon = img64(a['icon'], 160, 'PNG')
    shots = ''.join(f'<button class="shot" type="button" aria-label="Mărește captura {n + 1} din {escape(a["name"])}">'
                    f'<img loading="lazy" src="{img64(os.path.join(a["ss"], s), 420)}" alt="Captură de ecran {escape(a["name"])}"></button>'
                    for n, s in enumerate(a['shots']))
    feats = ''.join(f'<li>{escape(f)}</li>' for f in a['feats'])
    if a.get('web'):
        status, btn = '<span class="badge live">Site web</span>', f'<a class="btn primary" href="{a["web"]}" target="_blank" rel="noopener">Deschide catalogul</a>'
        pkg_line = f'<p class="pkg">{a["web"].split("//", 1)[-1].rstrip("/")}</p>'
    elif a['live']:
        status, btn = '<span class="badge live">Pe Google Play</span>', f'<a class="btn android" href="{PLAY}{a["pkg"]}" target="_blank" rel="noopener">Google Play</a>'
        pkg_line = f'<p class="pkg">{a["pkg"]}</p>'
    else:
        status = '<span class="badge test">Transmis spre publicare</span>'
        # încă nu e publicată: butonul android.app apare, dar inactiv („În curând”); devine link când live=True
        btn = '<span class="btn android soon" title="În curând pe Google Play" aria-disabled="true">Google Play</span>' if a.get('nobtn') else (f'<a class="btn" href="{GROUP}" target="_blank" rel="noopener"><span class="step">1</span>Intră în grupul de testeri</a>'
                                          f'<a class="btn primary" href="{TEST}{a["pkg"]}" target="_blank" rel="noopener"><span class="step">2</span>Instalează versiunea de test</a>')
        pkg_line = f'<p class="pkg">{a["pkg"]}</p>'
    # 3 coloane, fiecare pe 2 rânduri: Google Play + YouTube | versiune.web + „Android și Windows” | ios.web + „Apple”
    btn += f'<a class="link" href="{a["video"]}" target="_blank" rel="noopener">▶ YouTube</a>' if a.get('video') else ''
    btn = f'<div class="foot-col">{btn}</div>'
    if a.get('ios'):   # varianta web: Android și Windows din Chrome sau Edge; iPhone din Safari
        if ANDROID_WEB:
            btn += f'<div class="foot-col"><a class="btn android-web" href="{a["ios"].replace('/app/', '/web/')}" target="_blank" rel="noopener" title="Android și Windows: deschide în Chrome sau Edge, apoi Instalează. Fără reclame, merge și offline">versiune.web</a><small>Android și Windows</small></div>'
        btn += f'<div class="foot-col"><a class="btn ios" href="{a["ios"]}" target="_blank" rel="noopener" title="Deschide în Safari, apoi Partajează → Adaugă pe ecranul principal">ios.web</a><small>Apple</small></div>'
    video = ''
    ver = app_version(a.get('pkg'))
    if ver and not a.get('web'):
        pkg_line += f'<p class="ver">Versiunea {ver[0]}</p>'
    return f'''<article class="app reveal" style="--c:{a['color']}">
  <div class="app-head"><img class="icon" src="{icon}" alt="" width="72" height="72">
    <div><h3>{escape(a['name'])}</h3>{pkg_line}</div>
    <div class="head-side">{status}<a class="link" href="{a['privacy']}" target="_blank" rel="noopener">Confidențialitate</a></div></div>
  <p class="short">{escape(a['short'])}</p>
  <ul class="feats">{feats}</ul>
  <div class="shots">{shots}</div>
  <div class="app-foot">{btn}{video}</div>
</article>'''


def page():
    # cât ANDROID_WEB = False, pagina rămâne fără varianta web pentru Android
    AWEB_NOTE = ' Toate aplicațiile merg și pe web, pe Android și Windows, cu butonul <span class="android-tag">versiune.web</span>: le deschizi în Chrome sau Edge și apeși „Instalează”. <b>Versiunile web sunt fără reclame și funcționează offline</b>, după prima deschidere.' if ANDROID_WEB else ''
    AWEB_KPI = '    <div class="kpi and reveal"><b id="k-aweb">—</b><span>instalări pe Android/Windows (web)</span></div>\n' if ANDROID_WEB else ''
    WEB_TH = '<th>iPhone (web)</th>' if ANDROID_WEB else '<th>Instalări iPhone</th>'
    AWEB_TH = '<th>Android/Windows (web)</th>' if ANDROID_WEB else ''
    AWEB_TD = '<td>${f(a.android_web_installs)}</td>' if ANDROID_WEB else ''
    KPI_N = 5 if ANDROID_WEB else 4
    WEB_NOTE = ('Instalările web se numără anonim: pe iPhone de la 9 decembrie 2026, pe Android și Windows de la lansarea versiunii web.' if ANDROID_WEB
                else 'Instalările pe iPhone se numără anonim, de la 9 decembrie 2026.')
    return f'''<!doctype html>
<html lang="ro">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>eSense Apps · Silviu Mihalcea</title>
<meta name="description" content="Aplicații gratuite, în limba română, pentru Android și iPhone: eActivitati, eAutoSense, eDrinkSense, eDiscoverSense, eQuizSense.">
<meta property="og:title" content="eSense Apps · aplicații utile, gratuite, în limba română, pentru Android și iPhone">
<meta property="og:description" content="Pentru Android și iPhone: coduri CAEN Rev.3, martori de bord și service-uri auto, povestea mărcilor, locuri utile din România, probleme de admitere. Funcționează și fără internet.">
<meta property="og:type" content="website">
<meta property="og:url" content="https://silviuinf.github.io/esense-apps/">
<meta property="og:image" content="https://silviuinf.github.io/esense-apps/og-image.png">
<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">
<meta property="og:locale" content="ro_RO">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{img64(APPS[0]['icon'], 64, 'PNG')}">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=Sora:wght@600;700;800&display=swap" rel="stylesheet">
<style>
:root{{--bg:#f1f1f3;--surface:#ffffff;--surface2:#e9e8ec;--line:rgba(20,16,36,.1);--text:#1b1726;--muted:#5c5570;--muted2:#796f90;
  --violet:#7c3aed;--cyan:#0891b2;--lime:#65a30d}}
*{{box-sizing:border-box}} html{{scroll-behavior:smooth}}
body{{margin:0;background:var(--bg);color:var(--text);font:16px/1.6 'Manrope',system-ui,-apple-system,'Segoe UI',sans-serif;overflow-x:hidden}}
h1,h2,h3{{font-family:'Sora',system-ui,sans-serif;margin:0;letter-spacing:-.02em}}
a{{color:inherit}} img{{max-width:100%;display:block}}
::selection{{background:var(--lime);color:#0b0a12}}
.wrap{{max-width:1180px;margin:0 auto;padding:0 20px}}
/* bara de sus */
header{{position:sticky;top:0;z-index:40;background:rgba(255,255,255,.85);backdrop-filter:blur(14px);border-bottom:1px solid var(--line)}}
.nav{{display:flex;align-items:center;justify-content:space-between;height:64px}}
.logo{{display:flex;align-items:center;gap:10px;font:800 18px 'Sora',sans-serif;text-decoration:none}}
.logo b{{width:34px;height:34px;border-radius:11px;display:grid;place-items:center;background:linear-gradient(135deg,var(--violet),var(--cyan));font-size:15px}}
.nav nav{{display:flex;gap:4px}}
.nav nav a{{text-decoration:none;color:var(--muted);font-weight:600;font-size:14px;padding:8px 12px;border-radius:999px}}
.nav nav a:hover{{color:var(--text);background:rgba(0,0,0,.05)}}
.nav nav a{{white-space:nowrap}}
@media (max-width:640px){{.nav nav{{gap:0}} .nav nav a{{padding:10px 7px;font-size:13px}}}} @media (max-width:400px){{.nav nav a{{padding:10px 5px;font-size:12.5px}} .nav .logo{{font-size:15px;gap:7px;white-space:nowrap}}}}
/* prima secțiune */
.hero{{position:relative;padding:72px 0 64px;overflow:hidden}}
.blob{{position:absolute;border-radius:50%;filter:blur(100px);opacity:.22;pointer-events:none}}
.hero-grid{{display:grid;grid-template-columns:1.1fr .9fr;gap:40px;align-items:center;position:relative}}
@media (max-width:900px){{.hero-grid{{grid-template-columns:1fr}}}}
.eyebrow{{display:inline-flex;gap:8px;align-items:center;font-size:12px;font-weight:700;letter-spacing:.18em;text-transform:uppercase;color:var(--lime);
  border:1px solid rgba(163,230,53,.25);background:rgba(163,230,53,.08);padding:6px 12px;border-radius:999px}}
.hero h1{{font-size:clamp(2.4rem,6.4vw,4.8rem);line-height:1.02;margin:20px 0 18px}}
.grad{{background:linear-gradient(90deg,#c4b5fd,var(--cyan),#bef264);-webkit-background-clip:text;background-clip:text;color:transparent}}
.lead{{color:var(--muted);font-size:clamp(1rem,2.2vw,1.15rem);max-width:560px;margin:0}}
.cta{{display:flex;flex-wrap:wrap;gap:12px;margin-top:28px}}
.btn{{display:inline-flex;align-items:center;justify-content:center;gap:8px;min-height:46px;padding:0 20px;border-radius:999px;font-weight:700;font-size:15px;
  text-decoration:none;border:1px solid var(--line);background:rgba(0,0,0,.04);color:var(--text);transition:transform .15s,background .15s}}
.btn:hover{{transform:translateY(-2px);background:rgba(0,0,0,.08)}}
.btn.primary{{background:var(--lime);color:#0b0a12;border-color:transparent}}
.btn.primary:hover{{background:#bef264}}
.btn.android{{background:rgba(163,230,53,.15);color:var(--lime);border-color:rgba(101,163,13,.35)}}   /* ca eticheta „Pe Google Play” */
.btn.android:hover{{background:rgba(163,230,53,.28)}}
.btn.android.soon{{opacity:.55;cursor:default}} .btn.android.soon:hover{{background:rgba(163,230,53,.15);transform:none}}
.btn.ios{{background:#e0389b;color:#fff;border-color:transparent}}   /* magenta, culoarea eAutoSense */
.btn.android-web{{background:#e8c26a;color:#3d2b00;border-color:transparent}} .btn.android-web:hover{{background:#dfb34f}}   /* versiune.web: auriul hărții județelor din eAutoSense, distinct de Google Play (verde) și ios.web (magenta) */
.android-tag{{display:inline-block;padding:0 8px;border-radius:999px;background:#e8c26a;color:#3d2b00;font-size:13px;font-weight:700}}
.btn.ios:hover{{background:#c72d87}}
.phones{{position:relative;height:540px}}
.phone{{position:absolute;width:240px;border-radius:34px;padding:9px;background:#0d0b19;border:1px solid rgba(255,255,255,.14);
  box-shadow:0 28px 70px rgba(0,0,0,.55),0 0 45px rgba(139,92,246,.2)}}
.phone img{{border-radius:26px}}
.phone.p1{{left:8%;top:10px;transform:rotate(-5deg);animation:floaty 6s ease-in-out infinite}}
.phone.p2{{right:6%;top:60px;transform:rotate(5deg);animation:floaty 6s ease-in-out infinite 1.5s}}
@media (max-width:900px){{.phones{{height:420px}} .phone{{width:190px}}}}
@media (max-width:420px){{.phone{{width:160px}} .phones{{height:360px}}}}
@keyframes floaty{{0%,100%{{translate:0 0}}50%{{translate:0 -10px}}}}
/* secțiuni */
section{{padding:72px 0;scroll-margin-top:64px}} #aplicatii{{padding-top:28px}}
.ios-note{{margin:0 0 28px;padding:14px 18px;border-radius:14px;border:1px solid var(--line, rgba(0,0,0,.1));background:rgba(6,182,212,.08);font-size:15px;line-height:1.5}}
.ios-note b{{color:var(--cyan)}}
.ios-steps{{margin-top:10px}} .ios-steps ol{{margin:6px 0 0;padding-left:22px}} .ios-steps li{{margin:4px 0}}
.ios-steps li b{{color:inherit}} .ios-tag{{display:inline-block;padding:0 8px;border-radius:999px;background:#e0389b;color:#fff;font-size:13px;font-weight:700}}
.android-note{{margin-bottom:12px;background:rgba(163,230,53,.12)}} .android-note b{{color:var(--lime)}}
.playlist{{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:14px;margin-bottom:12px;padding:18px 20px;border-radius:18px;
  border:1px solid var(--line, rgba(0,0,0,.1));background:rgba(255,0,0,.05)}}
.playlist b{{display:block;font-size:17px;margin-bottom:2px}} .playlist span{{color:var(--muted);font-size:14.5px}}
.btn.yt{{background:#ff0033;color:#fff;border-color:transparent}} .btn.yt:hover{{background:#d9002b}}
.kicker{{font-size:12px;font-weight:800;letter-spacing:.22em;color:var(--cyan);text-transform:uppercase}}
.sec-title{{font-size:clamp(1.9rem,4.6vw,3.2rem);line-height:1.08;margin:12px 0 14px}}
.sec-lead{{color:var(--muted);max-width:640px;margin:0 0 36px}}
/* cardurile aplicațiilor */
.apps{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px}}
@media (max-width:860px){{.apps{{grid-template-columns:1fr}}}}
.app{{position:relative;display:flex;flex-direction:column;gap:14px;padding:22px;border-radius:28px;background:linear-gradient(180deg,var(--surface2),var(--surface));
  border:1px solid var(--line);overflow:hidden}}
.app::before{{content:"";position:absolute;inset:0 0 auto;height:3px;background:var(--c)}}
.app::after{{content:"";position:absolute;width:260px;height:260px;right:-90px;top:-120px;border-radius:50%;background:var(--c);opacity:.14;filter:blur(60px);pointer-events:none}}
.app-head{{display:grid;grid-template-columns:72px minmax(0,1fr) auto;gap:14px;align-items:center}}
.icon{{width:72px;height:72px;border-radius:20px;box-shadow:0 8px 24px rgba(0,0,0,.4)}}
.app h3{{font-size:22px}} .pkg{{margin:0;color:var(--muted2);font-size:13px}} .ver{{margin:2px 0 0;color:var(--muted2);font-size:12px;font-variant-numeric:tabular-nums}}
.head-side{{display:flex;flex-direction:column;align-items:flex-end;gap:6px}}
.head-side .link{{font-size:12.5px;white-space:nowrap}}
@media (max-width:520px){{.app-head{{grid-template-columns:72px minmax(0,1fr)}} .head-side{{grid-column:1/-1;flex-direction:row;justify-content:space-between;align-items:center}}}}   /* telefon: eticheta și Confidențialitate pe rândul lor, ca să nu strângă pictograma */
.badge{{font-size:12px;font-weight:800;padding:5px 10px;border-radius:999px;white-space:nowrap}}
.badge.live{{background:rgba(163,230,53,.15);color:var(--lime)}} .badge.test{{background:rgba(34,211,238,.14);color:var(--cyan)}}
.short{{margin:0;font-weight:600}}
.feats{{margin:0;padding:0;list-style:none;display:grid;gap:6px;color:var(--muted);font-size:15px}}
.feats li{{position:relative;padding-left:22px}} .feats li::before{{content:"";position:absolute;left:4px;top:.6em;width:8px;height:8px;border-radius:50%;background:var(--c)}}
.shots{{display:grid;grid-template-columns:repeat(5,1fr);gap:8px;margin-top:4px}}
@media (max-width:520px){{.shots{{grid-template-columns:repeat(3,1fr)}}}}
.shot{{padding:0;border:1px solid var(--line);border-radius:16px;overflow:hidden;background:#000;cursor:zoom-in;aspect-ratio:9/16}}
.shot img{{width:100%;height:100%;object-fit:cover;object-position:top;transition:transform .3s}} .shot:hover img{{transform:scale(1.04)}}
.app-foot{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-top:auto;padding-top:6px}}   /* Google Play + YouTube | versiune.web | ios.web */
.foot-col{{display:grid;grid-template-columns:minmax(0,1fr);grid-template-rows:auto minmax(22px,auto);gap:8px;justify-items:stretch;align-content:start;text-align:center;min-width:0}}
.foot-col .btn{{white-space:nowrap}} .foot-col .link{{justify-self:center;font-size:13px;line-height:1.35;white-space:nowrap}} .foot-col small{{color:var(--muted2);font-size:13px;line-height:1.35}}
@media (max-width:520px){{.app-foot{{gap:8px}} .foot-col .btn{{padding:0 6px;font-size:13.5px}} .foot-col small,.foot-col .link{{font-size:12px}}}} @media (max-width:400px){{.app-foot{{gap:6px}} .foot-col .btn{{padding:0 2px;font-size:12.5px}}}}
.link{{color:var(--muted2);font-size:14px}}
.step{{display:inline-grid;place-items:center;width:22px;height:22px;border-radius:50%;background:rgba(0,0,0,.1);font-size:12px;font-weight:800;margin-right:2px}}
.btn.primary .step{{background:rgba(0,0,0,.15)}} .link:hover{{color:var(--text)}}
.note{{margin-top:22px;color:var(--muted2);font-size:14px}}
/* despre */
.checks{{list-style:none;padding:0;margin:20px 0 0;display:grid;gap:10px}}
.checks li{{padding-left:30px;position:relative}} .checks li::before{{content:"✓";position:absolute;left:0;width:20px;height:20px;border-radius:50%;
  background:rgba(163,230,53,.18);color:var(--lime);font-size:12px;font-weight:800;display:grid;place-items:center;top:3px}}
/* în cifre (stats.json, actualizat zilnic de GitHub Actions) */
.kpis{{display:grid;grid-template-columns:repeat({KPI_N},1fr);gap:16px;margin-top:28px}}
@media (max-width:900px){{.kpis{{grid-template-columns:repeat(2,1fr)}}}}
.kpi{{border:1px solid var(--line);border-radius:24px;padding:20px 22px;background:var(--surface)}}
.kpi b{{display:block;font:800 clamp(1.6rem,4vw,2.3rem)/1.1 'Manrope',sans-serif}} .kpi span{{color:var(--muted);font-size:14px}}
.kpi.and b{{color:var(--lime)}} .kpi.ios b{{color:#e0389b}} .kpi.pay b{{color:var(--violet)}}
.stats-table{{width:100%;border-collapse:collapse;margin-top:20px;font-size:15px;background:var(--surface);border-radius:20px;overflow:hidden;border:1px solid var(--line)}}
.stats-table th,.stats-table td{{padding:12px 14px;text-align:right;border-bottom:1px solid var(--line)}}
.stats-table th:first-child,.stats-table td:first-child{{text-align:left;font-weight:700}}
.stats-table th{{font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--muted2)}}
.stats-table tr:last-child td{{border-bottom:0}}
.stats-wrap{{overflow-x:auto}}
.stats-note{{color:var(--muted2);font-size:13px;margin-top:12px}}
footer{{border-top:1px solid var(--line);padding:28px 0 40px;color:var(--muted2);font-size:14px}}
footer .wrap{{display:flex;flex-wrap:wrap;justify-content:space-between;gap:12px}}
/* captură mărită */
#lb{{position:fixed;inset:0;z-index:50;background:rgba(0,0,0,.85);display:none;place-items:center;padding:20px;cursor:zoom-out}}
#lb button{{position:absolute;top:50%;transform:translateY(-50%);width:52px;height:52px;border:0;border-radius:50%;background:rgba(255,255,255,.94);color:#14121f;display:grid;place-items:center;cursor:pointer;box-shadow:0 6px 20px rgba(0,0,0,.4)}}
#lb button:hover{{background:#fff}} #lb button:focus-visible{{outline:3px solid var(--cyan);outline-offset:2px}} #lb-prev{{left:max(10px,calc(50% - 360px))}} #lb-next{{right:max(10px,calc(50% - 360px))}}
#lb-n{{position:absolute;bottom:14px;left:50%;transform:translateX(-50%);padding:4px 12px;border-radius:999px;background:rgba(0,0,0,.7);color:#fff;font-size:13px;font-weight:700}}
@media (max-width:520px){{#lb button{{width:46px;height:46px}}}}
#lb.on{{display:grid}} #lb img{{max-height:92vh;width:auto;border-radius:22px;box-shadow:0 20px 60px rgba(0,0,0,.6)}}
.reveal{{opacity:0;transform:translateY(22px);transition:opacity .7s ease,transform .7s ease}} .reveal.on{{opacity:1;transform:none}}
@media (prefers-reduced-motion:reduce){{html{{scroll-behavior:auto}} .reveal{{opacity:1;transform:none;transition:none}} .phone{{animation:none!important}}}}
</style>
</head>
<body>
<header><div class="wrap nav">
  <a class="logo" href="#acasa"><b>e</b>eSense Apps</a>
  <nav><a href="#aplicatii">Aplicații</a><a href="#despre">Despre</a><a id="nav-cifre" href="#cifre" hidden>În cifre</a></nav>
</div></header>

<main id="acasa">

<section id="aplicatii"><div class="wrap">
  <div class="playlist reveal"><div><b>Toate aplicațiile, pe video</b><span>Prezentările video ale aplicațiilor, într-un singur playlist YouTube.</span></div>
    <a class="btn yt" href="{PLAYLIST}" target="_blank" rel="noopener">▶ Playlist YouTube</a></div>

  <p class="ios-note android-note reveal"><b>Pentru Android:</b> instalare sigură, direct din Google Play, sursa oficială: aplicațiile sunt verificate de Google Play Protect, fără fișiere din surse necunoscute, și se actualizează automat.{AWEB_NOTE}</p>
  <div class="ios-note reveal"><b>Pentru iPhone:</b> toate cele 5 aplicații merg pe web, cu instalare din Safari, <b>fără reclame</b>, folosire <b>offline</b> și actualizare automată.
    <div class="ios-steps"><b>Instalarea unei aplicații:</b>
    <ol>
      <li>Deschizi aplicația în Safari, cu butonul <span class="ios-tag">ios.web</span>. Jos ar trebui să apară o bulă cu „Adaugă pe ecranul principal”.</li>
      <li>Apeși <b>Partajează</b> (pătratul cu săgeată) → <b>Adaugă pe ecranul principal</b> → <b>Adaugă</b>.</li>
      <li>Iconița apare pe ecran. Aplicația se deschide fără bara Safari, pe tot ecranul.</li>
    </ol></div></div>
  <div class="kicker">01 · Aplicații</div>
  <div class="apps">{''.join(card(a, i) for i, a in enumerate(APPS) if not a.get('hidden'))}</div>
</div></section>

<section id="despre"><div class="wrap about">
  <div class="reveal">
    <div class="kicker">02 · Despre</div>
    <h2 class="sec-title">Aplicații care chiar ajută.</h2>
    <p class="sec-lead" style="margin-bottom:0">Construiesc sub numele eSense Apps aplicații Android gândite pentru viața de zi cu zi: informații utile, adunate din surse oficiale și explicate pe înțelesul tuturor.</p>
    <ul class="checks">
      <li>Gratuite și fără cont: deschizi aplicația și o folosești</li>
      <li>Informații din surse oficiale, actualizate periodic</li>
      <li>Majoritatea funcționează și fără internet</li>
      <li>Datele tale rămân pe telefon: nu colectăm date personale</li>
    </ul>
  </div>
</div></section>

<section id="cifre" hidden><div class="wrap">
  <div class="kicker">03 · În cifre</div>
  <h2 class="sec-title">Descărcări, instalări și cumpărări.</h2>
  <div class="kpis">
    <div class="kpi and reveal"><b id="k-dl">—</b><span>descărcări din Google Play</span></div>
    <div class="kpi and reveal"><b id="k-act">—</b><span>instalări active pe Android</span></div>
    <div class="kpi ios reveal"><b id="k-web">—</b><span>instalări pe iPhone (web)</span></div>
{AWEB_KPI}    <div class="kpi pay reveal"><b id="k-pay">—</b><span>cumpărări ale versiunii complete eActivitati</span></div>
  </div>
  <div class="stats-wrap reveal"><table class="stats-table">
    <thead><tr><th>Aplicația</th><th>Descărcări Android</th><th>Active Android</th>{WEB_TH}{AWEB_TH}</tr></thead>
    <tbody id="stats-rows"></tbody></table></div>
  <p class="stats-note" id="stats-note"></p>
</div></section>
</main>

<footer><div class="wrap"><span>© 2026 eSense Apps · Silviu Mihalcea · <a href="{FB}" target="_blank" rel="noopener">Facebook</a></span><span>Google Play și sigla Google Play sunt mărci comerciale ale Google LLC.</span></div></footer>

<div id="lb" role="dialog" aria-modal="true" aria-label="Captură de ecran mărită"><img alt=""><button id="lb-prev" type="button" aria-label="Imaginea anterioară"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg></button><button id="lb-next" type="button" aria-label="Imaginea următoare"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg></button><span id="lb-n" aria-live="polite"></span></div>
<script>
const lb = document.getElementById('lb');
// imaginea mărită: săgeți, tastele ← → și glisare, doar între capturile aceleiași aplicații (după ultima urmează prima)
let lbShots = [], lbI = 0, lbX = null, lbSwiped = false;
const lbShow = i => {{
  lbI = (i + lbShots.length) % lbShots.length;
  const src = lbShots[lbI].querySelector('img'), im = lb.querySelector('img');
  im.src = src.src; im.alt = src.alt;
  document.getElementById('lb-n').textContent = (lbI + 1) + ' / ' + lbShots.length;
}};
const lbClose = () => {{ if (!lb.classList.contains('on')) return; lb.classList.remove('on'); lbShots[lbI].focus({{preventScroll: true}}); }};
document.querySelectorAll('.shot').forEach(b => b.onclick = () => {{
  lbShots = [...b.parentElement.querySelectorAll('.shot')]; lbShow(lbShots.indexOf(b));
  lb.classList.add('on'); document.getElementById('lb-next').focus({{preventScroll: true}});
}});
document.getElementById('lb-prev').onclick = e => {{ e.stopPropagation(); lbShow(lbI - 1); }};
document.getElementById('lb-next').onclick = e => {{ e.stopPropagation(); lbShow(lbI + 1); }};
lb.onclick = () => {{ if (lbSwiped) {{ lbSwiped = false; return; }} lbClose(); }};
lb.addEventListener('touchstart', e => {{ lbSwiped = false; lbX = e.touches.length === 1 ? e.touches[0].clientX : null; }}, {{passive: true}});
lb.addEventListener('touchend', e => {{
  if (lbX === null) return;
  const dx = e.changedTouches[0].clientX - lbX; lbX = null;
  if (Math.abs(dx) > 45) {{ lbSwiped = true; setTimeout(() => lbSwiped = false, 350); lbShow(lbI + (dx < 0 ? 1 : -1)); }}
}});
addEventListener('keydown', e => {{
  if (!lb.classList.contains('on')) return;
  if (e.key === 'Escape') lbClose();
  else if (e.key === 'ArrowLeft') lbShow(lbI - 1);
  else if (e.key === 'ArrowRight') lbShow(lbI + 1);
}});
const io = 'IntersectionObserver' in window ? new IntersectionObserver(es => es.forEach(e => {{ if (e.isIntersecting) {{ e.target.classList.add('on'); io.unobserve(e.target); }} }}), {{threshold: .12}}) : null;
document.querySelectorAll('.reveal').forEach(el => io ? io.observe(el) : el.classList.add('on'));
// „În cifre”: stats.json e actualizat zilnic de GitHub Actions; dacă lipsește, secțiunea rămâne ascunsă
fetch('stats.json?t=' + Date.now(), {{cache: 'no-store'}}).then(r => r.ok ? r.json() : Promise.reject()).then(s => {{
  const f = v => v == null ? '—' : Number(v).toLocaleString('ro-RO');
  const set = (id, v) => {{ const e = document.getElementById(id); if (e) e.textContent = f(v); }};
  set('k-dl', s.totals.downloads); set('k-act', s.totals.active); set('k-web', s.totals.web_installs); set('k-aweb', s.totals.android_web_installs); set('k-pay', s.totals.purchases);
  document.getElementById('stats-rows').innerHTML = s.apps.map(a =>
    `<tr><td>${{a.name}}</td><td>${{f(a.downloads)}}</td><td>${{f(a.active)}}</td><td>${{f(a.web_installs)}}</td>{AWEB_TD}</tr>`).join('');
  const d = new Date(s.updated.replace('Z', ':00Z'));
  document.getElementById('stats-note').textContent = 'Actualizat zilnic · ultima actualizare: ' +
    (isNaN(d) ? s.updated : d.toLocaleDateString('ro-RO', {{day: 'numeric', month: 'long', year: 'numeric'}})) +
    '. {WEB_NOTE}';
  document.getElementById('cifre').hidden = false; document.getElementById('nav-cifre').hidden = false;
}}).catch(() => {{}});
</script>
</body>
</html>
'''


if __name__ == '__main__':
    out = os.path.join(HERE, 'index.html')
    open(out, 'w', encoding='utf-8').write(page())
    print(out, round(os.path.getsize(out) / 1024), 'KB')
