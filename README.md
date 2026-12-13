# neptechsystems.com

Company website for NepTech Systems: products (PetroDesk, DealerDesk, CarbonLedger), custom software
development, blog and an enquiry form that emails you. Wagtail 7.4 on Django 6.1, plain CSS, no build step.

## Run it on this computer

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py seed_site          # creates all pages (safe to re-run)
.venv/bin/python manage.py createsuperuser
.venv/bin/python manage.py runserver
```

Site: http://localhost:8000 · Admin: http://localhost:8000/admin/ · Emails print in the terminal.

## What's where

| | |
|---|---|
| Pages and content | Wagtail admin → Pages. Every text, FAQ, feature and price note is editable |
| Contact details, enquiry recipients, social links, Google verification, GA4 | Admin → Settings → Site settings |
| Enquiries received | Admin → Enquiries (status, notes, CSV/XLSX export) |
| Product screenshots | Edit a product → Hero → Screenshot. Empty shows an illustrated preview |
| Logo | `neptech/static/img/logo-mark.svg` (+ PNGs next to it). Concepts: `branding/logo-concepts.html` |
| Styles | `neptech/static/css/site.css`. Product colours are the `.accent-*` classes |
| Starter content | `website/management/commands/seed_site.py` |

## Enquiry form

Every product page has a short form, and `/contact/` has the full one (`?interest=petrodesk` preselects a product).
A submission is:

1. checked for spam (hidden honeypot field, a 3-second minimum, at most 3 links, 5 per IP per hour),
2. **saved** to Admin → Enquiries, so it is kept even if email fails,
3. emailed to the enquiry recipients (Site settings; default `info@neptechsystems.com`), with Reply-To set to the sender,
4. answered with an automatic "we received your message" email (can be switched off in Site settings).

## SEO built in

- Title, meta description, canonical URL, Open Graph and Twitter tags on every page (Promote tab in the admin)
- JSON-LD: Organization, WebSite, BreadcrumbList, SoftwareApplication (products), Service, BlogPosting, FAQPage
- `/sitemap.xml` (pages marked "Hide from search engines" are left out), `/robots.txt`, `/llms.txt` for AI search
- 301 from `www.` to the bare domain, a real 404 page, and the `/contact/thank-you/` page set to noindex
- Fast: one CSS file, one small JS file, inline SVG icons, compressed static files (WhiteNoise)

After launch: add the site to Google Search Console (paste the verification code in Site settings), submit
`https://neptechsystems.com/sitemap.xml`, and do the same in Bing Webmaster Tools.

## Deploy on cPanel

Data (database, uploads, secret key, log) lives in `~/neptech_data`, outside the repo.

1. **Email account**: cPanel → Email Accounts → create `no-reply@neptechsystems.com` (and `info@` if you don't have it).
2. **Clone** the repo into `~/neptechsystems_web` (cPanel → Git Version Control).
3. **Setup Python App → Create Application**: Python 3.12+, application root `neptechsystems_web`,
   URL `neptechsystems.com`, startup file `neptech/wsgi.py`, entry point `application`.
4. **Environment variables** (same page), then Save:
   - `ADMIN_PASSWORD`: 12+ characters (remove after the first run)
   - `EMAIL_HOST_PASSWORD`: the password of `no-reply@neptechsystems.com`
   - `SEND_TEST_EMAIL`: `1` (remove after the first run)
   - Optional: `EMAIL_HOST` (default `mail.neptechsystems.com`), `EMAIL_PORT` (default `465`),
     `EMAIL_HOST_USER` (default `no-reply@neptechsystems.com`), `ENQUIRY_RECIPIENTS`
5. **Run Pip Install** on `requirements.txt`.
6. **Execute python script**: `setup_site.py`. It should end with `Site address: https://neptechsystems.com`
   and `Test email sent to …`.
7. **Stop App**, then **Start App**.
8. cPanel → Domains → turn on **Force HTTPS Redirect**.
9. Remove `ADMIN_PASSWORD` and `SEND_TEST_EMAIL`, sign in at `/admin/`, and fill in Site settings (phone, WhatsApp,
   address, social links).

To update: pull in Git Version Control, run `setup_site.py` again, then restart the app.
