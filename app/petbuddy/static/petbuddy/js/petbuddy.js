/* =============================================================================
   PetBuddy — SI3PSI, Tim A² Autor: Nastasijević Anđela, 2021/0599
   petbuddy.js — klijentska logika (jQuery + AJAX) za dinamičko osvežavanje:
     • 5.3 — pretraga i filtriranje čuvara bez ponovnog učitavanja strane,
     • 5.4.3 — prihvatanje/odbijanje zahteva bez ponovnog učitavanja strane.
   ============================================================================= */

/**
 * Vraća vrednost CSRF kolačića (neophodan za bezbedne POST AJAX pozive).
 * @param {string} ime - naziv kolačića.
 * @returns {string|null} vrednost kolačića ili null ako ne postoji.
 */
function uzmiKolacic(ime) {
  const par = document.cookie.split('; ').find(r => r.startsWith(ime + '='));
  return par ? decodeURIComponent(par.split('=')[1]) : null;
}

$(function () {
  const csrftoken = uzmiKolacic('csrftoken');

  /* ---------------------------------------------------------------------
     5.3 — Dinamičko filtriranje čuvara (AJAX)
     Na svaku promenu polja u formi za filtriranje šalje se GET zahtev i
     osvežava se samo lista čuvara (#lista-cuvara), bez reload-a strane.
     --------------------------------------------------------------------- */
  const $forma = $('#forma-filtera');
  if ($forma.length) {
    let tajmer = null;

    /** Šalje trenutne filtere serveru i ubacuje vraćeni HTML u listu. */
    function osveziCuvare() {
      const $indikator = $('#indikator-ucitavanja');
      $indikator.removeClass('d-none');
      $.ajax({
        url: $forma.data('url'),
        data: $forma.serialize(),
        dataType: 'json'
      }).done(function (odgovor) {
        $('#lista-cuvara').html(odgovor.html);
        $('#broj-rezultata').text(odgovor.broj);
      }).always(function () {
        $indikator.addClass('d-none');
      });
    }

    // Tekstualna polja — sa malim kašnjenjem (debounce) da se ne šalje na svaki taster.
    $forma.on('input', 'input[type=text], input[type=number]', function () {
      clearTimeout(tajmer);
      tajmer = setTimeout(osveziCuvare, 350);
    });
    // Checkbox i select — odmah.
    $forma.on('change', 'input[type=checkbox], select', osveziCuvare);
    // Sprečavanje standardnog slanja forme (Enter).
    $forma.on('submit', function (e) { e.preventDefault(); osveziCuvare(); });

    // Dugme za resetovanje filtera.
    $('#dugme-reset').on('click', function () {
      $forma[0].reset();
      osveziCuvare();
    });
  }

  /* ---------------------------------------------------------------------
     5.4.3 — Prihvatanje / odbijanje zahteva (AJAX)
     Klik na dugme šalje POST i menja prikaz statusa bez reload-a strane.
     --------------------------------------------------------------------- */
  $('.dugme-obrada').on('click', function () {
    const $dugme = $(this);
    const $red = $dugme.closest('[data-zahtev]');
    const zahtevId = $red.data('zahtev');
    const odluka = $dugme.data('odluka');

    if (odluka === 'odbij' && !confirm('Da li ste sigurni da želite da odbijete zahtev?')) {
      return;
    }
    $red.find('.dugme-obrada').prop('disabled', true);

    $.ajax({
      url: '/zahtevi/' + zahtevId + '/obrada/',
      method: 'POST',
      data: { odluka: odluka },
      headers: { 'X-CSRFToken': csrftoken },
      dataType: 'json'
    }).done(function (odgovor) {
      if (odgovor.ok) {
        // Zamena dugmadi bedžom sa novim statusom.
        $red.find('.akcije-zahteva').html(
          '<span class="pb-badge badge-status-' + odgovor.status + '">'
          + odgovor.status_tekst + '</span>'
        );
      } else {
        alert(odgovor.greska || 'Došlo je do greške.');
        $red.find('.dugme-obrada').prop('disabled', false);
      }
    }).fail(function () {
      alert('Greška u komunikaciji sa serverom.');
      $red.find('.dugme-obrada').prop('disabled', false);
    });
  });
});
