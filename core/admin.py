from django.contrib import admin

from core.models import Item, SignalLog

admin.site.register(Item)
admin.site.register(SignalLog)
