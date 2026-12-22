from django.contrib import admin

from .models import Appointment, Bay, Service

admin.site.register([Service, Bay, Appointment])