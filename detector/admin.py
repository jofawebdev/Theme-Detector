from django.contrib import admin
from .models import ScanResult

@admin.register(ScanResult)
class ScanResultAdmin(admin.ModelAdmin):
    list_display = ('url', 'cms', 'theme', 'timestamp', 'plugins_count')
    list_filter = ('cms', 'timestamp')
    search_fields = ('url', 'theme')
    readonly_fields = ('url', 'cms', 'theme', 'plugins', 'timestamp')
    date_hierarchy = 'timestamp'


    def plugins_count(self, obj):
        return len(obj.plugins) if obj.plugins else 0
    plugins_count.short_description = 'Plugins Count'


    def has_add_permission(self, request):
        return False # Disable manual creation of scan results
    

    def get_readonly_fields(self, request, obj=None):
        # Make all fields read-only when viewing existing objects
        if obj: # Editing an existing object
            return [f.name for f in self.model._meta.fields]
        return self.readonly_fields
