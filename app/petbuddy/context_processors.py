# =============================================================================
#  PetBuddy — SI3PSI, Tim A² Autor: Nastasijević Anđela, 2021/0599

#  context_processors.py — u svaki šablon ubacuje profil prijavljenog korisnika
#                          (Korisnik) i broj nepročitanih notifikacija.
# =============================================================================
"""Kontekst procesori dostupni svim šablonima sistema PetBuddy."""

from .models import Korisnik


def korisnik_kontekst(request):
    """Vraća profil (Korisnik) prijavljenog korisnika i broj notifikacija.

    Django `User` nema domenska polja (uloga, telefon...), pa se u šablonima
    koristi `korisnik` (profil iz tabele KORISNIK).

    Vraća: rečnik {'korisnik': Korisnik|None, 'broj_notifikacija': int}.
    """
    profil, broj = None, 0
    if request.user.is_authenticated:
        profil = Korisnik.objects.filter(user=request.user).first()
        if profil is not None:
            broj = profil.notifikacije.filter(procitana=False).count()
    return {'korisnik': profil, 'broj_notifikacija': broj}
