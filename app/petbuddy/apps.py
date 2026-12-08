# =============================================================================
#  PetBuddy — SI3PSI, Tim A²

#  apps.py — konfiguracija aplikacije "petbuddy".
# =============================================================================
"""Konfiguracija Django aplikacije petbuddy (jezgro sistema PetBuddy)."""
from django.apps import AppConfig


class PetbuddyConfig(AppConfig):
    """Registruje aplikaciju petbuddy i njen podrazumevani tip primarnog ključa."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'petbuddy'
    verbose_name = 'PetBuddy jezgro'
