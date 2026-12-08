# =============================================================================
#  PetBuddy — SI3PSI, Tim A² Autor: Đorđević Anastasija, 2021/0586

#  admin.py — registracija modela u Django administraciji (deo 5.8).
# =============================================================================
"""Konfiguracija Django administracije za modele sistema PetBuddy."""

from django.contrib import admin

from .models import (Aktivnost, Korisnik, Notifikacija, OcenaIKomentar, Pas,
                     PrijavaSadrzaja, ProfilCuvara, ZahtevZaCuvanje)


@admin.register(Korisnik)
class KorisnikAdmin(admin.ModelAdmin):
    """Administracija profila korisnika (uloga, status)."""
    list_display = ('ime', 'prezime', 'email', 'uloga', 'status')
    list_filter = ('uloga', 'status')
    search_fields = ('ime', 'prezime', 'email')


@admin.register(ProfilCuvara)
class ProfilCuvaraAdmin(admin.ModelAdmin):
    """Administracija profila čuvara."""
    list_display = ('korisnik', 'grad', 'cena_po_danu', 'iskustvo_god', 'dostupan')
    list_filter = ('dostupan', 'posebne_potrebe')
    search_fields = ('grad',)


@admin.register(Pas)
class PasAdmin(admin.ModelAdmin):
    """Administracija pasa."""
    list_display = ('ime', 'rasa', 'starost_god', 'vlasnik')
    search_fields = ('ime', 'rasa')


@admin.register(ZahtevZaCuvanje)
class ZahtevAdmin(admin.ModelAdmin):
    """Administracija zahteva za čuvanje."""
    list_display = ('pas', 'vlasnik', 'cuvar', 'datum_od', 'datum_do', 'status')
    list_filter = ('status',)


admin.site.register(Aktivnost)
admin.site.register(OcenaIKomentar)
admin.site.register(PrijavaSadrzaja)
admin.site.register(Notifikacija)

admin.site.site_header = 'PetBuddy — administracija'
admin.site.site_title = 'PetBuddy'
admin.site.index_title = 'Upravljanje sistemom'
