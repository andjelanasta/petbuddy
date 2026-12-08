# =============================================================================
#  PetBuddy — SI3PSI, Tim A² Autori: Nastasijević Anđela 2021/0599 (5.1–5.4), Đorđević Anastasija 2021/0586 (5.5–5.8)

#  models.py — modeli dobijeni iz MySQL baze (izrađene u MySQL Workbench-u)
#              komandom `python manage.py inspectdb`. Sve tabele su označene sa
#              `managed = False` jer njima upravlja baza (Workbench / SQL skript),
#              a ne Django migracije. Autentifikaciju obavlja ugrađeni Django
#              model `User`, dok je model Korisnik (tabela KORISNIK) njegov
#              prošireni profil (OneToOne, kao UserProfile sa vežbi).
# =============================================================================
"""ORM modeli sistema PetBuddy (managed=False, baza iz MySQL Workbench-a)."""

from django.contrib.auth.models import User
from django.db import models


# =============================================================================
#  KORISNIK  — prošireni profil Django korisnika (slučaj korišćenja 5.1)
# =============================================================================
class Korisnik(models.Model):
    """Prošireni profil korisnika povezan 1:1 sa Django modelom User.

    Django `User` čuva korisničko ime i lozinku (autentifikacija), a tabela
    KORISNIK dodatne podatke: ime, prezime, telefon, ulogu i status. Uloga
    određuje kojim funkcionalnostima korisnik pristupa (SSU 5.1.4).
    """

    ULOGA_IZBOR = [
        ('vlasnik', 'Vlasnik'),
        ('cuvar', 'Čuvar'),
        ('moderator', 'Moderator'),
        ('administrator', 'Administrator'),
    ]
    STATUS_IZBOR = [
        ('aktivan', 'Aktivan'),
        ('blokiran', 'Blokiran'),
        ('obrisan', 'Obrisan'),
    ]

    korisnik_id = models.AutoField(primary_key=True, db_column='korisnik_id')
    # Veza ka Django korisniku (autentifikacija). db_column='user_id'.
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True,
                                db_column='user_id', db_constraint=False,
                                related_name='korisnik')
    ime = models.CharField(max_length=50, db_column='ime')
    prezime = models.CharField(max_length=50, db_column='prezime')
    email = models.CharField(max_length=100, db_column='email')
    telefon = models.CharField(max_length=20, blank=True, null=True, db_column='telefon')
    uloga = models.CharField(max_length=15, choices=ULOGA_IZBOR,
                             default='vlasnik', db_column='uloga')
    status = models.CharField(max_length=10, choices=STATUS_IZBOR,
                              default='aktivan', db_column='status')
    datum_registracije = models.DateTimeField(db_column='datum_registracije')

    class Meta:
        managed = False
        db_table = 'KORISNIK'
        verbose_name = 'Korisnik'
        verbose_name_plural = 'Korisnici'

    def __str__(self):
        """Vraća prikaz: 'Ime Prezime (uloga)'."""
        return f'{self.ime} {self.prezime} ({self.get_uloga_display()})'

    @property
    def pun_naziv(self):
        """Vraća puno ime i prezime korisnika."""
        return f'{self.ime} {self.prezime}'

    @property
    def je_vlasnik(self):
        """Vraća True ako je korisnik vlasnik."""
        return self.uloga == 'vlasnik'

    @property
    def je_cuvar(self):
        """Vraća True ako je korisnik čuvar."""
        return self.uloga == 'cuvar'

    @property
    def je_moderator(self):
        """Vraća True ako je korisnik moderator."""
        return self.uloga == 'moderator'

    @property
    def je_administrator(self):
        """Vraća True ako je korisnik administrator."""
        return self.uloga == 'administrator'


# =============================================================================
#  PROFIL_CUVARA  (slučaj korišćenja 5.1.3 / 5.3)
# =============================================================================
class ProfilCuvara(models.Model):
    """Prošireni podaci o čuvaru (lokacija, cena, iskustvo, dostupnost).

    Koristi se u pretrazi čuvara (5.3). Svaki čuvar ima jedan profil.
    """

    profil_id = models.AutoField(primary_key=True, db_column='profil_id')
    korisnik = models.OneToOneField(Korisnik, on_delete=models.CASCADE,
                                    db_column='korisnik_id', related_name='profil_cuvara')
    grad = models.CharField(max_length=100, db_column='grad')
    opstina = models.CharField(max_length=100, blank=True, null=True, db_column='opstina')
    opis = models.TextField(blank=True, null=True, db_column='opis')
    cena_po_danu = models.DecimalField(max_digits=8, decimal_places=2, blank=True,
                                       null=True, db_column='cena_po_danu')
    iskustvo_god = models.SmallIntegerField(blank=True, null=True, db_column='iskustvo_god')
    posebne_potrebe = models.BooleanField(default=False, db_column='posebne_potrebe')
    dostupan = models.BooleanField(default=True, db_column='dostupan')

    class Meta:
        managed = False
        db_table = 'PROFIL_CUVARA'
        verbose_name = 'Profil čuvara'
        verbose_name_plural = 'Profili čuvara'

    def __str__(self):
        """Vraća prikaz: 'Ime Prezime — Grad'."""
        return f'{self.korisnik.pun_naziv} — {self.grad}'

    @property
    def prosecna_ocena(self):
        """Vraća prosečnu ocenu čuvara (float na 1 decimalu) ili None."""
        agg = self.korisnik.ocene_kao_cuvar.aggregate(models.Avg('ocena'))
        prosek = agg['ocena__avg']
        return round(prosek, 1) if prosek is not None else None

    @property
    def broj_ocena(self):
        """Vraća ukupan broj ocena čuvara."""
        return self.korisnik.ocene_kao_cuvar.count()


