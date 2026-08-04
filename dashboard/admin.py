from django.contrib import admin

# Register your models here.
from dashboard.models import Lab, LabExpertProfile

admin.site.register(Lab)
admin.site.register(LabExpertProfile)
