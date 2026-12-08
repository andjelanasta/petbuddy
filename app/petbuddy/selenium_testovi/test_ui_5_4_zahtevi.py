# =============================================================================
#  Autor: Đorđević Anastasija, 2021/0586
#  PetBuddy — Selenium WebDriver | UI testovi 5.4 (zahtevi za čuvanje)
# =============================================================================
"""UI testovi slanja zahteva i AJAX prihvatanja (SSU 5.4)."""

import datetime
import unittest

from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import Select

from base import UITest


class SlanjeZahtevaUITest(UITest):
    """UI test slanja zahteva čuvaru (vlasnik)."""

    def test_slanje_zahteva(self):
        d = self.driver
        self.prijava('milan')                      # vlasnik sa psom (napuni_bazu)
        self.otvori('/cuvari/')
        self.klik(self.wait.until(
            lambda drv: drv.find_element(By.LINK_TEXT, 'Detaljnije')))
        self.wait.until(lambda drv: '/cuvari/' in drv.current_url)
        self.klik(self.wait.until(
            lambda drv: drv.find_element(By.LINK_TEXT, 'Pošalji zahtev')))
        self.wait.until(lambda drv: '/zahtevi/novi/' in drv.current_url)
        Select(d.find_element(By.NAME, 'pas')).select_by_index(1)
        danas = datetime.date.today()
        od = (danas + datetime.timedelta(days=3)).isoformat()
        do = (danas + datetime.timedelta(days=6)).isoformat()
        d.execute_script("arguments[0].value=arguments[1]",
                         d.find_element(By.NAME, 'datum_od'), od)
        d.execute_script("arguments[0].value=arguments[1]",
                         d.find_element(By.NAME, 'datum_do'), do)
        self.klik_submit()
        self.wait.until(lambda drv: '/zahtevi/poslati/' in drv.current_url)
        self.assertIn('poslat', d.page_source.lower())


class ObradaZahtevaUITest(UITest):
    """UI test AJAX prihvatanja/odbijanja zahteva (čuvar)."""

    def test_prihvatanje_zahteva(self):
        d = self.driver
        self.prijava('mina')                       # čuvar sa primljenim zahtevom
        self.otvori('/zahtevi/primljeni/')
        dugmad = d.find_elements(By.CSS_SELECTOR,
                                 '.dugme-obrada[data-odluka="prihvati"]')
        if not dugmad:
            self.skipTest('Nema zahteva na čekanju — pokreni '
                          '"python manage.py napuni_bazu" za sveže podatke.')
        red = dugmad[0].find_element(By.XPATH, './ancestor::*[@data-zahtev]')
        self.klik(dugmad[0])
        # AJAX: dugmad za obradu nestaju iz reda / red se ažurira bez reload-a
        self.wait.until(lambda drv: not red.find_elements(
            By.CSS_SELECTOR, '.dugme-obrada'))
        self.assertFalse(self.na_stranici_za_prijavu())


if __name__ == '__main__':
    unittest.main()
