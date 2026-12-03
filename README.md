# Research Team — Bioinformatics Research Team, Bangladesh (v4)

A Django 5.2 website for a research team: research areas, projects,
publications, team, news, FAQ, contact — plus a **courses section with
no-login enrollment requests**.

Design follows the Dawn of Bioinformatics **live site**
(dawnofbioinformatics.com) closely: deep navy `#0B1F2A`, teal
`#0E7C6B`, mint `#2DD4A7`, warm paper `#F7F8F3`, white, slate text,
Inter/Poppins, 1200px content, 16px rounded cards, pill buttons,
DNA/molecule accents. **There is NO blue in this palette** — the
electric blue from v1 was removed entirely. This is a
**separate, generic research-team site** — not the Dawn of
Bioinformatics company site.

> **All content is SAMPLE placeholder data.** Team members,
> publications, projects, courses, services, tools, programmes,
> branches, careers and news are clearly-labelled samples (names like
> “Dr. Sample Lead”, “Sample Genomic Analysis…”). Replace them with the
> real team's data in the admin before launch. Team photos are initials
> avatars only — no real-looking person is invented. No phone number is
> invented for a real person; branch phones are labelled sample
> placeholders, and the floating contact button links to the contact
> page rather than any number.

## v4 — fully dynamic CMS (admin can change everything)

A new **`cms` app** holds one `SiteSettings` row (a singleton — only
one row can ever exist). **Every visible text on the site comes from
it**, so the admin can change the whole site without touching code:

| What the visitor sees | Admin page: Site settings → section | Field(s) |
| --- | --- | --- |
| Navbar logo + site name + tagline | Brand & logo | `logo`, `site_name`, `tagline` |
| Browser tab icon | Brand & logo | `favicon` |
| Page titles + meta description | Brand & logo | `site_name`, `meta_description` |
| Hero label, title, subtitle, both buttons | Hero | `hero_label`, `hero_title`, `hero_subtitle`, `hero_*_button_text/url` |
| Home video + “See what we do” | Home — video | `hero_video_url`, `video_section_title/text` |
| Discover / mission / vision / ecosystem / research / courses / programmes / publications / team / testimonials / news / join titles & texts | Home — sections | `discover_*`, `mission_text`, `vision_text`, `ecosystem_*`, `research_section_title`, `courses_section_*`, `programmes_section_title`, `publications_section_title`, `team_section_*`, `testimonials_section_title`, `news_section_title`, `join_title/text`, `lead_quote` |
| Footer text + copyright | Footer | `footer_about`, `footer_copyright` |
| Contact email/phone/address, WhatsApp, Facebook/LinkedIn/YouTube/X | Contact & social | `contact_*`, `whatsapp_number`, `*_url` |

**How the admin changes it (step by step):** log in at `/admin/`
(admin / admin1234 demo) → **Site settings** → click the single
“Site settings — Research Team” row → edit any field → **Save**.
The change is live on the next page load. To change the logo: the
same page, **Logo** → Choose file (JPG/PNG/SVG/WebP, max 2 MB) →
Save; the navbar immediately shows the uploaded logo, and removing
it brings back the text brand + DNA mark. Mission/vision edits also
appear on the About page.

**How it works:** a context processor puts `site_settings` on every
template (base, navbar, footer, home, about, contact). Blank display
fields fall back to the exact v3 texts, so the site never renders an
empty heading. The seed command creates the row with the v3 defaults
(`get_or_create`) — **re-running `seed_research` never overwrites
edits the admin made**.

**Admin covers ALL content** (21 models): SiteSettings, Branch,
ContactMessage, FAQ, NewsPost, Course, CourseModule, EnrollmentRequest,
Programme, ProgrammeApplication, ResearchArea, TeamMember, Project,
Publication, ServiceCategory, Service, ServiceRequest, Tool,
ToolRequest, JobOpening, JobApplication — each with list/search/
filters (CourseModule was missing and is now registered). The admin
is the single place to change anything on the site.

