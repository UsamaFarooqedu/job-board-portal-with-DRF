from django.contrib import admin
from .models import *

# Register your models here.

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('id', 'username', 'email', 'role')
    list_filter = ('role',)
    search_fields = ('username', 'email')

@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'user')

@admin.register(Candidate)
class CandidateAdmin(admin.ModelAdmin):
    list_display = ('id', 'user')

@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ('id', 'company', 'title', 'location', 'salary', 'created_at', 'is_active')
    list_filter = ('company', 'location', 'is_active')
    search_fields = ('title', 'description')

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('id', 'job', 'candidate', 'cover_letter', 'applied_at')
    list_filter = ('job__company', 'candidate')
    search_fields = ('job__title', 'candidate__user__username')