# =============================================================================
#  PAS  (slučaj korišćenja 5.2)
# =============================================================================
class Pas(models.Model):
    """Pas registrovan od strane vlasnika (tabela PAS)."""

    pas_id = models.AutoField(primary_key=True, db_column='pas_id')
    vlasnik = models.ForeignKey(Korisnik, on_delete=models.CASCADE,
                                db_column='vlasnik_id', related_name='psi')
    ime = models.CharField(max_length=50, db_column='ime')
    rasa = models.CharField(max_length=100, blank=True, null=True, db_column='rasa')
    starost_god = models.SmallIntegerField(blank=True, null=True, db_column='starost_god')
    posebne_potrebe = models.TextField(blank=True, null=True, db_column='posebne_potrebe')
    napomena = models.TextField(blank=True, null=True, db_column='napomena')

    class Meta:
        managed = False
        db_table = 'PAS'
        verbose_name = 'Pas'
        verbose_name_plural = 'Psi'

    def __str__(self):
        """Vraća prikaz psa: 'Ime (rasa)'."""
        return f'{self.ime} ({self.rasa})' if self.rasa else self.ime

    @property
    def ima_posebne_potrebe(self):
        """Vraća True ako pas ima unete posebne potrebe."""
        return bool(self.posebne_potrebe and self.posebne_potrebe.strip())


# =============================================================================
#  ZAHTEV_ZA_CUVANJE  (slučaj korišćenja 5.4)
# =============================================================================
class ZahtevZaCuvanje(models.Model):
    """Zahtev vlasnika čuvaru za čuvanje psa (tabela ZAHTEV_ZA_CUVANJE)."""

    STATUS_IZBOR = [
        ('na_cekanju', 'Na čekanju'),
        ('prihvacen', 'Prihvaćen'),
        ('odbijen', 'Odbijen'),
    ]

    zahtev_id = models.AutoField(primary_key=True, db_column='zahtev_id')
    vlasnik = models.ForeignKey(Korisnik, on_delete=models.CASCADE,
                                db_column='vlasnik_id', related_name='zahtevi_kao_vlasnik')
    cuvar = models.ForeignKey(Korisnik, on_delete=models.CASCADE,
                              db_column='cuvar_id', related_name='zahtevi_kao_cuvar')
    pas = models.ForeignKey(Pas, on_delete=models.CASCADE,
                            db_column='pas_id', related_name='zahtevi')
    datum_od = models.DateField(db_column='datum_od')
    datum_do = models.DateField(db_column='datum_do')
    status = models.CharField(max_length=12, choices=STATUS_IZBOR,
                              default='na_cekanju', db_column='status')
    napomena = models.TextField(blank=True, null=True, db_column='napomena')
    datum_kreiranja = models.DateTimeField(db_column='datum_kreiranja')
    datum_azuriranja = models.DateTimeField(db_column='datum_azuriranja')

    class Meta:
        managed = False
        db_table = 'ZAHTEV_ZA_CUVANJE'
        verbose_name = 'Zahtev za čuvanje'
        verbose_name_plural = 'Zahtevi za čuvanje'
        ordering = ['-datum_kreiranja']

    def __str__(self):
        """Vraća prikaz: 'Pas → Čuvar (status)'."""
        return f'{self.pas.ime} → {self.cuvar.pun_naziv} ({self.get_status_display()})'

    @property
    def broj_dana(self):
        """Vraća broj dana perioda čuvanja (uključivo obе granice)."""
        return (self.datum_do - self.datum_od).days + 1


