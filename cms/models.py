"""CMS app: the single SiteSettings row that makes the whole site dynamic.

Everything the visitor sees — brand, logo, hero, section titles and
texts, video, footer, contact details, social links — comes from this
one row, edited in Django admin. There is no user-facing auth; the
only login is the admin, so this is also the only place content can
change from.

Singleton enforcement: save() always forces pk=1, so a second row can
never be created (creating "another" settings object just overwrites
the same row). Admin also hides the Add button once a row exists and
forbids deleting the row.
"""
import os

from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models

MAX_UPLOAD_BYTES = 2 * 1024 * 1024  # 2 MB
ALLOWED_IMAGE_EXTENSIONS = ["jpg", "jpeg", "png", "svg", "webp"]


def validate_upload_size(upload):
    """Reject uploads over 2 MB (also stops disk-filling abuse)."""
    if upload.size > MAX_UPLOAD_BYTES:
        raise ValidationError("File must be under 2 MB.")


class SiteSettings(models.Model):
    """The site's editable identity. Exactly one row (pk=1) ever exists.

    NOTE on FileField vs ImageField: logo/favicon are FileFields, not
    ImageFields, on purpose — Pillow (which ImageField uses) cannot
    verify SVG files, so an ImageField would reject the SVG logos the
    spec allows. Validation below still enforces image extensions +
    size, and uploaded files are never executed (served as static
    media only).
    """

    # Display-text defaults: the exact v3 texts. Blank fields fall back
    # to these when rendering (see apply_defaults), so the site never
    # renders an empty heading.
    DISPLAY_DEFAULTS = {
        "site_name": "Research Team",
        "tagline": "Bioinformatics · Bangladesh",
        "meta_description": (
            "Research Team — a bioinformatics research team in "
            "Bangladesh: research projects, publications, and "
            "hands-on courses."
        ),
        "hero_label": "Research Team — Bioinformatics, Bangladesh",
        "hero_title": "1st Bioinformatics\nResearch Team in our Country",
        "hero_subtitle": (
            "A bioinformatics research team working on genomics, "
            "transcriptomics and drug discovery — and teaching the "
            "next generation through hands-on courses."
        ),
        "hero_primary_button_text": "Explore Courses",
        "hero_primary_button_url": "/courses/",
        "hero_secondary_button_text": "Our Research",
        "hero_secondary_button_url": "/research/",
        "hero_video_url": "https://www.youtube.com/embed/bkNKWxvUO9k",
        "video_section_title": "See what we do",
        "video_section_text": (
            "A short introduction to the team and our work — the "
            "video below is from the Dawn of Bioinformatics live "
            "site (dawnofbioinformatics.com), whose design this "
            "site follows."
        ),
        "discover_title": "Science, made simple and practical.",
        "discover_text": (
            "Our team has evolved beyond a traditional research "
            "group into a full-scale bioinformatics ecosystem — a "
            "dynamic synergy of advanced computational services, "
            "comprehensive scientific education, and groundbreaking "
            "research. By bridging the gap between artificial "
            "intelligence and life sciences, we provide end-to-end "
            "solutions that empower researchers, medical "
            "professionals, and students to unlock the mysteries "
            "of biology."
        ),
        "mission_text": (
            "To democratize access to high-quality computational "
            "biology and integrate it into practical applications — "
            "precise clinical and research services, structured "
            "accessible education, and impactful real-world "
            "discoveries."
        ),
        "vision_text": (
            "A self-sustaining, globally recognized bioinformatics "
            "ecosystem rooted in Bangladesh."
        ),
        "ecosystem_title": "Three divisions, one ecosystem",
        "ecosystem_text": (
            "Our ecosystem is the core of our operations, "
            "functioning through three highly specialized and "
            "interconnected divisions."
        ),
        "research_section_title": "What we work on",
        "courses_section_title": "Learn with us — hands-on courses",
        "courses_section_subtitle": (
            "Beginner to advanced, online live, self-paced, offline "
            "and workshops. No account needed — request enrollment "
            "from the course page and the team confirms it."
        ),
        "programmes_section_title": "Programmes beyond the classroom",
        "publications_section_title": "Latest publications (sample)",
        "team_section_title": "Driven by passion, united by science.",
        "team_section_subtitle": (
            "Our interdisciplinary team brings together "
            "bioinformaticians, computational chemists, clinical "
            "researchers, and software engineers — all united by a "
            "shared mission to advance life sciences through open "
            "collaboration."
        ),
        "testimonials_section_title": "Over 100+ people trust us (sample)",
        "news_section_title": "Latest news",
        "join_title": "Join Our Growing Ecosystem",
        "join_text": (
            "Whether you are a researcher looking for technical "
            "support, a student eager to learn, or an institution "
            "seeking collaboration, there is a place for you here."
        ),
        "lead_quote": (
            "We are committed to driving innovation in "
            "bioinformatics, empowering researchers and industries "
            "to transform challenges into breakthroughs. Together, "
            "we are not just advancing science in Bangladesh but "
            "making a global impact."
        ),
        "footer_about": (
            "Research, publications and hands-on bioinformatics courses."
        ),
        "footer_copyright": (
            "© 2026 Research Team. All rights reserved."
        ),
        "contact_email": "admin@researchteam.example",
        "discover_eyebrow": "Discover Who We Are",
        "watch_eyebrow": "Watch",
        "ecosystem_eyebrow": "About Our Ecosystem",
        "research_eyebrow": "Research Areas",
        "courses_eyebrow": "Education & Training — Courses",
        "programmes_eyebrow": "Community & Leadership",
        "publications_eyebrow": "Publications",
        "team_eyebrow": "Meet the Team",
        "testimonials_eyebrow": "Wall of Trust",
        "news_eyebrow": "News",
        "testimonials_intro": (
            "Leading researchers, students, and biotech executives "
            "rely on us for precision biological data analysis and "
            "breakthrough scientific discovery."
        ),
        "mission_title": "Make modern science accessible.",
        "vision_title": "Local data, global science.",
        "video_side_title": "Why watch this video",
        "video_side_text": (
            "A short introduction to our team, our research and how "
            "we turn complex biological data into practical results."
        ),
    }

    # Default navbar links: (label, url). Seeded once; then fully
    # editable (reorder/add/remove) from the admin.
    DEFAULT_NAV_LINKS = [
        ("Home", "/"),
        ("About", "/about/"),
        ("Services", "/services/"),
        ("Tools", "/tools/"),
        ("Research", "/research/"),
        ("Publications", "/research/publications/"),
        ("Team", "/research/team/"),
        ("Courses", "/courses/"),
        ("Programmes", "/programmes/"),
        ("Branches", "/branches/"),
        ("Careers", "/careers/"),
        ("News", "/news/"),
        ("Contact", "/contact/"),
    ]

    # Default footer links: (column, label, url).
    DEFAULT_FOOTER_LINKS = [
        ("quick", "Courses", "/courses/"),
        ("quick", "Services", "/services/"),
        ("quick", "Tools", "/tools/"),
        ("quick", "Programmes", "/programmes/"),
        ("quick", "Research", "/research/"),
        ("quick", "Publications", "/research/publications/"),
        ("quick", "Team", "/research/team/"),
        ("quick", "Branches", "/branches/"),
        ("quick", "Careers", "/careers/"),
        ("quick", "FAQ", "/faq/"),
        ("about", "About the team", "/about/"),
        ("about", "Privacy Policy", "/privacy/"),
        ("about", "Terms of Use", "/terms/"),
        ("about", "Contact", "/contact/"),
        ("about", "Sitemap", "/sitemap.xml"),
    ]

    # Default inner-page heroes: key → (label, title, subtitle).
    DEFAULT_PAGE_HEROS = {
        "about": (
            "About Us", "Who we are",
            "A bioinformatics research team in Bangladesh — research, "
            "publications and teaching, under one roof.",
        ),
        "courses": (
            "", "Courses",
            "Hands-on bioinformatics courses — online live, self-paced, "
            "offline and workshops. No account needed: request enrollment "
            "from the course page and the team confirms it.",
        ),
        "services": (
            "", "Services",
            "General and clinical bioinformatics services — from raw data "
            "to a clear, reproducible report.",
        ),
        "tools": (
            "", "Tools",
            "Software tools built by the team for researchers and students. "
            "Request access from a tool page.",
        ),
        "research": (
            "", "Research",
            "Our projects, by area and status.",
        ),
        "publications": (
            "", "Publications",
            "Our published and preprint work.",
        ),
        "team": (
            "", "Our team",
            "The people behind the research, courses and tools.",
        ),
        "programmes": (
            "", "Programmes",
            "Training programmes, internships, thesis support and community "
            "activities — alongside our priced courses.",
        ),
        "careers": (
            "", "Careers",
            "Open positions at the team. Only live, open postings are "
            "listed here.",
        ),
        "news": (
            "", "News",
            "Announcements from the team.",
        ),
        "branches": (
            "", "Our Branches",
            "Visit us at one of our branches.",
        ),
        "faq": (
            "", "Frequently asked questions",
            "Courses, enrollment, payment and research.",
        ),
        "contact": (
            "", "Contact us",
            "Questions about research, courses or collaboration? Send a "
            "message — we reply within 2 working days.",
        ),
        "privacy": (
            "", "Privacy Policy",
            "How we handle your data.",
        ),
        "terms": (
            "", "Terms of Use",
            "The terms for using this site.",
        ),
        "search": (
            "", "Search",
            "Search services, courses, projects, publications and team "
            "members.",
        ),
    }

    # --- Brand & logo ---
    site_name = models.CharField(
        max_length=120, default=DISPLAY_DEFAULTS["site_name"],
        help_text="Shown in the navbar, page titles and footer.",
    )
    tagline = models.CharField(
        max_length=200, blank=True,
        default=DISPLAY_DEFAULTS["tagline"],
        help_text="Short line under the site name in the navbar.",
    )
    meta_description = models.TextField(
        blank=True, default=DISPLAY_DEFAULTS["meta_description"],
        help_text="Used in the <meta name='description'> tag on every page.",
    )
    logo = models.FileField(
        upload_to="logos/", blank=True, null=True,
        validators=[
            FileExtensionValidator(ALLOWED_IMAGE_EXTENSIONS),
            validate_upload_size,
        ],
        help_text="JPG, PNG, SVG or WebP, max 2 MB. Leave empty to keep the text brand + DNA mark.",
    )
    favicon = models.FileField(
        upload_to="logos/", blank=True, null=True,
        validators=[
            FileExtensionValidator(ALLOWED_IMAGE_EXTENSIONS),
            validate_upload_size,
        ],
        help_text="Browser tab icon. JPG, PNG, SVG or WebP, max 2 MB.",
    )

    # --- Hero ---
    hero_label = models.CharField(
        max_length=200, blank=True,
        default=DISPLAY_DEFAULTS["hero_label"])
    hero_title = models.TextField(
        blank=True, default=DISPLAY_DEFAULTS["hero_title"],
        help_text="Line breaks become separate lines on the page.")
    hero_subtitle = models.TextField(
        blank=True, default=DISPLAY_DEFAULTS["hero_subtitle"])
    hero_primary_button_text = models.CharField(
        max_length=80, blank=True,
        default=DISPLAY_DEFAULTS["hero_primary_button_text"])
    hero_primary_button_url = models.CharField(
        max_length=200, blank=True,
        default=DISPLAY_DEFAULTS["hero_primary_button_url"],
        help_text="Relative URL, e.g. /courses/, or a full https:// URL.")
    hero_secondary_button_text = models.CharField(
        max_length=80, blank=True,
        default=DISPLAY_DEFAULTS["hero_secondary_button_text"])
    hero_secondary_button_url = models.CharField(
        max_length=200, blank=True,
        default=DISPLAY_DEFAULTS["hero_secondary_button_url"])

    # --- Home video ---
    hero_video_url = models.URLField(
        blank=True, default=DISPLAY_DEFAULTS["hero_video_url"],
        help_text="YouTube embed URL, e.g. https://www.youtube.com/embed/VIDEO_ID")
    video_section_title = models.CharField(
        max_length=200, blank=True,
        default=DISPLAY_DEFAULTS["video_section_title"])
    video_section_text = models.TextField(
        blank=True, default=DISPLAY_DEFAULTS["video_section_text"])

    # --- Home sections ---
    discover_title = models.CharField(
        max_length=200, blank=True,
        default=DISPLAY_DEFAULTS["discover_title"])
    discover_text = models.TextField(
        blank=True, default=DISPLAY_DEFAULTS["discover_text"])
    discover_image = models.FileField(
        upload_to="discover/", blank=True, null=True,
        validators=[
            FileExtensionValidator(ALLOWED_IMAGE_EXTENSIONS),
            validate_upload_size,
        ],
        help_text="Shown beside the 'Discover Who We Are' section. JPG, PNG, SVG or WebP, max 2 MB. Leave empty to keep the DNA visual.",
    )
    mission_text = models.TextField(
        blank=True, default=DISPLAY_DEFAULTS["mission_text"],
        help_text="Also shown on the About page.")
    vision_text = models.TextField(
        blank=True, default=DISPLAY_DEFAULTS["vision_text"],
        help_text="Also shown on the About page.")
    ecosystem_title = models.CharField(
        max_length=200, blank=True,
        default=DISPLAY_DEFAULTS["ecosystem_title"])
    ecosystem_text = models.TextField(
        blank=True, default=DISPLAY_DEFAULTS["ecosystem_text"])
    research_section_title = models.CharField(
        max_length=200, blank=True,
        default=DISPLAY_DEFAULTS["research_section_title"])
    courses_section_title = models.CharField(
        max_length=200, blank=True,
        default=DISPLAY_DEFAULTS["courses_section_title"])
    courses_section_subtitle = models.TextField(
        blank=True, default=DISPLAY_DEFAULTS["courses_section_subtitle"])
    programmes_section_title = models.CharField(
        max_length=200, blank=True,
        default=DISPLAY_DEFAULTS["programmes_section_title"])
    publications_section_title = models.CharField(
        max_length=200, blank=True,
        default=DISPLAY_DEFAULTS["publications_section_title"])
    team_section_title = models.CharField(
        max_length=200, blank=True,
        default=DISPLAY_DEFAULTS["team_section_title"])
    team_section_subtitle = models.TextField(
        blank=True, default=DISPLAY_DEFAULTS["team_section_subtitle"])
    testimonials_section_title = models.CharField(
        max_length=200, blank=True,
        default=DISPLAY_DEFAULTS["testimonials_section_title"])
    news_section_title = models.CharField(
        max_length=200, blank=True,
        default=DISPLAY_DEFAULTS["news_section_title"])
    join_title = models.CharField(
        max_length=200, blank=True,
        default=DISPLAY_DEFAULTS["join_title"])
    join_text = models.TextField(
        blank=True, default=DISPLAY_DEFAULTS["join_text"])
    lead_quote = models.TextField(
        blank=True, default=DISPLAY_DEFAULTS["lead_quote"],
        help_text="Quote shown on the lead/founder card on the home page.")
    discover_eyebrow = models.CharField(
        max_length=120, blank=True, default=DISPLAY_DEFAULTS["discover_eyebrow"])
    watch_eyebrow = models.CharField(
        max_length=120, blank=True, default=DISPLAY_DEFAULTS["watch_eyebrow"])
    ecosystem_eyebrow = models.CharField(
        max_length=120, blank=True, default=DISPLAY_DEFAULTS["ecosystem_eyebrow"])
    research_eyebrow = models.CharField(
        max_length=120, blank=True, default=DISPLAY_DEFAULTS["research_eyebrow"])
    courses_eyebrow = models.CharField(
        max_length=120, blank=True, default=DISPLAY_DEFAULTS["courses_eyebrow"])
    programmes_eyebrow = models.CharField(
        max_length=120, blank=True, default=DISPLAY_DEFAULTS["programmes_eyebrow"])
    publications_eyebrow = models.CharField(
        max_length=120, blank=True, default=DISPLAY_DEFAULTS["publications_eyebrow"])
    team_eyebrow = models.CharField(
        max_length=120, blank=True, default=DISPLAY_DEFAULTS["team_eyebrow"])
    testimonials_eyebrow = models.CharField(
        max_length=120, blank=True, default=DISPLAY_DEFAULTS["testimonials_eyebrow"])
    news_eyebrow = models.CharField(
        max_length=120, blank=True, default=DISPLAY_DEFAULTS["news_eyebrow"])
    testimonials_intro = models.TextField(
        blank=True, default=DISPLAY_DEFAULTS["testimonials_intro"])
    mission_title = models.CharField(
        max_length=200, blank=True, default=DISPLAY_DEFAULTS["mission_title"],
        help_text="Heading above the mission text on the About page.")
    vision_title = models.CharField(
        max_length=200, blank=True, default=DISPLAY_DEFAULTS["vision_title"],
        help_text="Heading above the vision text on the About page.")
    video_side_title = models.CharField(
        max_length=200, blank=True,
        default=DISPLAY_DEFAULTS["video_side_title"],
        help_text="Text block shown beside the video on the home page.")
    video_side_text = models.TextField(
        blank=True, default=DISPLAY_DEFAULTS["video_side_text"],
        help_text="Paragraph shown under the side title beside the video.")

    # --- Footer ---
    footer_about = models.TextField(
        blank=True, default=DISPLAY_DEFAULTS["footer_about"])
    footer_copyright = models.TextField(
        blank=True, default=DISPLAY_DEFAULTS["footer_copyright"])
    footer_note = models.TextField(
        blank=True,
        help_text="Optional yellow note above the footer links. "
                  "Leave blank to hide it.")

    # --- Contact & social (all optional; blank = not shown) ---
    contact_email = models.EmailField(
        blank=True, default=DISPLAY_DEFAULTS["contact_email"],
        help_text="Shown on the contact page and in the footer.")
    contact_phone = models.CharField(
        max_length=30, blank=True,
        help_text="Leave blank if there is no public phone number — no number is invented.")
    contact_address = models.TextField(
        blank=True, help_text="Shown on the contact page and in the footer.")
    whatsapp_number = models.CharField(
        max_length=30, blank=True,
        help_text="Digits only, e.g. 8801XXXXXXXXX. Blank = the floating button links to the contact page instead of WhatsApp.")
    facebook_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    youtube_url = models.URLField(blank=True)
    twitter_url = models.URLField(blank=True)

    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Site settings"
        verbose_name_plural = "Site settings"

    def __str__(self):
        return f"Site settings — {self.site_name}"

    def save(self, *args, **kwargs):
        # Singleton: there is only ever one row, pk=1.
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def defaults_dict(cls):
        """Defaults for seeding (a copy, so callers cannot mutate them)."""
        return dict(cls.DISPLAY_DEFAULTS)

    def apply_defaults(self):
        """Fill any blank display-text field with its v3 default.

        Runs in-memory only (nothing is saved) so the site never
        renders an empty heading, while the admin can still clear a
        field and have it fall back instead of breaking the layout.
        Optional fields (phone, address, WhatsApp, social links,
        logo, favicon) are NOT defaulted — blank means 'not shown'.
        """
        for field, default in self.DISPLAY_DEFAULTS.items():
            if not getattr(self, field):
                setattr(self, field, default)
        return self

    @classmethod
    def get_settings(cls):
        """The one settings row, creating it (with defaults) if needed.

        Safe to call before migrations have run: if the table does not
        exist yet, returns an unsaved instance carrying the defaults.
        """
        try:
            obj, _ = cls.objects.get_or_create(pk=1)
        except Exception:
            obj = cls(pk=1)
        return obj.apply_defaults()

    @property
    def whatsapp_link(self):
        """wa.me link, or None when no number is set."""
        digits = "".join(ch for ch in (self.whatsapp_number or "") if ch.isdigit())
        return f"https://wa.me/{digits}" if digits else None

    @property
    def social_links(self):
        """Non-empty (label, url) social links, in display order."""
        links = [
            ("Facebook", self.facebook_url),
            ("LinkedIn", self.linkedin_url),
            ("YouTube", self.youtube_url),
            ("X / Twitter", self.twitter_url),
        ]
        return [(label, url) for label, url in links if url]

    def seed_navigation(self):
        """Create default nav/footer links, page heroes, home cards
        and testimonials once (idempotent). Called from get_settings()
        when the related tables are empty."""
        if not self.nav_links.exists():
            for i, (label, url) in enumerate(self.DEFAULT_NAV_LINKS):
                NavLink.objects.create(
                    settings=self, label=label, url=url, order=i)
        if not self.footer_links.exists():
            for i, (column, label, url) in enumerate(self.DEFAULT_FOOTER_LINKS):
                FooterLink.objects.create(
                    settings=self, column=column, label=label,
                    url=url, order=i)
        if not self.page_heroes.exists():
            for key, (label, title, subtitle) in self.DEFAULT_PAGE_HEROS.items():
                PageHero.objects.create(
                    settings=self, key=key, label=label,
                    title=title, subtitle=subtitle)
        if not self.home_cards.exists():
            for i, card in enumerate(DEFAULT_HOME_CARDS):
                HomeCard.objects.create(settings=self, **card, order=i)
        if not self.testimonials.exists():
            for i, t in enumerate(DEFAULT_TESTIMONIALS):
                Testimonial.objects.create(settings=self, **t, order=i)

    @classmethod
    def get_settings(cls):
        """The one settings row, creating it (with defaults) if needed.

        Safe to call before migrations have run: if the table does not
        exist yet, returns an unsaved instance carrying the defaults.
        """
        try:
            obj, created = cls.objects.get_or_create(pk=1)
        except Exception:
            return cls(pk=1).apply_defaults()
        obj = obj.apply_defaults()
        try:
            if created or not obj.nav_links.exists():
                obj.seed_navigation()
        except Exception:
            # Tables not created yet (e.g. before first migrate).
            pass
        return obj

    def page_hero_for(self, key):
        """The PageHero row for a page key, or a transient default."""
        hero = self.page_heroes.filter(key=key).first()
        if hero:
            return hero
        label, title, subtitle = self.DEFAULT_PAGE_HEROS.get(
            key, ("", key.replace("-", " ").title(), ""))
        return PageHero(settings=self, key=key, label=label,
                        title=title, subtitle=subtitle)

    @property
    def quick_links(self):
        return self.footer_links.filter(column="quick")

    @property
    def about_links(self):
        return self.footer_links.filter(column="about")

    @property
    def ecosystem_cards(self):
        return self.home_cards.filter(section="ecosystem")

    @property
    def capability_cards(self):
        return self.home_cards.filter(section="capability")

    @property
    def programme_cards(self):
        return self.home_cards.filter(section="programme")

    @property
    def value_cards(self):
        return self.home_cards.filter(section="value")


