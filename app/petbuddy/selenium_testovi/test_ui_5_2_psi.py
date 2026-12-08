# =============================================================================
#  Autor: Đorđević Anastasija, 2021/0586
#  PetBuddy — Selenium WebDriver | UI testovi 5.2 (psi)
# =============================================================================
"""UI test dodavanja psa (SSU 5.2)."""

import time
import unittest

from selenium.webdriver.common.by import By

from base import UITest


class PsiUITest(UITest):
    """UI test upravljanja psima (vlasnik)."""

    def test_dodavanje_psa(self):
        d = self.driver
        self.prijava('milan')
        ime_psa = 'Bo' + str(int(time.time()))
        self.otvori('/psi/dodaj/')
        d.find_element(By.NAME, 'ime').send_keys(ime_psa)
        d.find_element(By.NAME, 'rasa').send_keys('Mešanac')
        d.find_element(By.NAME, 'starost_god').send_keys('3')
        self.klik_submit()
        self.wait.until(lambda drv: '/psi/' in drv.current_url
                        and ime_psa in drv.page_source)
        self.assertIn(ime_psa, d.page_source)


if __name__ == '__main__':
    unittest.main()
