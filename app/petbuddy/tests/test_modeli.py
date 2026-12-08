# =============================================================================
#  PetBuddy — SI3PSI, Tim A² Autor: Nastasijević Anđela, 2021/0599
#  test_modeli.py — jedinična testiranja modela (SSU 5.1–5.8).
#  Pokretanje: python manage.py test petbuddy.tests.test_modeli
# =============================================================================
"""Jedinični testovi modela sistema PetBuddy."""

from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.utils import timezone

from petbuddy.models import (Aktivnost, Korisnik, Notifikacija, OcenaIKomentar,
                             Pas, PrijavaSadrzaja, ProfilCuvara, ZahtevZaCuvanje)


def napravi_korisnika(username, uloga, ime='Ime', prezime='Prezime'):
    """Pomoćna: kreira Django korisnika i povezani profil (Korisnik)."""
    user = User.objects.create_user(username=username, password='lozinka123',
                                    email=f'{username}@primer.com')
    return Korisnik.objects.create(user=user, ime=ime, prezime=prezime,
                                   email=f'{username}@primer.com', telefon='060',
                                   uloga=uloga, status='aktivan',
                                   datum_registracije=timezone.now())


class KorisnikModelTest(TestCase):
    """Testovi modela Korisnik (SSU 5.1)."""

    def setUp(self):
        self.vlasnik = napravi_korisnika('milan', 'vlasnik', 'Milan', 'Petrović')
        self.cuvar = napravi_korisnika('mina', 'cuvar', 'Mina', 'Kostić')

    def test_pun_naziv(self):
        """pun_naziv vraća 'Ime Prezime'."""
        self.assertEqual(self.vlasnik.pun_naziv, 'Milan Petrović')

    def test_uloge(self):
        """Provera pomoćnih svojstava uloga."""
        self.assertTrue(self.vlasnik.je_vlasnik)
        self.assertFalse(self.vlasnik.je_cuvar)
        self.assertTrue(self.cuvar.je_cuvar)

    def test_str(self):
        """__str__ sadrži ime i ulogu."""
        self.assertIn('Milan', str(self.vlasnik))
        self.assertIn('Vlasnik', str(self.vlasnik))

    def test_veza_sa_django_userom(self):
        """Profil je 1:1 povezan sa Django korisnikom."""
        self.assertEqual(self.vlasnik.user.username, 'milan')


class PasModelTest(TestCase):
    """Testovi modela Pas (SSU 5.2)."""

    def setUp(self):
        self.vlasnik = napravi_korisnika('milan', 'vlasnik')

    def test_str_sa_rasom(self):
        """__str__ prikazuje ime i rasu kad rasa postoji."""
        pas = Pas.objects.create(vlasnik=self.vlasnik, ime='Reks', rasa='Ovčar')
        self.assertEqual(str(pas), 'Reks (Ovčar)')

    def test_str_bez_rase(self):
        """__str__ prikazuje samo ime kad nema rase."""
        pas = Pas.objects.create(vlasnik=self.vlasnik, ime='Bela')
        self.assertEqual(str(pas), 'Bela')

    def test_ima_posebne_potrebe(self):
        """ima_posebne_potrebe je True samo kad je polje popunjeno."""
        p1 = Pas.objects.create(vlasnik=self.vlasnik, ime='A', posebne_potrebe='Alergija')
        p2 = Pas.objects.create(vlasnik=self.vlasnik, ime='B', posebne_potrebe='')
        self.assertTrue(p1.ima_posebne_potrebe)
        self.assertFalse(p2.ima_posebne_potrebe)