class NavLink(models.Model):
    """One navbar link. Editable/reorderable in the admin.

    Set `parent` to nest a link inside a dropdown menu; leave it
    empty for a top-level item."""
    settings = models.ForeignKey(
        SiteSettings, on_delete=models.CASCADE, related_name="nav_links")
    label = models.CharField(max_length=50)
    url = models.CharField(
        max_length=200,
        help_text="Relative URL, e.g. /courses/, or a full https:// URL.")
    parent = models.ForeignKey(
        "self", null=True, blank=True, on_delete=models.CASCADE,
        related_name="children",
        help_text="Leave empty for a top-level menu item. Choose a parent to put this link inside its dropdown.")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "navbar link"

    def __str__(self):
        return self.label


class FooterLink(models.Model):
    """One footer link under Quick Links or About this site."""
    COLUMN_CHOICES = [("quick", "Quick Links"), ("about", "About this site")]
    settings = models.ForeignKey(
        SiteSettings, on_delete=models.CASCADE, related_name="footer_links")
    column = models.CharField(max_length=10, choices=COLUMN_CHOICES,
                              default="quick")
    label = models.CharField(max_length=50)
    url = models.CharField(max_length=200)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "footer link"

    def __str__(self):
        return f"{self.get_column_display()}: {self.label}"


