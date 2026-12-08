# =============================================================================
#  PetBuddy — SI3PSI, Tim A² Autori: Nastasijević Anđela 2021/0599 (5.1–5.4), Đorđević Anastasija 2021/0586 (5.5–5.8)

#  urls.py (aplikacija petbuddy) — mapiranje URL putanja na poglede (5.1–5.4).
# =============================================================================
"""URL rute aplikacije PetBuddy."""

from django.urls import path

from . import views

urlpatterns = [
    # Početna i kontrolna tabla
    path('', views.pocetna, name='pocetna'),
    path('kontrolna-tabla/', views.kontrolna_tabla, name='kontrolna_tabla'),

    # 5.1 — Upravljanje korisnicima
    path('registracija/', views.registracija, name='registracija'),
    path('prijava/', views.prijava, name='prijava'),
    path('odjava/', views.odjava, name='odjava'),
    path('profil/', views.profil, name='profil'),

    # 5.2 — Upravljanje psima
    path('psi/', views.psi_lista, name='psi_lista'),
    path('psi/dodaj/', views.pas_dodaj, name='pas_dodaj'),
    path('psi/<int:pas_id>/izmena/', views.pas_izmena, name='pas_izmena'),
    path('psi/<int:pas_id>/brisanje/', views.pas_brisanje, name='pas_brisanje'),

    # 5.3 — Pretraga i pregled čuvara
    path('cuvari/', views.cuvari, name='cuvari'),
    path('cuvari/ajax/', views.cuvari_ajax, name='cuvari_ajax'),
    path('cuvari/<int:korisnik_id>/', views.cuvar_detalji, name='cuvar_detalji'),

    # 5.4 — Zahtevi za čuvanje
    path('zahtevi/novi/<int:cuvar_id>/', views.zahtev_novi, name='zahtev_novi'),
    path('zahtevi/poslati/', views.zahtevi_poslati, name='zahtevi_poslati'),
    path('zahtevi/primljeni/', views.zahtevi_primljeni, name='zahtevi_primljeni'),
    path('zahtevi/<int:zahtev_id>/obrada/', views.zahtev_obrada, name='zahtev_obrada'),

    # Notifikacije
    path('notifikacije/', views.notifikacije_lista, name='notifikacije'),
]