class ProfilCuvaraModelTest(TestCase):
    """Testovi modela ProfilCuvara i prosečne ocene (SSU 5.3 / 5.6)."""

    def setUp(self):
        self.vlasnik = napravi_korisnika('milan', 'vlasnik')
        self.cuvar = napravi_korisnika('mina', 'cuvar')
        self.profil = ProfilCuvara.objects.create(korisnik=self.cuvar, grad='Beograd',
                                                   cena_po_danu=1500, dostupan=True)

    def test_prosecna_ocena_bez_ocena(self):
        """Bez ocena prosečna ocena je None, broj ocena 0."""
        self.assertIsNone(self.profil.prosecna_ocena)
        self.assertEqual(self.profil.broj_ocena, 0)

    def test_prosecna_ocena_sa_ocenama(self):
        """Prosečna ocena se ispravno računa iz unetih ocena."""
        pas = Pas.objects.create(vlasnik=self.vlasnik, ime='Reks')
        sad = timezone.now()
        for k in range(2):
            z = ZahtevZaCuvanje.objects.create(
                vlasnik=self.vlasnik, cuvar=self.cuvar, pas=pas,
                datum_od=timezone.localdate(), datum_do=timezone.localdate(),
                status='prihvacen', datum_kreiranja=sad, datum_azuriranja=sad)
            OcenaIKomentar.objects.create(zahtev=z, vlasnik=self.vlasnik,
                                          cuvar=self.cuvar, ocena=4 + k,
                                          datum_kreiranja=sad)
        self.assertEqual(self.profil.prosecna_ocena, 4.5)
        self.assertEqual(self.profil.broj_ocena, 2)


class ZahtevModelTest(TestCase):
    """Testovi modela ZahtevZaCuvanje (SSU 5.4)."""

    def setUp(self):
        self.vlasnik = napravi_korisnika('milan', 'vlasnik')
        self.cuvar = napravi_korisnika('mina', 'cuvar')
        self.pas = Pas.objects.create(vlasnik=self.vlasnik, ime='Reks')

    def test_broj_dana(self):
        """broj_dana uključuje obe granice perioda."""
        sad = timezone.now()
        d = timezone.localdate()
        z = ZahtevZaCuvanje.objects.create(
            vlasnik=self.vlasnik, cuvar=self.cuvar, pas=self.pas,
            datum_od=d, datum_do=d + timedelta(days=3),
            status='na_cekanju', datum_kreiranja=sad, datum_azuriranja=sad)
        self.assertEqual(z.broj_dana, 4)


class DrugiDeoModelTest(TestCase):
    """Testovi modela iz dela 5.5–5.8 (Aktivnost, Ocena, Prijava, Notifikacija)."""

    def setUp(self):
        self.vlasnik = napravi_korisnika('milan', 'vlasnik')
        self.cuvar = napravi_korisnika('mina', 'cuvar')
        self.pas = Pas.objects.create(vlasnik=self.vlasnik, ime='Reks')
        sad = timezone.now()
        self.zahtev = ZahtevZaCuvanje.objects.create(
            vlasnik=self.vlasnik, cuvar=self.cuvar, pas=self.pas,
            datum_od=timezone.localdate(), datum_do=timezone.localdate(),
            status='prihvacen', datum_kreiranja=sad, datum_azuriranja=sad)

    def test_aktivnost_str(self):
        """Aktivnost.__str__ sadrži tip aktivnosti (5.5)."""
        a = Aktivnost.objects.create(zahtev=self.zahtev, tip='setnja',
                                     datum_vreme=timezone.now(),
                                     datum_unosa=timezone.now())
        self.assertIn('Šetnja', str(a))

    def test_ocena_str(self):
        """OcenaIKomentar.__str__ sadrži ocenu (5.6)."""
        o = OcenaIKomentar.objects.create(zahtev=self.zahtev, vlasnik=self.vlasnik,
                                          cuvar=self.cuvar, ocena=5,
                                          datum_kreiranja=timezone.now())
        self.assertIn('5', str(o))

    def test_prijava_sadrzaja(self):
        """PrijavaSadrzaja se kreira i ima podrazumevani status (5.7)."""
        o = OcenaIKomentar.objects.create(zahtev=self.zahtev, vlasnik=self.vlasnik,
                                          cuvar=self.cuvar, ocena=1,
                                          datum_kreiranja=timezone.now())
        p = PrijavaSadrzaja.objects.create(podnosilac=self.cuvar, ocena=o,
                                           razlog='Uvredljiv sadržaj',
                                           status='na_cekanju',
                                           datum_prijave=timezone.now())
        self.assertEqual(p.status, 'na_cekanju')
        self.assertIn('Prijava', str(p))

    def test_notifikacija_str(self):
        """Notifikacija.__str__ sadrži primaoca (5.5.3)."""
        n = Notifikacija.objects.create(primalac=self.vlasnik, tip='nova_aktivnost',
                                        poruka='Test', procitana=False,
                                        datum_slanja=timezone.now())
        self.assertIn('Ime', str(n))  # sadrži ime primaoca
        self.assertFalse(n.procitana)