# =============================================================================
#  Modeli za deo 5.5–5.8 (definisani radi integriteta; koristi ih tim)
# =============================================================================
class Aktivnost(models.Model):
    """Aktivnost koju čuvar beleži tokom čuvanja psa (tabela AKTIVNOST)."""

    TIP_IZBOR = [('setnja', 'Šetnja'), ('hranjenje', 'Hranjenje'),
                 ('kupanje', 'Kupanje'), ('veterinar', 'Veterinar'),
                 ('igra', 'Igra'), ('ostalo', 'Ostalo')]

    aktivnost_id = models.AutoField(primary_key=True, db_column='aktivnost_id')
    zahtev = models.ForeignKey(ZahtevZaCuvanje, on_delete=models.CASCADE,
                               db_column='zahtev_id', related_name='aktivnosti')
    tip = models.CharField(max_length=12, choices=TIP_IZBOR, db_column='tip')
    datum_vreme = models.DateTimeField(db_column='datum_vreme')
    opis = models.TextField(blank=True, null=True, db_column='opis')
    datum_unosa = models.DateTimeField(db_column='datum_unosa')

    class Meta:
        managed = False
        db_table = 'AKTIVNOST'
        ordering = ['-datum_vreme']

    def __str__(self):
        return f'{self.get_tip_display()} — {self.datum_vreme:%d.%m.%Y %H:%M}'


class OcenaIKomentar(models.Model):
    """Ocena i komentar vlasnika o čuvaru (tabela OCENA_I_KOMENTAR)."""

    ocena_id = models.AutoField(primary_key=True, db_column='ocena_id')
    zahtev = models.OneToOneField(ZahtevZaCuvanje, on_delete=models.CASCADE,
                                  db_column='zahtev_id', related_name='ocena')
    vlasnik = models.ForeignKey(Korisnik, on_delete=models.CASCADE,
                                db_column='vlasnik_id', related_name='ocene_kao_vlasnik')
    cuvar = models.ForeignKey(Korisnik, on_delete=models.CASCADE,
                              db_column='cuvar_id', related_name='ocene_kao_cuvar')
    ocena = models.PositiveSmallIntegerField(db_column='ocena')
    komentar = models.TextField(blank=True, null=True, db_column='komentar')
    datum_kreiranja = models.DateTimeField(db_column='datum_kreiranja')

    class Meta:
        managed = False
        db_table = 'OCENA_I_KOMENTAR'
        ordering = ['-datum_kreiranja']

    def __str__(self):
        return f'{self.ocena}/5 — {self.cuvar.pun_naziv}'


class PrijavaSadrzaja(models.Model):
    """Prijava neprimerenog sadržaja (tabela PRIJAVA_SADRZAJA)."""

    STATUS_IZBOR = [('na_cekanju', 'Na čekanju'), ('razmatrana', 'Razmatrana'),
                    ('uklonjena', 'Uklonjena'), ('odbijena', 'Odbijena')]

    prijava_id = models.AutoField(primary_key=True, db_column='prijava_id')
    podnosilac = models.ForeignKey(Korisnik, on_delete=models.CASCADE,
                                   db_column='podnosilac_id', related_name='prijave')
    ocena = models.ForeignKey(OcenaIKomentar, on_delete=models.CASCADE,
                              db_column='ocena_id', related_name='prijave')
    razlog = models.CharField(max_length=255, db_column='razlog')
    opis = models.TextField(blank=True, null=True, db_column='opis')
    status = models.CharField(max_length=12, choices=STATUS_IZBOR,
                              default='na_cekanju', db_column='status')
    datum_prijave = models.DateTimeField(db_column='datum_prijave')
    moderator = models.ForeignKey(Korisnik, on_delete=models.SET_NULL, null=True,
                                  blank=True, db_column='moderator_id',
                                  related_name='obradjene_prijave')
    datum_obrade = models.DateTimeField(blank=True, null=True, db_column='datum_obrade')

    class Meta:
        managed = False
        db_table = 'PRIJAVA_SADRZAJA'
        ordering = ['-datum_prijave']

    def __str__(self):
        return f'Prijava #{self.prijava_id} ({self.get_status_display()})'


class Notifikacija(models.Model):
    """Sistemsko obaveštenje korisniku (tabela NOTIFIKACIJA)."""

    TIP_IZBOR = [('nova_aktivnost', 'Nova aktivnost'),
                 ('zahtev_prihvacen', 'Zahtev prihvaćen'),
                 ('zahtev_odbijen', 'Zahtev odbijen'),
                 ('nova_ocena', 'Nova ocena'), ('novi_zahtev', 'Novi zahtev'),
                 ('prijava_obradjena', 'Prijava obrađena')]

    notifikacija_id = models.AutoField(primary_key=True, db_column='notifikacija_id')
    primalac = models.ForeignKey(Korisnik, on_delete=models.CASCADE,
                                 db_column='primalac_id', related_name='notifikacije')
    tip = models.CharField(max_length=20, choices=TIP_IZBOR, db_column='tip')
    poruka = models.TextField(db_column='poruka')
    procitana = models.BooleanField(default=False, db_column='procitana')
    datum_slanja = models.DateTimeField(db_column='datum_slanja')

    class Meta:
        managed = False
        db_table = 'NOTIFIKACIJA'
        ordering = ['-datum_slanja']

    def __str__(self):
        return f'{self.get_tip_display()} → {self.primalac.pun_naziv}'
