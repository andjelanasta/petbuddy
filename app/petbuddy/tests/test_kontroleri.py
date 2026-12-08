# =============================================================================
#  PetBuddy — SI3PSI, Tim A² Autor: Đorđević Anastasija, 2021/0586
#  test_kontroleri.py — jedinična testiranja kontrolera/pogleda (SSU 5.1–5.4).
#  Pokretanje: python manage.py test petbuddy.tests.test_kontroleri
# =============================================================================
"""Jedinični testovi kontrolera (pogleda) sistema PetBuddy."""

from datetime import timedelta

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from petbuddy.models import (Korisnik, Notifikacija, Pas, ProfilCuvara,
                             ZahtevZaCuvanje)


def kreiraj(username, uloga, ime='Ime', prezime='Prez'):
    """Kreira Django korisnika + profil (Korisnik) i vraća profil."""
    u = User.objects.create_user(username=username, password='lozinka123',
                                 email=f'{username}@primer.com')
    return Korisnik.objects.create(user=u, ime=ime, prezime=prezime,
                                   email=f'{username}@primer.com', telefon='060',
                                   uloga=uloga, status='aktivan',
                                   datum_registracije=timezone.now())


class PocetnaTest(TestCase):
    """Test početne strane (dostupna svima)."""

    def test_pocetna_200(self):
        self.assertEqual(self.client.get(reverse('pocetna')).status_code, 200)


class RegistracijaTest(TestCase):
    """Testovi registracije (SSU 5.1.1)."""

    def test_get_forma(self):
        self.assertEqual(self.client.get(reverse('registracija')).status_code, 200)

    def test_uspesna_registracija_kreira_korisnika(self):
        """Ispravna registracija kreira i Django User i profil (KORISNIK)."""
        r = self.client.post(reverse('registracija'), {
            'username': 'novi', 'ime': 'Novi', 'prezime': 'Korisnik',
            'email': 'novi@primer.com', 'telefon': '060', 'uloga': 'vlasnik',
            'password1': 'TajnaLoz123', 'password2': 'TajnaLoz123'})
        self.assertEqual(r.status_code, 302)
        self.assertTrue(User.objects.filter(username='novi').exists())
        self.assertTrue(Korisnik.objects.filter(email='novi@primer.com').exists())

    def test_cuvar_dobija_profil_cuvara(self):
        """Registracija čuvara kreira i prazan ProfilCuvara."""
        self.client.post(reverse('registracija'), {
            'username': 'cuvarko', 'ime': 'Ča', 'prezime': 'Va',
            'email': 'cuvarko@primer.com', 'telefon': '060', 'uloga': 'cuvar',
            'password1': 'TajnaLoz123', 'password2': 'TajnaLoz123'})
        k = Korisnik.objects.get(email='cuvarko@primer.com')
        self.assertTrue(ProfilCuvara.objects.filter(korisnik=k).exists())

    def test_zauzet_email(self):
        """Registracija sa već zauzetim email-om ne prolazi."""
        kreiraj('milan', 'vlasnik')
        r = self.client.post(reverse('registracija'), {
            'username': 'drugi', 'ime': 'X', 'prezime': 'Y',
            'email': 'milan@primer.com', 'telefon': '060', 'uloga': 'vlasnik',
            'password1': 'TajnaLoz123', 'password2': 'TajnaLoz123'})
        self.assertEqual(r.status_code, 200)  # ostaje na formi
        self.assertFalse(User.objects.filter(username='drugi').exists())


class PrijavaTest(TestCase):
    """Testovi prijave i odjave (SSU 5.1.2)."""

    def setUp(self):
        kreiraj('milan', 'vlasnik')

    def test_uspesna_prijava(self):
        r = self.client.post(reverse('prijava'),
                             {'username': 'milan', 'password': 'lozinka123'})
        self.assertEqual(r.status_code, 302)
        self.assertRedirects(r, reverse('kontrolna_tabla'))

    def test_pogresna_lozinka(self):
        r = self.client.post(reverse('prijava'),
                             {'username': 'milan', 'password': 'pogresna'})
        self.assertEqual(r.status_code, 200)  # ostaje na formi

    def test_blokiran_nalog(self):
        """Blokiran korisnik ne može da se prijavi."""
        k = Korisnik.objects.get(email='milan@primer.com')
        k.status = 'blokiran'
        k.save()
        r = self.client.post(reverse('prijava'),
                             {'username': 'milan', 'password': 'lozinka123'})
        self.assertEqual(r.status_code, 200)

    def test_odjava(self):
        self.client.login(username='milan', password='lozinka123')
        r = self.client.get(reverse('odjava'))
        self.assertEqual(r.status_code, 302)


