# =============================================================================
#  Autor: Đorđević Anastasija, 2021/0586
#  PetBuddy — Selenium WebDriver | UI testovi 5.1 (korisnici)
#  Pokretanje: python -m unittest test_ui_5_1_korisnici
# =============================================================================
# """UI testovi registracije, prijave i odjave (SSU 5.1)."""

import time
import unittest

from selenium.webdriver.common.by import By

from base import UITest


class RegistracijaUITest(UITest):
    """UI test registracije novog korisnika (SSU 5.1.1)."""

    def test_registracija_novog_korisnika(self):
        d = self.driver
        sufiks = str(int(time.time()))
        self.otvori('/registracija/')
        d.find_element(By.NAME, 'username').send_keys('ui_' + sufiks)
        d.find_element(By.NAME, 'ime').send_keys('Test')
        d.find_element(By.NAME, 'prezime').send_keys('Korisnik')
        d.find_element(By.NAME, 'email').send_keys(f'ui_{sufiks}@primer.com')
        d.find_element(By.NAME, 'telefon').send_keys('060111222')
        d.find_element(By.NAME, 'password1').send_keys('TajnaLoz123')
        d.find_element(By.NAME, 'password2').send_keys('TajnaLoz123')
        self.klik_submit()
        self.wait.until(lambda drv: '/prijava/' in drv.current_url)
        self.assertIn('/prijava/', d.current_url)


class PrijavaUITest(UITest):
    """UI testovi prijave i odjave (SSU 5.1.2)."""

    def test_uspesna_prijava(self):
        self.prijava('milan')
        self.assertIn('kontrolna-tabla', self.driver.current_url)

    def test_neuspesna_prijava(self):
        d = self.driver
        self.otvori('/prijava/')
        d.find_element(By.NAME, 'username').send_keys('milan')
        d.find_element(By.NAME, 'password').send_keys('pogresna')
        self.klik_submit()
        self.wait.until(lambda drv: 'alert' in drv.page_source.lower())
        self.assertIn('/prijava/', d.current_url)

    def test_odjava(self):
        self.prijava('milan')
        self.otvori('/odjava/')
        self.wait.until(lambda drv: '/kontrolna-tabla' not in drv.current_url)
        # zaštićena strana sada vodi na prijavu (tolerantno na LOGIN_URL)
        self.otvori('/kontrolna-tabla/')
        self.wait.until(lambda drv: self.na_stranici_za_prijavu())
        self.assertTrue(self.na_stranici_za_prijavu())


if __name__ == '__main__':
    unittest.main()
