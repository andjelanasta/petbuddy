# =============================================================================
#  PetBuddy — SI3PSI, Tim A² Autor: Nastasijević Anđela, 2021/0599

#  views.py — pogledi (kontroleri) za slučajeve korišćenja 5.1–5.4.
#             Autentifikacija koristi ugrađeni Django sistem (authenticate,
#             login, logout, @login_required, AuthenticationForm) kako je
#             rađeno na vežbama. Domenski podaci se dohvataju preko profila
#             (model Korisnik, tabela KORISNIK).
#
#             Dinamičko osvežavanje (AJAX) demonstrirano je u pogledima
#             `cuvari_ajax` (5.3) i `zahtev_obrada` (5.4.3).
# =============================================================================
"""Pogledi sistema PetBuddy za deo 5.1–5.4 (autor: Anđela)."""

from functools import wraps

from django.contrib import messages
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.db.models import Avg, Count, Q
from django.http import HttpResponseForbidden, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.template.loader import render_to_string
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import (KorisnikProfilForm, PasForm, PrijavaForm, ProfilCuvaraForm,
                    RegistracijaForm, ZahtevForm)
from .models import Korisnik, Notifikacija, Pas, ProfilCuvara, ZahtevZaCuvanje


def get_profil(request):
    """Vraća profil (Korisnik) prijavljenog Django korisnika, ili None.

    Vraća: instancu Korisnik ili None ako profil ne postoji.
    """
    if not request.user.is_authenticated:
        return None
    return Korisnik.objects.filter(user=request.user).first()


def uloga_potrebna(*uloge):
    """Dekorator koji dozvoljava pristup samo korisnicima navedenih uloga (SSU 5.1.4).

    Vraća: dekorator koji obavija view funkciju; nedozvoljenoj ulozi vraća 403.
    """
    def dekorator(view_func):
        @wraps(view_func)
        @login_required
        def _obavijeno(request, *args, **kwargs):
            profil = get_profil(request)
            if profil is None or profil.uloga not in uloge:
                return HttpResponseForbidden('Nemate dozvolu za pristup ovoj stranici.')
            return view_func(request, *args, **kwargs)
        return _obavijeno
    return dekorator


# =============================================================================
#  Početna strana
# =============================================================================
def pocetna(request):
    """Prikazuje početnu stranu sa istaknutim (najbolje ocenjenim) čuvarima.

    Vraća: HttpResponse sa šablonom pocetna.html.
    """
    istaknuti = (ProfilCuvara.objects
                 .filter(dostupan=True, korisnik__status='aktivan')
                 .annotate(prosek=Avg('korisnik__ocene_kao_cuvar__ocena'))
                 .order_by('-prosek')[:3])
    return render(request, 'petbuddy/pocetna.html', {'istaknuti': istaknuti})


# =============================================================================
#  5.1.1 — Registracija
# =============================================================================
def registracija(request):
    """Obrađuje registraciju novog korisnika (GET forma, POST snimanje).

    Kreira Django korisnika i profil (KORISNIK), zatim preusmerava na prijavu.

    Vraća: HttpResponse (forma ili redirekcija).
    """
    if request.user.is_authenticated:
        return redirect('pocetna')
    if request.method == 'POST':
        form = RegistracijaForm(request.POST)
        if form.is_valid():
            korisnik = form.save()
            if korisnik.je_cuvar:
                ProfilCuvara.objects.create(korisnik=korisnik, grad='')
            messages.success(request,
                             'Registracija je uspešno završena. Možete se prijaviti.')
            return redirect('prijava')
        messages.error(request, 'Molimo ispravite greške u formi.')
    else:
        form = RegistracijaForm()
    return render(request, 'petbuddy/registracija.html', {'form': form})


# =============================================================================
#  5.1.2 — Prijava i odjava
# =============================================================================
def prijava(request):
    """Obrađuje prijavu korisnika korisničkim imenom i lozinkom.

    Blokiranim/obrisanim nalozima onemogućava pristup.

    Vraća: HttpResponse (forma ili redirekcija na kontrolnu tablu).
    """
    if request.user.is_authenticated:
        return redirect('pocetna')
    if request.method == 'POST':
        form = PrijavaForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            profil = Korisnik.objects.filter(user=user).first()
            if profil is not None and profil.status != 'aktivan':
                messages.error(request,
                               'Vaš nalog je blokiran ili obrisan. Obratite se administratoru.')
            else:
                login(request, user)
                messages.success(request, f'Dobrodošli, {user.username}!')
                return redirect('kontrolna_tabla')
        else:
            messages.error(request, 'Neispravno korisničko ime ili lozinka.')
    else:
        form = PrijavaForm(request)
    return render(request, 'petbuddy/prijava.html', {'form': form})