class PristupTest(TestCase):
    """Testovi kontrole pristupa (prijava i uloge, SSU 5.1.4)."""

    def setUp(self):
        kreiraj('milan', 'vlasnik')
        kreiraj('mina', 'cuvar')

    def test_kontrolna_tabla_zahteva_prijavu(self):
        r = self.client.get(reverse('kontrolna_tabla'))
        self.assertEqual(r.status_code, 302)  # redirect na prijavu

    def test_psi_samo_vlasnik(self):
        """Čuvar nema pristup listi pasa (uloga vlasnik)."""
        self.client.login(username='mina', password='lozinka123')
        self.assertEqual(self.client.get(reverse('psi_lista')).status_code, 403)

    def test_primljeni_zahtevi_samo_cuvar(self):
        """Vlasnik nema pristup primljenim zahtevima (uloga čuvar)."""
        self.client.login(username='milan', password='lozinka123')
        self.assertEqual(self.client.get(reverse('zahtevi_primljeni')).status_code, 403)


class PsiTest(TestCase):
    """Testovi upravljanja psima (SSU 5.2)."""

    def setUp(self):
        self.vlasnik = kreiraj('milan', 'vlasnik')
        self.client.login(username='milan', password='lozinka123')

    def test_dodavanje_psa(self):
        r = self.client.post(reverse('pas_dodaj'),
                             {'ime': 'Reks', 'rasa': 'Ovčar', 'starost_god': 3})
        self.assertEqual(r.status_code, 302)
        self.assertTrue(Pas.objects.filter(ime='Reks', vlasnik=self.vlasnik).exists())

    def test_brisanje_psa(self):
        pas = Pas.objects.create(vlasnik=self.vlasnik, ime='Bela')
        r = self.client.post(reverse('pas_brisanje', args=[pas.pas_id]))
        self.assertEqual(r.status_code, 302)
        self.assertFalse(Pas.objects.filter(pk=pas.pas_id).exists())

    def test_lista_pasa_200(self):
        Pas.objects.create(vlasnik=self.vlasnik, ime='Reks')
        r = self.client.get(reverse('psi_lista'))
        self.assertEqual(r.status_code, 200)
        self.assertContains(r, 'Reks')


class CuvariTest(TestCase):
    """Testovi pretrage i pregleda čuvara (SSU 5.3)."""

    def setUp(self):
        self.cuvar = kreiraj('mina', 'cuvar', 'Mina', 'Kostić')
        ProfilCuvara.objects.create(korisnik=self.cuvar, grad='Beograd',
                                    cena_po_danu=1500, dostupan=True)
        self.cuvar2 = kreiraj('petar', 'cuvar', 'Petar', 'Marić')
        ProfilCuvara.objects.create(korisnik=self.cuvar2, grad='Novi Sad',
                                    cena_po_danu=1000, dostupan=True)

    def test_lista_cuvara(self):
        r = self.client.get(reverse('cuvari'))
        self.assertEqual(r.status_code, 200)

    def test_ajax_filtriranje_po_gradu(self):
        """AJAX pretraga vraća JSON i filtrira po gradu (SSU 5.3.2)."""
        r = self.client.get(reverse('cuvari_ajax'), {'grad': 'Beograd'})
        self.assertEqual(r.status_code, 200)
        data = r.json()
        self.assertIn('html', data)
        self.assertEqual(data['broj'], 1)
        self.assertIn('Beograd', data['html'])

    def test_detalji_cuvara(self):
        r = self.client.get(reverse('cuvar_detalji', args=[self.cuvar.korisnik_id]))
        self.assertEqual(r.status_code, 200)

    def test_detalji_za_nevalidnog_cuvara(self):
        """Detalji za korisnika koji nije čuvar vraćaju 404."""
        vlasnik = kreiraj('milan', 'vlasnik')
        r = self.client.get(reverse('cuvar_detalji', args=[vlasnik.korisnik_id]))
        self.assertEqual(r.status_code, 404)


