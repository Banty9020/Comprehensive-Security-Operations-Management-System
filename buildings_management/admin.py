from django.contrib import admin
from django.utils.html import format_html
from .models import Area, Building, Visitor, Visit

# Register your models
admin.site.register(Area)
admin.site.register(Building)
admin.site.register(Visit)

@admin.register(Visitor)
class VisitorAdmin(admin.ModelAdmin):
    list_display = ('name', 'pre_registered_by_resident', 'expected_entry_time', 'qr_code_preview')
    readonly_fields = ('qr_code_preview',)

    def qr_code_preview(self, obj):
        if obj.qr_code:
            return format_html(f'<img src="{obj.qr_code.url}" style="max-height: 100px;"/>')
        return "No QR code"
    qr_code_preview.short_description = "QR Code"