class PageHero(models.Model):
    """The banner (title + lead) at the top of an inner page."""
    settings = models.ForeignKey(
        SiteSettings, on_delete=models.CASCADE, related_name="page_heroes")
    key = models.SlugField(
        unique=True,
        help_text="Page key: about, courses, services, tools, research, "
                  "publications, team, programmes, careers, news, branches, "
                  "faq, contact, privacy, terms, search.")
    label = models.CharField(
        max_length=120, blank=True,
        help_text="Small eyebrow line above the title (optional).")
    title = models.CharField(max_length=200)
    subtitle = models.TextField(
        blank=True, help_text="Lead paragraph under the title.")

    class Meta:
        ordering = ["key"]
        verbose_name = "page banner"

    def __str__(self):
        return f"{self.key}: {self.title}"


class HomeCard(models.Model):
    """A card on the home/about pages (ecosystem, capabilities,
    programme teasers, about values)."""
    SECTION_CHOICES = [
        ("ecosystem", "Home — ecosystem cards"),
        ("capability", "Home — capability cards"),
        ("programme", "Home — programme teasers"),
        ("value", "About — values"),
    ]
    settings = models.ForeignKey(
        SiteSettings, on_delete=models.CASCADE, related_name="home_cards")
    section = models.CharField(max_length=20, choices=SECTION_CHOICES)
    icon = models.CharField(
        max_length=10, blank=True,
        help_text="Optional emoji, e.g. 🧬 (shown for ecosystem cards).")
    tag = models.CharField(
        max_length=80, blank=True,
        help_text="Optional small label above the title, e.g. "
                  "'Our Core Capabilities'.")
    title = models.CharField(max_length=120)
    text = models.TextField()
    url = models.CharField(
        max_length=200, blank=True,
        help_text="Optional link, e.g. /programmes/research-talk/. "
                  "Leave blank for no link.")
    link_label = models.CharField(
        max_length=50, blank=True, default="Learn More →",
        help_text="Link text when a URL is set.")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "home card"

    def __str__(self):
        return f"{self.get_section_display()}: {self.title}"


