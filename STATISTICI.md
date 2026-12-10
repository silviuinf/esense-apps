# Secțiunea „05 · În cifre” – configurare

În fiecare zi la ora 10:00 (ora României; vara la 11:00), GitHub Actions rulează `scripts/stats.py`. Scriptul scrie `stats.json` în depozitul `esense-apps`, iar `index.html` îl afișează. Până la prima rulare reușită, secțiunea rămâne ascunsă.

Pe site apar doar **numere**: descărcări, instalări active, instalări pe iPhone și numărul de cumpărări. Nicio sumă de bani.

## Ce încarci în depozitul `esense-apps`

- `index.html`
- `scripts/stats.py` (creezi folderul `scripts`)
- `.github/workflows/statistici.yml` (cu punct la `.github`; îl creezi cu **Add file → Create new file**, scriind tot drumul în numele fișierului, ca la curs-bnr)

## Pasul 1. Google Play: contul de serviciu (o singură dată)

1. **Google Cloud.** Deschizi console.cloud.google.com și creezi un proiect, de exemplu `esense-statistici`.
2. **Contul de serviciu.** Mergi la **IAM & Admin → Service Accounts → Create service account**, cu numele `statistici`. Nu-i dai niciun rol și apeși **Done**.
3. **Cheia.** Deschizi contul creat → **Keys → Add key → Create new key → JSON**. Se descarcă un fișier `.json`. E secret: nu-l trimite nimănui și nu-l pune în depozit.
4. **Invitația în Play Console.** Deschizi **Utilizatori și permisiuni → Invită utilizatori noi**. Lipești adresa contului de serviciu (`statistici@...iam.gserviceaccount.com`). La **Permisiuni pentru cont** bifezi:
   - **Să vadă informații despre aplicații și să descarce rapoarte în bloc (doar citire)**
   - **Să vadă date financiare** (pentru numărul de cumpărări)

   Apoi apeși **Invită utilizatorul**. Permisiunile pot intra în vigoare abia după până la 24–48 de ore.
5. **Adresa rapoartelor.** În Play Console deschizi **Descărcați rapoarte → Statistici** și apeși **Copiați URI-ul Cloud Storage**. Arată ca `gs://pubsite_prod_rev_0123456789.../stats/installs`. De aici îți trebuie doar partea `pubsite_prod_rev_...`.

## Pasul 2. Stripe: o cheie doar pentru citire

În dashboard.stripe.com (cont live) mergi la **Developers → API keys → Create restricted key**. Îi dai numele `statistici` și o singură permisiune: **Checkout Sessions: Read**. La final apeși **Create key**.

## Pasul 3. Cheile în GitHub

În depozitul `esense-apps` deschizi **Settings → Secrets and variables → Actions → New repository secret** și adaugi trei secrete:

| Nume | Valoare |
|---|---|
| `GPLAY_SA_JSON` | tot conținutul fișierului `.json` de la pasul 1.3 |
| `GPLAY_BUCKET` | `pubsite_prod_rev_...` de la pasul 1.5 |
| `STRIPE_KEY` | cheia `rk_live_...` de la pasul 2 |

## Pasul 4. Contorul pentru iPhone (Cloudflare)

1. **Spațiul de stocare.** În Cloudflare deschizi **Storage & Databases → KV → Create**, cu numele `esense-statistici`.
2. **Legătura cu Worker-ul.** Deschizi Worker-ul **eactivitati-plata → Settings → Bindings → Add → KV namespace**. Numele variabilei este `STATS`, iar spațiul este `esense-statistici`.
3. **Codul nou.** Deschizi **Edit code** și înlocuiești codul cu `C:\claude.ios\eactivitati\plata\worker.js`. Plata funcționează la fel ca înainte. Apoi apeși **Deploy**.
4. **Verificarea.** Deschizi `https://eactivitati-plata.silviuinf.workers.dev/stats`. Trebuie să apară numerele, de exemplu `{"eautosense":0,...}`.
5. **Aplicațiile web.** Încarci din nou folderele `app` ale celor 5 aplicații din `C:\claude.ios\<aplicație>\app` (conțin contorul).

## Pasul 5. Prima rulare

În `esense-apps` deschizi **Actions → Statistici → Run workflow**. După circa un minut apare `stats.json` în depozit, iar pe site apare secțiunea „În cifre”.

Dacă o sursă nu merge, deschide rularea din **Actions**. Mesajele de eroare apar la pasul „Extrage datele”. Cât timp o sursă nu merge, pe site rămân valorile ei de la ultima rulare reușită.

## Ce înseamnă cifrele

- **Descărcări din Google Play.** Totalul instalărilor din rapoartele Google (coloana „Install events”), inclusiv reinstalările. Rapoartele Google apar cu 1–2 zile întârziere.
- **Instalări active pe Android.** Numărul de dispozitive care au aplicația instalată acum, după ultimul raport.
- **Instalări pe iPhone (web).** Prima deschidere a aplicației instalate pe ecranul principal. Contorul trimite doar „+1” pentru aplicația respectivă, fără date personale, și numără de la 9 decembrie 2026.
- **Cumpărări.** Pentru eActivitati se adună:
  - comenzile din Google Play („Charged”), minus cele rambursate;
  - plățile finalizate prin Stripe, în modul live.