@login_required
def odjava(request):
    """Odjavljuje trenutno prijavljenog korisnika.

    Vraća: redirekciju na početnu stranu.
    """
    logout(request)
    messages.info(request, 'Uspešno ste se odjavili.')
    return redirect('pocetna')


# =============================================================================
#  5.1.4 — Kontrolna tabla (sadržaj zavisi od uloge)
# =============================================================================
@login_required
def kontrolna_tabla(request):
    """Prikazuje kontrolnu tablu prilagođenu ulozi prijavljenog korisnika.

    Vraća: HttpResponse sa šablonom kontrolna_tabla.html.
    """
    profil = get_profil(request)
    if profil is None:
        # Django superkorisnik bez profila -> Django administracija.
        return redirect('admin:index')

    kontekst = {}
    if profil.je_vlasnik:
        kontekst['psi'] = profil.psi.all()
        kontekst['zahtevi'] = profil.zahtevi_kao_vlasnik.select_related('cuvar', 'pas')[:5]
    elif profil.je_cuvar:
        kontekst['profil_cuvara'] = ProfilCuvara.objects.filter(korisnik=profil).first()
        kontekst['zahtevi'] = (profil.zahtevi_kao_cuvar
                               .select_related('vlasnik', 'pas')
                               .filter(status='na_cekanju')[:5])
        kontekst['broj_na_cekanju'] = profil.zahtevi_kao_cuvar.filter(
            status='na_cekanju').count()
    elif profil.je_administrator:
        return redirect('admin:index')
    return render(request, 'petbuddy/kontrolna_tabla.html', kontekst)


# =============================================================================
#  5.1.3 — Izmena profila
# =============================================================================
@login_required
def profil(request):
    """Prikazuje i omogućava izmenu korisničkog profila (i profila čuvara).

    Vraća: HttpResponse sa šablonom profil.html.
    """
    p = get_profil(request)
    if p is None:
        messages.error(request, 'Vaš nalog nema pridružen profil.')
        return redirect('pocetna')

    profil_cuvara = None
    if p.je_cuvar:
        profil_cuvara = ProfilCuvara.objects.filter(korisnik=p).first()
        if profil_cuvara is None:
            profil_cuvara = ProfilCuvara.objects.create(korisnik=p, grad='')

    if request.method == 'POST':
        korisnik_form = KorisnikProfilForm(request.POST, instance=p)
        cuvar_form = (ProfilCuvaraForm(request.POST, instance=profil_cuvara)
                      if p.je_cuvar else None)
        if korisnik_form.is_valid() and (cuvar_form is None or cuvar_form.is_valid()):
            korisnik_form.save()
            if cuvar_form:
                cuvar_form.save()
            messages.success(request, 'Profil je uspešno ažuriran.')
            return redirect('profil')
        messages.error(request, 'Molimo ispravite greške u formi.')
    else:
        korisnik_form = KorisnikProfilForm(instance=p)
        cuvar_form = ProfilCuvaraForm(instance=profil_cuvara) if p.je_cuvar else None

    return render(request, 'petbuddy/profil.html', {
        'korisnik_form': korisnik_form, 'cuvar_form': cuvar_form,
    })


# =============================================================================
#  5.2 — Upravljanje psima (vlasnik)
# =============================================================================
@uloga_potrebna('vlasnik')
def psi_lista(request):
    """Prikazuje sve pse prijavljenog vlasnika (SSU 5.2.3).

    Vraća: HttpResponse sa šablonom psi_lista.html.
    """
    psi = get_profil(request).psi.all()
    return render(request, 'petbuddy/psi_lista.html', {'psi': psi})


@uloga_potrebna('vlasnik')
def pas_dodaj(request):
    """Omogućava vlasniku unos novog psa (SSU 5.2.1).

    Vraća: HttpResponse (forma) ili redirekciju na listu pasa.
    """
    if request.method == 'POST':
        form = PasForm(request.POST)
        if form.is_valid():
            pas = form.save(commit=False)
            pas.vlasnik = get_profil(request)
            pas.save()
            messages.success(request, f'Pas „{pas.ime}“ je uspešno dodat.')
            return redirect('psi_lista')
    else:
        form = PasForm()
    return render(request, 'petbuddy/pas_forma.html', {'form': form, 'novi': True})


