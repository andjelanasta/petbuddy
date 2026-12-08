# =============================================================================
#  PetBuddy — SI3PSI, Tim A² Autori: Nastasijević Anđela 2021/0599 (5.1–5.4), Đorđević Anastasija 2021/0586 (5.5–5.8)
#  napuni_bazu.py — Django komanda: kreira Django korisnike (auth_user),
#                   povezuje ih sa profilima (tabela KORISNIK) i, ako je baza
#                   prazna, ubacuje demonstracione podatke.
# =============================================================================
"""Management komanda za povezivanje/kreiranje naloga i punjenje demo podataka."""

from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from petbuddy.models import (Aktivnost, Korisnik, Notifikacija, OcenaIKomentar, Pas,
                         ProfilCuvara, ZahtevZaCuvanje)


class Command(BaseCommand):
    """Kreira Django naloge za profile iz tabele KORISNIK i puni demo podatke."""

    help = 'Kreira login naloge (auth_user) i, po potrebi, demonstracione podatke.'

    def handle(self, *args, **opts):
        """Puni demo podatke (ako je baza prazna), pa kreira i povezuje naloge.

        Vraća: None (ispisuje status na standardni izlaz).
        """
        if not Korisnik.objects.exists():
            self.stdout.write('Tabela KORISNIK je prazna — ubacujem demo podatke...')
            self._demo_podaci()

        self.stdout.write('Kreiram Django naloge i povezujem ih sa profilima...')
        self._nalozi()
        self.stdout.write(self.style.SUCCESS('Gotovo.'))
        self.stdout.write('Nalozi (lozinka: lozinka123 / admin: admin1234):')
        for k in Korisnik.objects.all():
            self.stdout.write(f'  {k.user.username:15s} — {k.get_uloga_display()}')

    # ------------------------------------------------------------------ nalozi
    def _nalozi(self):
        """Za svaki profil bez naloga kreira Django korisnika i povezuje ga.

        Vraća: None.
        """
        for k in Korisnik.objects.filter(user__isnull=True):
            username = k.email.split('@')[0]
            i, baza = 1, username
            while User.objects.filter(username=username).exists():
                i += 1
                username = f'{baza}{i}'
            lozinka = 'admin1234' if k.je_administrator else 'lozinka123'
            user = User.objects.create_user(
                username=username, email=k.email, password=lozinka,
                first_name=k.ime, last_name=k.prezime)
            if k.je_administrator:
                user.is_staff = user.is_superuser = True
                user.save()
            k.user = user
            k.save()

    # -------------------------------------------------------------- demo podaci
    def _demo_podaci(self):
        """Ubacuje demonstracioni skup podataka u domenske tabele.

        Vraća: None.
        """
        sad = timezone.now()
        danas = timezone.localdate()

        def kor(ime, prz, email, uloga):
            return Korisnik.objects.create(ime=ime, prezime=prz, email=email,
                                           telefon='060/000-0000', uloga=uloga,
                                           status='aktivan', datum_registracije=sad)

        # Administrator i moderator
        kor('Ana', 'Administratorska', 'admin@petbuddy.rs', 'administrator')
        kor('Marko', 'Moderatorović', 'moderator@petbuddy.rs', 'moderator')

        # Vlasnici + psi
        milan = kor('Milan', 'Petrović', 'milan@primer.com', 'vlasnik')
        jovana = kor('Jovana', 'Ilić', 'jovana@primer.com', 'vlasnik')
        kor('Stefan', 'Nikolić', 'stefan@primer.com', 'vlasnik')
        reks = Pas.objects.create(vlasnik=milan, ime='Reks', rasa='Nemački ovčar',
                                  starost_god=4, posebne_potrebe='', napomena='')
        Pas.objects.create(vlasnik=jovana, ime='Bela', rasa='Mešanac', starost_god=6,
                           posebne_potrebe='Alergija na piletinu', napomena='')
        lea = Pas.objects.create(vlasnik=jovana, ime='Lea', rasa='Zlatni retriver',
                                 starost_god=2, posebne_potrebe='', napomena='')

        # Čuvari + profili
        cuvari = [
            ('Nikola', 'Jovanović', 'nikola@primer.com', 'Beograd', 'Vračar', 1500, 5, True, False,
             'Ljubitelj pasa sa petogodišnjim iskustvom. Živim u kući sa dvorištem.'),
            ('Mina', 'Kostić', 'mina@primer.com', 'Beograd', 'Novi Beograd', 1200, 3, True, True,
             'Studentkinja veterine, brižna i pouzdana. Radim i sa psima sa posebnim potrebama.'),
            ('Petar', 'Marković', 'petar@primer.com', 'Novi Sad', 'Liman', 1000, 2, True, False,
             'Aktivan čuvar, duge šetnje i igra u parku.'),
            ('Teodora', 'Simić', 'teodora@primer.com', 'Beograd', 'Zvezdara', 1800, 7, False, True,
             'Iskusan čuvar, prioritet stariji psi i psi sa posebnim potrebama.'),
        ]
        cmap = {}
        for ime, prz, email, grad, opst, cena, isk, dost, pp, opis in cuvari:
            c = kor(ime, prz, email, 'cuvar')
            ProfilCuvara.objects.create(korisnik=c, grad=grad, opstina=opst, cena_po_danu=cena,
                                        iskustvo_god=isk, dostupan=dost, posebne_potrebe=pp, opis=opis)
            cmap[email] = c

        nikola, mina = cmap['nikola@primer.com'], cmap['mina@primer.com']

        # Zahtevi
        z1 = ZahtevZaCuvanje.objects.create(
            vlasnik=milan, cuvar=nikola, pas=reks, datum_od=danas + timedelta(days=3),
            datum_do=danas + timedelta(days=7), status='prihvacen',
            napomena='Reks voli duge šetnje ujutru.', datum_kreiranja=sad, datum_azuriranja=sad)
        ZahtevZaCuvanje.objects.create(
            vlasnik=jovana, cuvar=mina, pas=lea, datum_od=danas + timedelta(days=1),
            datum_do=danas + timedelta(days=2), status='na_cekanju',
            napomena='', datum_kreiranja=sad, datum_azuriranja=sad)
        z3 = ZahtevZaCuvanje.objects.create(
            vlasnik=milan, cuvar=mina, pas=reks, datum_od=danas - timedelta(days=20),
            datum_do=danas - timedelta(days=15), status='prihvacen',
            napomena='', datum_kreiranja=sad, datum_azuriranja=sad)

        # Aktivnosti (deo 5.5)
        Aktivnost.objects.create(zahtev=z1, tip='setnja', datum_vreme=sad,
                                 opis='Jutarnja šetnja, 45 min.', datum_unosa=sad)
        Aktivnost.objects.create(zahtev=z1, tip='hranjenje', datum_vreme=sad,
                                 opis='Obrok u 13h.', datum_unosa=sad)
        # Ocena (deo 5.6)
        OcenaIKomentar.objects.create(zahtev=z3, vlasnik=milan, cuvar=mina, ocena=5,
                                      komentar='Odlična komunikacija, Reks je bio presrećan!',
                                      datum_kreiranja=sad)
        # Notifikacija
        Notifikacija.objects.create(primalac=mina, tip='novi_zahtev', procitana=False,
                                    datum_slanja=sad,
                                    poruka='Jovana Ilić vam je poslala zahtev za čuvanje psa „Lea“.')
