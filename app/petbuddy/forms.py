# =============================================================================
#  PetBuddy — SI3PSI, Tim A² Autor: Nastasijević Anđela, 2021/0599

#  forms.py — Django forme za slučajeve korišćenja 5.1–5.4.
#             Registracija i prijava koriste ugrađene Django forme
#             (UserCreationForm, AuthenticationForm), kako je rađeno na vežbama.
# =============================================================================
"""Forme sistema PetBuddy sa validacijom i Bootstrap stilizovanjem."""

from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User

from .models import Korisnik, Pas, ProfilCuvara, ZahtevZaCuvanje


def _bootstrap(fields):
    """Dodaje Bootstrap CSS klase svim poljima forme.

    Vraća: None (menja widget-e na licu mesta).
    """
    for f in fields.values():
        stara = f.widget.attrs.get('class', '')
        if isinstance(f.widget, forms.CheckboxInput):
            f.widget.attrs['class'] = (stara + ' form-check-input').strip()
        elif isinstance(f.widget, forms.Select):
            f.widget.attrs['class'] = (stara + ' form-select').strip()
        else:
            f.widget.attrs['class'] = (stara + ' form-control').strip()


# =============================================================================
#  5.1.1 — Registracija novog korisnika
# =============================================================================
class RegistracijaForm(UserCreationForm):
    """Forma za registraciju; proširuje UserCreationForm dodatnim poljima.

    Kreira Django korisnika (username + lozinka) i dopunske podatke profila
    (ime, prezime, email, telefon, uloga) koji se čuvaju u tabelu KORISNIK.
    """

    ime = forms.CharField(label='Ime', max_length=50)
    prezime = forms.CharField(label='Prezime', max_length=50)
    email = forms.EmailField(label='Email', max_length=100)
    telefon = forms.CharField(label='Telefon', max_length=20, required=False)
    uloga = forms.ChoiceField(label='Uloga', choices=[
        ('vlasnik', 'Vlasnik psa'), ('cuvar', 'Čuvar pasa')])

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ['username', 'ime', 'prezime', 'email', 'telefon', 'uloga']

    def __init__(self, *args, **kwargs):
        """Inicijalizuje formu i primenjuje Bootstrap stil na sva polja."""
        super().__init__(*args, **kwargs)
        _bootstrap(self.fields)

    def clean_email(self):
        """Validira da email adresa nije već zauzeta (SSU 5.1.1).

        Vraća: normalizovanu email adresu (string).
        """
        email = self.cleaned_data['email'].lower().strip()
        if Korisnik.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Korisnik sa tom email adresom već postoji.')
        return email

    def save(self, commit=True):
        """Kreira Django korisnika i pripadajući profil (tabela KORISNIK).

        Vraća: instancu kreiranog Korisnik profila.
        """
        from django.utils import timezone
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['ime']
        user.last_name = self.cleaned_data['prezime']
        if commit:
            user.save()
        korisnik = Korisnik.objects.create(
            user=user,
            ime=self.cleaned_data['ime'],
            prezime=self.cleaned_data['prezime'],
            email=self.cleaned_data['email'],
            telefon=self.cleaned_data.get('telefon', ''),
            uloga=self.cleaned_data['uloga'],
            status='aktivan',
            datum_registracije=timezone.now())
        return korisnik


# =============================================================================
#  5.1.2 — Prijava korisnika (korisničko ime + lozinka)
# =============================================================================
class PrijavaForm(AuthenticationForm):
    """Forma za prijavu korisničkim imenom i lozinkom (AuthenticationForm)."""

    def __init__(self, *args, **kwargs):
        """Inicijalizuje formu i primenjuje Bootstrap stil."""
        super().__init__(*args, **kwargs)
        _bootstrap(self.fields)


# =============================================================================
#  5.1.3 — Izmena korisničkog profila
# =============================================================================
class KorisnikProfilForm(forms.ModelForm):
    """Forma za izmenu osnovnih podataka korisnika (ime, prezime, telefon)."""

    class Meta:
        model = Korisnik
        fields = ['ime', 'prezime', 'telefon']

    def __init__(self, *args, **kwargs):
        """Inicijalizuje formu i primenjuje Bootstrap stil."""
        super().__init__(*args, **kwargs)
        _bootstrap(self.fields)


# =============================================================================
#  5.1.3 / 5.3 — Izmena profila čuvara
# =============================================================================
class ProfilCuvaraForm(forms.ModelForm):
    """Forma za uređivanje profila čuvara (lokacija, cena, iskustvo, dostupnost)."""

    class Meta:
        model = ProfilCuvara
        fields = ['grad', 'opstina', 'opis', 'cena_po_danu',
                  'iskustvo_god', 'posebne_potrebe', 'dostupan']
        widgets = {'opis': forms.Textarea(attrs={'rows': 4})}

    def __init__(self, *args, **kwargs):
        """Inicijalizuje formu i primenjuje Bootstrap stil."""
        super().__init__(*args, **kwargs)
        _bootstrap(self.fields)


# =============================================================================
#  5.2.1 / 5.2.2 — Unos i izmena podataka o psu
# =============================================================================
class PasForm(forms.ModelForm):
    """Forma za unos i izmenu podataka o psu."""

    class Meta:
        model = Pas
        fields = ['ime', 'rasa', 'starost_god', 'posebne_potrebe', 'napomena']
        widgets = {
            'posebne_potrebe': forms.Textarea(attrs={'rows': 2}),
            'napomena': forms.Textarea(attrs={'rows': 2}),
        }

    def __init__(self, *args, **kwargs):
        """Inicijalizuje formu i primenjuje Bootstrap stil."""
        super().__init__(*args, **kwargs)
        _bootstrap(self.fields)

    def clean_starost_god(self):
        """Validira da starost psa nije negativna.

        Vraća: unetu vrednost (int ili None).
        """
        starost = self.cleaned_data.get('starost_god')
        if starost is not None and starost < 0:
            raise forms.ValidationError('Starost ne može biti negativna.')
        return starost


# =============================================================================
#  5.4.1 — Slanje zahteva za čuvanje
# =============================================================================
class ZahtevForm(forms.ModelForm):
    """Forma za slanje zahteva čuvaru; lista pasa ograničena na pse vlasnika."""

    class Meta:
        model = ZahtevZaCuvanje
        fields = ['pas', 'datum_od', 'datum_do', 'napomena']
        widgets = {
            'datum_od': forms.DateInput(attrs={'type': 'date'}),
            'datum_do': forms.DateInput(attrs={'type': 'date'}),
            'napomena': forms.Textarea(attrs={'rows': 3}),
        }

    def __init__(self, *args, vlasnik=None, **kwargs):
        """Inicijalizuje formu; parametar `vlasnik` filtrira listu pasa."""
        super().__init__(*args, **kwargs)
        if vlasnik is not None:
            self.fields['pas'].queryset = Pas.objects.filter(vlasnik=vlasnik)
            self.fields['pas'].empty_label = '— izaberite psa —'
        _bootstrap(self.fields)

    def clean(self):
        """Validira ispravnost perioda čuvanja.

        Vraća: rečnik očišćenih podataka forme.
        """
        from django.utils import timezone
        cleaned = super().clean()
        od, do = cleaned.get('datum_od'), cleaned.get('datum_do')
        if od and od < timezone.localdate():
            self.add_error('datum_od', 'Datum početka ne može biti u prošlosti.')
        if od and do and do < od:
            self.add_error('datum_do', 'Datum kraja ne može biti pre datuma početka.')
        return cleaned
