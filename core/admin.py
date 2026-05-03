from django.contrib import admin
from core.models import SiteInfo, SocialIcon
# Register your models here.


class SocialIconInline(admin.TabularInline):
    model = SocialIcon
    extra = 1
    fields = ('name', 'url',)


class SiteAdmin(admin.ModelAdmin):
    inlines = [SocialIconInline]


admin.site.register(SiteInfo, SiteAdmin)