**Uploads & security:** logo/favicon are validated — image extensions
only (jpg/png/svg/webp) and max 2 MB, via a `FileField` (not
`ImageField`) because Pillow cannot verify SVG files. Uploads are
served as static media only, never executed. In production serve
`media/` behind Nginx (or your platform's static handling) — see
“Production notes” below; `MEDIA_URL`/`MEDIA_ROOT` are already set.

## v3 — what changed from v2

- **Services app (new).** `services`: ServiceCategory + Service
  (workflow, tools used, deliverables, features, FAQ) + ServiceRequest
  quote form. 14 sample services across 12 categories following the
  live Dawn site's service catalogue. `/services/` has live search +
  category filter; `/services/<slug>/` has workflow/tools/deliverables/
  FAQ and a "Request a Quote" form (rate-limited 5/hour per IP).
- **Tools app (new).** `tools`: Tool + ToolRequest. 3 sample tools
  (a DawnDock-style docking tool labelled SAMPLE v1.3.2, a
  protein-protein MD tool, a ligand-protein MD tool). `/tools/` list +
  detail with a "Request access" form (rate-limited). **No fake live
  demo and no fake download button anywhere** — a sample-download tool
  only shows a clearly-labelled sample note.
- **Programmes app (new).** `programmes`: Programme (kind: short-course /
  online / offline training / internship / thesis-support / 4 BSDS
  kinds) + ProgrammeApplication. 11 sample programmes (IBAI-style:
  Basic-to-Advanced Bioinformatics, CADD A to Z, Vaccine Design A to Z,
  NGS online + offline, Internship, Thesis Support; BSDS: Seminar,
  Campus Coordinator, Research Talk, Collaboration). `/programmes/`
  grouped by kind, detail with apply form (rate-limited). The paid
  **Courses app is untouched** — programmes are separate.
- **Branches (new, in `core`).** Branch model; working Dhaka +
  Chittagong branch pages with SAMPLE placeholder addresses
  (`/branches/`, `/branches/<slug>/`) — the live site's branch pages
  are 404, these are not.
- **Careers app (new).** `careers`: JobOpening + JobApplication.
  3 clearly-labelled SAMPLE openings with future deadlines. The list
  shows only live openings and says "No open positions" honestly when
  there are none; a closed/expired posting returns 410. Apply form is
  rate-limited.
- **Site search (new).** `/search/?q=…` in `core`, with a search box in
  the navbar, searching Service, Course, Project, Publication and
  TeamMember by name/title, grouped results.
- **Home video section.** "Watch" section with the live site's YouTube
  embed (video id `bkNKWxvUO9k`, lazy-loaded, responsive 16:9) plus an
  ecosystem video slot labelled as the team's video placeholder.
- **Floating contact button.** A WhatsApp-style button on every page
  via the base template — it links to `/contact/`, NOT a fake phone
  number (no number is invented).
- **Navbar.** Home, About, Services, Tools, Research, Publications,
  Team, Courses, Programmes, Branches, Careers, News, Contact + search
  box; wider container so it does not wrap at 1440px, mobile toggle
  extended.
- **Sitemap extended** to services, tools, programmes, branches,
  careers (live openings only).
- **Deliberately NOT copied from the live site:** its 404 contact page
  (ours works), its 404 branch pages (ours work), its dead DawniLab
  links (we link BMPPD only at bmppd.org or not at all — no
  bmppd.dawnofbioinformatics.com / dawnilab.com links anywhere), its
  expired careers postings (ours are labelled SAMPLE with future
  deadlines), its disagreeing numbers (home stats stay live DB counts),
  its stale blog (our news is labelled sample).

## v2 — what changed from v1

- **Roles: only Admin + normal visitor.** The Member/Researcher
  roles are gone. The whole `accounts` app was deleted: no
  `/accounts/login/`, no `/accounts/register/`, no `/dashboard/`, no
  `/my-courses/`, no user profiles. Those URLs now return 404.
  The ONLY login is Django admin at `/admin/` (superuser).
  Removing user-facing auth also removes that whole attack surface.
- **Enrollment without login.** The course detail page now has an
  enrollment request form (name, email, phone, optional note).
  Submitting saves an `EnrollmentRequest` with status **Pending**;
  an admin reviews it in `/admin/` and marks it **Confirmed** after
  manual/offline payment. A duplicate PENDING request for the same
  email + course is blocked, and enrollment posts are rate-limited
  (5/hour per IP).
- **Design: Dawn live-site copy.** Home page rebuilt in the
  dawnofbioinformatics.com shape: hero + stats, lead quote card,
  “Discover Who We Are” (mission/vision), ecosystem (3 divisions),
  research areas, highlighted courses, education programmes,
  team, “Wall of Trust” testimonials, Join CTA. Palette is navy /
  teal / mint / warm paper only — no blue anywhere.
- **Courses highlighted.** Large course cards on the home page and
  the course list: price in teal, type/level badges in teal/navy/
  mint, duration, videos and lessons always visible.

## Quick start (development)

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # optional for local dev (SQLite fallback)
python manage.py migrate
python manage.py seed_research  # sample data + admin user (idempotent)
python manage.py runserver
# Visit http://127.0.0.1:8000/ — admin at http://127.0.0.1:8000/admin/
```

## Demo login (CHANGE before production)

| User | Password | Role |
| --- | --- | --- |
| `admin` | `admin1234` | Superuser / Admin — the ONLY login |

There are no other accounts. Do not create member/researcher
accounts — the site has no user-facing login by design.

## Pages

| URL | Page |
| --- | --- |
| `/` | Home (hero, live stats, lead quote, Discover Who We Are, ecosystem, research areas, highlighted courses, programmes, team, Wall of Trust, news, Join CTA) |
| `/about/` | Mission, vision, values, team lead + team |
| `/research/` | Projects, filter by area / status |
| `/research/projects/<slug>/` | Project detail |
| `/research/publications/` | Publications, filter by year / type, DOI links |
| `/research/team/` | Team (initials avatars only) |
| `/courses/` | Course list — search, filter by type (Online Live / Self-paced / Offline / Workshop) and level |
| `/courses/<slug>/` | Course detail — price, duration, videos, lessons, curriculum modules, instructor, enrollment request form (no login) |
| `/services/` | Service list — live search + category filter |
| `/services/<slug>/` | Service detail — workflow, tools, deliverables, FAQ, Request a Quote form (rate-limited) |
| `/tools/` | Tool list (sample tools) |
| `/tools/<slug>/` | Tool detail — features, platform, Request Access form (rate-limited); no fake download |
| `/programmes/` | Programme list grouped by kind (IBAI-style + BSDS) |
| `/programmes/<slug>/` | Programme detail — duration, fee, apply form (rate-limited) |
| `/branches/`, `/branches/<slug>/` | Branch list + detail (Dhaka, Chittagong — sample addresses) |
| `/careers/` | Careers list — only live openings; honest "no open positions" when none |
| `/careers/<slug>/` | Job detail — requirements, apply form (rate-limited); closed postings return 410 |
| `/search/?q=…` | Site search — services, courses, projects, publications, team, grouped |
| `/news/`, `/news/<slug>/` | News list + detail |
| `/contact/` | Contact form (saved to DB, rate-limited) |
| `/faq/`, `/privacy/`, `/terms/` | FAQ, Privacy Policy, Terms |
| `/sitemap.xml`, `/robots.txt` | SEO |
| `/admin/` | Django admin — the only login |

## Courses & enrollment (no online payment)

- Each course card shows: name, type badge, **price ৳**, duration
  (weeks + hours), **total videos**, **total lessons**, level,
  instructor, seats left, language.
- Course detail shows the full description, what you'll learn,
  requirements, instructor, and the curriculum — modules in order,
  each with lessons, videos and duration.
- Enrollment is a form on the course detail page: name, email,
  phone, optional note. It creates an `EnrollmentRequest` with
  status **Pending**. A duplicate pending request for the same
  email + course is blocked, and full courses refuse new requests.
- **No payment gateway is integrated** (no SSLCommerz/bKash). Payment
  is manual/offline: an admin confirms the request in the admin
  (`PENDING → CONFIRMED`).

## Roles — Admin + visitor only

- **Visitor (everyone)**: all public pages, course list/detail,
  enrollment request form, contact form. No account, no login.
- **Admin (superuser)**: full Django admin — all courses,
  enrollment requests, projects, publications, team, news,
  contact messages. The admin confirms enrollment requests after
  manual payment.
- There is no member/researcher role, no profile page, no
  dashboard, and no way for a visitor to see anyone else's
  enrollment request or message — those live only in the admin.

## Security (most important)

- `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS` from `.env` only. The dev
  fallback secret and `DEBUG=True` are **dev-only — change before
  production** (see `.env.example`).
- Strong Django password validators; CSRF on all forms;
  `X-Frame-Options: DENY`, content-type nosniff,
  `SECURE_BROWSER_XSS_FILTER`; when `DEBUG=False`, secure session/CSRF
  cookies + HSTS are enabled (see `settings.py`).
- **No user-facing auth at all** — no registration, no login page,
  no password-reset, no session-based user data. That whole attack
  surface is gone; the only login is the Django admin.
- **Rate limiting** (`django-ratelimit`): 5/hour per IP on EVERY form —
  contact, enrollment, service quote requests, tool access requests,
  programme applications, careers applications. Limited requests get a
  friendly message (429), not a crash.
- No sensitive data in URLs or templates. Contact and enrollment
  form input is validated and auto-escaped by Django templates.

## Database — PostgreSQL (production) / SQLite (local dev)

Set in `.env` to use Postgres (same pattern as the Dawn project):

```env
DB_ENGINE=django.db.backends.postgresql
DB_NAME=research_team
DB_USER=research_team
DB_PASSWORD=your-db-password
DB_HOST=localhost
DB_PORT=5432
```

Create the database/user first (`CREATE DATABASE research_team; …`).
**Honest note: Postgres was NOT live-tested for this build — only the
SQLite path was verified** (`migrate`, `seed_research`, tests,
runserver smoke test). Verify against a real Postgres server before
production.

## Production notes

- Set `DEBUG=False`, a strong `SECRET_KEY`, `ALLOWED_HOSTS` in `.env`.
- Change the admin password (or delete the demo admin and create a
  real one).
- Replace all sample content (team, publications, projects, courses,
  news, testimonials) with the real team's data.
- Serve with gunicorn: `gunicorn research_team.wsgi:application --bind 0.0.0.0:8000`
- `python manage.py collectstatic` and serve `staticfiles/` + `media/`
  behind Nginx (or your platform's static handling).
- Use Redis/Memcached as the cache in production so rate limits work
  across processes (dev uses LocMemCache).
- `seed_research` is idempotent — safe to re-run.

## Project layout

```text
research_team/   settings, root urls, wsgi
core/            home, about, contact, news, FAQ, privacy, terms, branches,
                 site search, seed command
cms/             SiteSettings singleton (brand, logo, hero, sections,
                 footer, contact/social) + context processor
research/        ResearchArea, Project, Publication, TeamMember
courses/         Course, CourseModule, EnrollmentRequest (no-login form)
services/        ServiceCategory, Service, ServiceRequest (quote form)
tools/           Tool, ToolRequest (access form; no fake downloads)
programmes/      Programme, ProgrammeApplication (IBAI-style + BSDS)
careers/         JobOpening, JobApplication (sample openings only)
templates/       base, partials, per-app templates, 403/404, robots.txt
static/          css/main.css, js/main.js (Dawn live-site palette, no blue)
screenshots-v4/  desktop + mobile screenshots from v4 verification
```

## Tests

```bash
python manage.py test   # 43 tests, all passing (2026-12-02, v3)
```

Coverage: everything in v2 (public pages 200, course list/detail +
filters/search, enrollment form works WITHOUT login, duplicate pending
request blocked, seat limit, enrollment rate limit, removed auth URLs
return 404, admin login works, contact form saves + rate limit, live
home stats are real DB counts, publication year filter) PLUS v3:
services list/detail + search/category filter + quote form + rate
limit, tools list/detail + access request + rate limit (no fake
download), programmes grouped list/detail + apply + rate limit,
careers list (open-only + empty message) / detail + apply + closed
410 + rate limit, site search grouped results, branches list/detail,
home video section (YouTube embed present, lazy) + floating contact
button linking to /contact/, navbar with all sections + search box,
sitemap including the new sections.
