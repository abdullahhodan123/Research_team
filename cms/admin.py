"""Admin for the CMS singleton.

The admin is the single place to change ALL site content: this page
for brand/hero/sections/footer/contact, plus every content model
(registered in its own app's admin.py — see README for the full list).
"""
from django.contrib import admin

from .models import (FooterLink, HomeCard, NavLink, PageHero,
                     SiteSettings, Testimonial)


admin.site.site_header = "Research Team — Site Admin"
admin.site.site_title = "Research Team Admin"
admin.site.index_title = "Manage the whole website from here"


class NavLinkInline(admin.TabularInline):
    model = NavLink
    extra = 1
    fields = ("label", "url", "parent", "order")
    ordering = ("order",)


class FooterLinkInline(admin.TabularInline):
    model = FooterLink
    extra = 1
    fields = ("column", "label", "url", "order")
    ordering = ("column", "order")


class PageHeroInline(admin.TabularInline):
    model = PageHero
    extra = 0
    fields = ("key", "label", "title", "subtitle")
    ordering = ("key",)


class HomeCardInline(admin.TabularInline):
    model = HomeCard
    extra = 1
    fields = ("section", "icon", "tag", "title", "text", "url",
              "link_label", "order")
    ordering = ("section", "order")


class TestimonialInline(admin.TabularInline):
    model = Testimonial
    extra = 1
    fields = ("quote", "author", "stars", "order")
    ordering = ("order",)


@admin.register(SiteSettings)
class SiteSettingsAdmin(admin.ModelAdmin):
    fieldsets = (
        ("Brand & logo", {
            "fields": ("site_name", "tagline", "meta_description", "logo", "favicon"),
            "description": "Logo: JPG, PNG, SVG or WebP, max 2 MB. Leave it empty to keep the text brand + DNA mark. The logo shows in the navbar; the favicon is the browser tab icon.",
        }),
        ("Hero (home page top)", {
            "fields": (
                "hero_label", "hero_title", "hero_subtitle",
                "hero_primary_button_text", "hero_primary_button_url",
                "hero_secondary_button_text", "hero_secondary_button_url",
            ),
        }),
        ("Home — video", {
            "fields": ("hero_video_url", "video_section_title",
                       "video_section_text",
                       "video_side_title", "video_side_text"),
        }),
        ("Home — sections", {
            "fields": (
                "discover_eyebrow", "discover_title", "discover_text",
                "discover_image",
                "mission_title", "mission_text",
                "vision_title", "vision_text",
                "ecosystem_eyebrow", "ecosystem_title", "ecosystem_text",
                "research_eyebrow", "research_section_title",
                "courses_eyebrow", "courses_section_title",
                "courses_section_subtitle",
                "programmes_eyebrow", "programmes_section_title",
                "publications_eyebrow", "publications_section_title",
                "team_eyebrow", "team_section_title", "team_section_subtitle",
                "testimonials_eyebrow", "testimonials_section_title",
                "testimonials_intro",
                "news_eyebrow", "news_section_title",
                "join_title", "join_text",
                "lead_quote",
            ),
            "description": "Mission and vision also appear on the About page. Leave any field blank to fall back to the default text. Cards, testimonials, navbar links, footer links and page banners are edited in the sections below.",
        }),
        ("Footer", {
            "fields": ("footer_about", "footer_copyright", "footer_note"),
        }),
        ("Contact & social", {
            "fields": (
                "contact_email", "contact_phone", "contact_address",
                "whatsapp_number",
                "facebook_url", "linkedin_url", "youtube_url", "twitter_url",
            ),
            "description": "Phone, address, WhatsApp and social links are optional — leave them blank and they simply are not shown (no number is ever invented).",
        }),
    )
    inlines = [NavLinkInline, FooterLinkInline, PageHeroInline,
               HomeCardInline, TestimonialInline]
    list_display = ("site_name", "hero_title", "updated_at")
    readonly_fields = ("updated_at",)

    def has_add_permission(self, request):
        # Singleton: only one row may ever exist.
        return not SiteSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        # The site always needs its settings row.
        return False
