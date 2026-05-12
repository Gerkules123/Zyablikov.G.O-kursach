from django.contrib import admin
from .models import Achievement, Cat, AchievementCat, AdoptionRequest

admin.site.register(Achievement)
admin.site.register(AchievementCat)

@admin.register(Cat)
class CatAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'color', 'birth_year', 'owner', 'is_adopted')
    list_filter = ('is_adopted', 'color')
    search_fields = ('name', 'owner__username')
    list_editable = ('is_adopted',)

@admin.register(AdoptionRequest)
class AdoptionRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'cat', 'applicant', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('cat__name', 'applicant__username')
    list_editable = ('status',)
    readonly_fields = ('created_at', 'updated_at')