@uloga_potrebna('vlasnik')
def pas_izmena(request, pas_id):
    """Omogućava vlasniku izmenu podataka o psu (SSU 5.2.2).

    Vraća: HttpResponse (forma) ili redirekciju na listu pasa.
    """
    pas = get_object_or_404(Pas, pk=pas_id, vlasnik=get_profil(request))
    if request.method == 'POST':
        form = PasForm(request.POST, instance=pas)
        if form.is_valid():
            form.save()
            messages.success(request, 'Podaci o psu su ažurirani.')
            return redirect('psi_lista')
    else:
        form = PasForm(instance=pas)
    return render(request, 'petbuddy/pas_forma.html', {'form': form, 'novi': False, 'pas': pas})


@uloga_potrebna('vlasnik')
@require_POST
def pas_brisanje(request, pas_id):
    """Briše psa prijavljenog vlasnika (SSU 5.2.2).

    Vraća: redirekciju na listu pasa.
    """
    pas = get_object_or_404(Pas, pk=pas_id, vlasnik=get_profil(request))
    ime = pas.ime
    pas.delete()
    messages.success(request, f'Pas „{ime}“ je obrisan.')
    return redirect('psi_lista')


# =============================================================================
#  5.3 — Pretraga i pregled čuvara
# =============================================================================
def _filtrirani_cuvari(params):
    """Vraća queryset čuvara filtriran prema parametrima pretrage (SSU 5.3.2–5.3.4).

    Vraća: QuerySet modela ProfilCuvara sa anotiranim prosekom i brojem ocena.
    """
    qs = (ProfilCuvara.objects
          .select_related('korisnik')
          .filter(korisnik__status='aktivan')
          .exclude(grad='')
          .annotate(prosek=Avg('korisnik__ocene_kao_cuvar__ocena'),
                    br_ocena=Count('korisnik__ocene_kao_cuvar')))

    pojam = params.get('pojam', '').strip()
    if pojam:
        qs = qs.filter(Q(korisnik__ime__icontains=pojam) |
                       Q(korisnik__prezime__icontains=pojam) |
                       Q(grad__icontains=pojam))
    grad = params.get('grad', '').strip()
    if grad:
        qs = qs.filter(grad__icontains=grad)
    opstina = params.get('opstina', '').strip()
    if opstina:
        qs = qs.filter(opstina__icontains=opstina)
    cena_min = params.get('cena_min', '').strip()
    if cena_min.isdigit():
        qs = qs.filter(cena_po_danu__gte=int(cena_min))
    cena_max = params.get('cena_max', '').strip()
    if cena_max.isdigit():
        qs = qs.filter(cena_po_danu__lte=int(cena_max))
    if params.get('dostupan') in ('1', 'on', 'true'):
        qs = qs.filter(dostupan=True)
    if params.get('posebne_potrebe') in ('1', 'on', 'true'):
        qs = qs.filter(posebne_potrebe=True)
    return qs.order_by('-prosek', 'cena_po_danu')


def cuvari(request):
    """Prikazuje listu čuvara i formu za filtriranje (SSU 5.3.1).

    Vraća: HttpResponse sa šablonom cuvari.html.
    """
    lista = _filtrirani_cuvari(request.GET)
    return render(request, 'petbuddy/cuvari.html', {'cuvari': lista, 'params': request.GET})


def cuvari_ajax(request):
    """AJAX: vraća HTML fragment sa filtriranim čuvarima (SSU 5.3).

    Poziva se pri svakoj izmeni filtera i osvežava listu bez učitavanja strane.

    Vraća: JsonResponse {'html': ..., 'broj': ...}.
    """
    lista = _filtrirani_cuvari(request.GET)
    html = render_to_string('petbuddy/_cuvari_lista.html', {'cuvari': lista}, request=request)
    return JsonResponse({'html': html, 'broj': lista.count()})


def cuvar_detalji(request, korisnik_id):
    """Prikazuje detaljan profil čuvara sa ocenama (SSU 5.3.5).

    Vraća: HttpResponse sa šablonom cuvar_detalji.html.
    """
    cuvar = get_object_or_404(Korisnik, pk=korisnik_id, uloga='cuvar')
    profil_c = get_object_or_404(ProfilCuvara, korisnik=cuvar)
    ocene = cuvar.ocene_kao_cuvar.select_related('vlasnik').order_by('-datum_kreiranja')
    return render(request, 'petbuddy/cuvar_detalji.html', {
        'cuvar': cuvar, 'profil': profil_c, 'ocene': ocene,
    })