class ZahteviTest(TestCase):
    """Testovi zahteva za čuvanje (SSU 5.4)."""

    def setUp(self):
        self.vlasnik = kreiraj('milan', 'vlasnik')
        self.cuvar = kreiraj('mina', 'cuvar')
        ProfilCuvara.objects.create(korisnik=self.cuvar, grad='Beograd', dostupan=True)
        self.pas = Pas.objects.create(vlasnik=self.vlasnik, ime='Reks')

    def test_slanje_zahteva_kreira_zahtev_i_notifikaciju(self):
        """Slanje zahteva kreira zahtev i notifikaciju čuvaru (SSU 5.4.1)."""
        self.client.login(username='milan', password='lozinka123')
        d = timezone.localdate()
        r = self.client.post(reverse('zahtev_novi', args=[self.cuvar.korisnik_id]), {
            'pas': self.pas.pas_id, 'datum_od': d + timedelta(days=2),
            'datum_do': d + timedelta(days=4), 'napomena': 'Test'})
        self.assertEqual(r.status_code, 302)
        self.assertTrue(ZahtevZaCuvanje.objects.filter(
            vlasnik=self.vlasnik, cuvar=self.cuvar).exists())
        self.assertTrue(Notifikacija.objects.filter(
            primalac=self.cuvar, tip='novi_zahtev').exists())

    def test_slanje_bez_pasa_preusmerava(self):
        """Vlasnik bez pasa se preusmerava na dodavanje psa."""
        prazan = kreiraj('jovana', 'vlasnik')
        self.client.login(username='jovana', password='lozinka123')
        r = self.client.get(reverse('zahtev_novi', args=[self.cuvar.korisnik_id]))
        self.assertEqual(r.status_code, 302)

    def test_ajax_prihvatanje_zahteva(self):
        """Čuvar prihvata zahtev preko AJAX-a; menja se status i šalje notifikacija."""
        sad = timezone.now()
        z = ZahtevZaCuvanje.objects.create(
            vlasnik=self.vlasnik, cuvar=self.cuvar, pas=self.pas,
            datum_od=timezone.localdate(), datum_do=timezone.localdate(),
            status='na_cekanju', datum_kreiranja=sad, datum_azuriranja=sad)
        self.client.login(username='mina', password='lozinka123')
        r = self.client.post(reverse('zahtev_obrada', args=[z.zahtev_id]),
                             {'odluka': 'prihvati'})
        self.assertEqual(r.status_code, 200)
        self.assertTrue(r.json()['ok'])
        z.refresh_from_db()
        self.assertEqual(z.status, 'prihvacen')
        self.assertTrue(Notifikacija.objects.filter(
            primalac=self.vlasnik, tip='zahtev_prihvacen').exists())

    def test_ajax_obrada_vec_obradjenog(self):
        """Obrada već obrađenog zahteva vraća grešku 400."""
        sad = timezone.now()
        z = ZahtevZaCuvanje.objects.create(
            vlasnik=self.vlasnik, cuvar=self.cuvar, pas=self.pas,
            datum_od=timezone.localdate(), datum_do=timezone.localdate(),
            status='prihvacen', datum_kreiranja=sad, datum_azuriranja=sad)
        self.client.login(username='mina', password='lozinka123')
        r = self.client.post(reverse('zahtev_obrada', args=[z.zahtev_id]),
                             {'odluka': 'odbij'})
        self.assertEqual(r.status_code, 400)


class NotifikacijeTest(TestCase):
    """Testovi notifikacija (SSU 5.5.3)."""

    def setUp(self):
        self.vlasnik = kreiraj('milan', 'vlasnik')

    def test_pregled_oznacava_procitane(self):
        """Otvaranje notifikacija ih označava kao pročitane."""
        Notifikacija.objects.create(primalac=self.vlasnik, tip='novi_zahtev',
                                    poruka='Test', procitana=False,
                                    datum_slanja=timezone.now())
        self.client.login(username='milan', password='lozinka123')
        r = self.client.get(reverse('notifikacije'))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(Notifikacija.objects.filter(
            primalac=self.vlasnik, procitana=False).count(), 0)
