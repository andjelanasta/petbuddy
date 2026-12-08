# =============================================================================
#  PetBuddy — SI3PSI, Tim A²  Autori: Nastasijević Anđela 2021/0599 (5.1–5.4), Đorđević Anastasija 2021/0586 (5.5–5.8)
#  test_runner.py — test runner koji za vreme testova privremeno označava
#  domenske modele (managed=False, iz MySQL Workbench-a) kao managed=True,
#  da bi Django u test-bazi mogao da im kreira tabele.
# =============================================================================
"""Prilagođeni test runner za rad sa managed=False modelima."""

from django.test.runner import DiscoverRunner


class ManagedModelTestRunner(DiscoverRunner):
    """Uključuje kreiranje tabela za managed=False modele samo tokom testiranja."""

    def setup_test_environment(self, *args, **kwargs):
        from django.apps import apps
        self.unmanaged_models = [m for m in apps.get_models() if not m._meta.managed]
        for m in self.unmanaged_models:
            m._meta.managed = True
        super().setup_test_environment(*args, **kwargs)

    def teardown_test_environment(self, *args, **kwargs):
        super().teardown_test_environment(*args, **kwargs)
        for m in self.unmanaged_models:
            m._meta.managed = False