class Testimonial(models.Model):
    """One testimonial on the home page slider."""
    settings = models.ForeignKey(
        SiteSettings, on_delete=models.CASCADE, related_name="testimonials")
    quote = models.TextField()
    author = models.CharField(
        max_length=120, help_text="Attribution line, e.g. "
                                  "'— Sample Learner, Genomics Data Analysis'.")
    stars = models.CharField(max_length=10, default="★★★★★")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "id"]
        verbose_name = "testimonial"

    def __str__(self):
        return self.author


DEFAULT_HOME_CARDS = [
    {"section": "ecosystem", "icon": "🧬", "title": "Research Services",
     "text": "General and clinical bioinformatics — genomics, "
             "transcriptomics, docking and cloud-based analysis tools, "
             "run for you or with you."},
    {"section": "ecosystem", "icon": "🎓", "title": "Education & Courses",
     "text": "Structured, hands-on courses from beginner to advanced — "
             "online live, self-paced and offline — plus workshops and "
             "internships."},
    {"section": "ecosystem", "icon": "🤝", "title": "Community & Leadership",
     "text": "Seminars, campus coordinators and research talks that "
             "spread computational biology literacy across campuses."},
    {"section": "capability", "tag": "Our Core Capabilities",
     "title": "General Bioinformatics",
     "text": "Sequence analysis, variant calling, phylogenetics and "
             "reproducible pipelines."},
    {"section": "capability", "tag": "Specialised Healthcare",
     "title": "Clinical Bioinformatics",
     "text": "Clinical-grade variant interpretation, reporting and "
             "genomic medicine support."},
    {"section": "capability", "tag": "Cloud Processing",
     "title": "Proprietary Web Apps",
     "text": "Cloud-based tools researchers and students can run online "
             "— no heavy local computing needed."},
    {"section": "programme", "title": "On-Campus Seminar",
     "text": "Impactful seminars to spread computational biology "
             "literacy.",
     "url": "/programmes/on-campus-seminar/", "link_label": "Learn More →"},
    {"section": "programme", "title": "Campus Coordinator",
     "text": "Become a recognized leader and coordinate bioinformatics "
             "activities at your institution.",
     "url": "/programmes/campus-coordinator/", "link_label": "Apply Now →"},
    {"section": "programme", "title": "Research Talk",
     "text": "Host or participate in cutting-edge research discussions "
             "and presentations.",
     "url": "/programmes/research-talk/", "link_label": "Learn More →"},
    {"section": "programme", "title": "Collaboration",
     "text": "Spearhead the bioinformatics movement on your campus and "
             "inspire others.",
     "url": "/programmes/collaboration/", "link_label": "Apply Now →"},
    {"section": "value", "title": "Scientific Rigour",
     "text": "Reproducible methods, versioned code and honest "
             "reporting on every analysis."},
    {"section": "value", "title": "Open Science",
     "text": "We share methods, data and teaching material wherever "
             "we can."},
    {"section": "value", "title": "Accessibility",
     "text": "Making modern science simple, practical and accessible "
             "for learners in Bangladesh and beyond."},
    {"section": "value", "title": "Collaboration",
     "text": "We work beside researchers, clinicians and students — "
             "not just for them."},
]

DEFAULT_TESTIMONIALS = [
    {"quote": "The genomics course took me from zero to a complete "
              "variant-calling pipeline. The hands-on teaching is the "
              "best I have found in Bangladesh.",
     "author": "— Sample Learner, Genomics Data Analysis"},
    {"quote": "Their docking analysis saved our project months of lab "
              "work. Clear reports, reproducible methods, and fast "
              "replies.",
     "author": "— Sample Researcher, Drug Discovery"},
    {"quote": "A rare team that teaches as well as it researches. Our "
              "students now run their own RNA-Seq analyses.",
     "author": "— Sample Lecturer, University"},
]