# =============================================================================
#  5.4 — Zahtevi za čuvanje
# =============================================================================
@uloga_potrebna('vlasnik')
def zahtev_novi(request, cuvar_id):
    """Omogućava vlasniku slanje zahteva čuvaru (SSU 5.4.1).

    Pri slanju kreira notifikaciju tipa `novi_zahtev` za čuvara.

    Vraća: HttpResponse (forma) ili redirekciju na poslate zahteve.
    """
    vlasnik = get_profil(request)
    cuvar = get_object_or_404(Korisnik, pk=cuvar_id, uloga='cuvar')
    profil_c = get_object_or_404(ProfilCuvara, korisnik=cuvar)

    if not vlasnik.psi.exists():
        messages.warning(request, 'Prvo dodajte bar jednog psa da biste poslali zahtev.')
        return redirect('pas_dodaj')

    if request.method == 'POST':
        form = ZahtevForm(request.POST, vlasnik=vlasnik)
        if form.is_valid():
            zahtev = form.save(commit=False)
            zahtev.vlasnik = vlasnik
            zahtev.cuvar = cuvar
            zahtev.datum_kreiranja = timezone.now()
            zahtev.datum_azuriranja = timezone.now()
            zahtev.save()
            Notifikacija.objects.create(
                primalac=cuvar, tip='novi_zahtev', procitana=False,
                datum_slanja=timezone.now(),
                poruka=(f'{vlasnik.pun_naziv} vam je poslao/la zahtev za '
                        f'čuvanje psa „{zahtev.pas.ime}“.'))
            messages.success(request, 'Zahtev je uspešno poslat čuvaru.')
            return redirect('zahtevi_poslati')
    else:
        form = ZahtevForm(vlasnik=vlasnik)

    return render(request, 'petbuddy/zahtev_novi.html', {
        'form': form, 'cuvar': cuvar, 'profil': profil_c,
    })


@uloga_potrebna('vlasnik')
def zahtevi_poslati(request):
    """Prikazuje vlasniku sve poslate zahteve sa statusom (SSU 5.4.4).

    Vraća: HttpResponse sa šablonom zahtevi_poslati.html.
    """
    zahtevi = get_profil(request).zahtevi_kao_vlasnik.select_related('cuvar', 'pas').all()
    return render(request, 'petbuddy/zahtevi_poslati.html', {'zahtevi': zahtevi})


@uloga_potrebna('cuvar')
def zahtevi_primljeni(request):
    """Prikazuje čuvaru sve primljene zahteve (SSU 5.4.2).

    Vraća: HttpResponse sa šablonom zahtevi_primljeni.html.
    """
    zahtevi = get_profil(request).zahtevi_kao_cuvar.select_related('vlasnik', 'pas').all()
    return render(request, 'petbuddy/zahtevi_primljeni.html', {'zahtevi': zahtevi})


@uloga_potrebna('cuvar')
@require_POST
def zahtev_obrada(request, zahtev_id):
    """AJAX: čuvar prihvata ili odbija zahtev (SSU 5.4.3).

    Očekuje POST parametar `odluka` = 'prihvati' | 'odbij'; ažurira status i
    šalje notifikaciju vlasniku, bez ponovnog učitavanja strane.

    Vraća: JsonResponse {'ok': bool, 'status': ..., 'status_tekst': ...}.
    """
    zahtev = get_object_or_404(ZahtevZaCuvanje, pk=zahtev_id, cuvar=get_profil(request))
    if zahtev.status != 'na_cekanju':
        return JsonResponse({'ok': False, 'greska': 'Zahtev je već obrađen.'}, status=400)

    odluka = request.POST.get('odluka')
    if odluka == 'prihvati':
        zahtev.status, tip = 'prihvacen', 'zahtev_prihvacen'
        poruka = f'Čuvar {get_profil(request).pun_naziv} je prihvatio vaš zahtev.'
    elif odluka == 'odbij':
        zahtev.status, tip = 'odbijen', 'zahtev_odbijen'
        poruka = f'Čuvar {get_profil(request).pun_naziv} je odbio vaš zahtev.'
    else:
        return JsonResponse({'ok': False, 'greska': 'Nepoznata odluka.'}, status=400)

    zahtev.datum_azuriranja = timezone.now()
    zahtev.save()
    Notifikacija.objects.create(primalac=zahtev.vlasnik, tip=tip, poruka=poruka,
                                procitana=False, datum_slanja=timezone.now())
    return JsonResponse({'ok': True, 'status': zahtev.status,
                         'status_tekst': zahtev.get_status_display()})


# =============================================================================
#  Notifikacije
# =============================================================================
@login_required
def notifikacije_lista(request):
    """Prikazuje notifikacije korisnika i obeležava ih kao pročitane.

    Vraća: HttpResponse sa šablonom notifikacije.html.
    """
    profil = get_profil(request)
    if profil is None:
        return redirect('pocetna')
    lista = list(profil.notifikacije.all())
    profil.notifikacije.filter(procitana=False).update(procitana=True)
    return render(request, 'petbuddy/notifikacije.html', {'notifikacije': lista})
