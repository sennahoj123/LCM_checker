"""
Module voor LCM policy evaluatie en versie aanbevelingen.
"""

from packaging import version
from typing import Optional, Tuple
import logging


logger = logging.getLogger(__name__)


class LCMPolicy:
    """
    Implementeert de LCM-policy voor versie updates.
    
    Update Policy Regels:
    1. Major versie: Naar de nieuwste mogelijke versie, BEHALVE bij x.0 major updates,
       wacht dan tot de minor versie op 2 staat (i.e. x.2, waarbij x de nieuwste major versie is).
    2. Minor versie: Mag maximaal 3 versies achterlopen op de nieuwste (x-3).
    3. Patch updates: Alleen uitvoeren bij bekende bugs of security updates.
    """
    
    MAX_MINOR_BEHIND = 3  # Minor versie mag max 3 achter zijn (x-3)
    STABLE_MAJOR_MINOR = 2  # Bij nieuwe major versie (x.0), wacht tot x.2
    
    @staticmethod
    def parse_version(version_string: str) -> version.Version:
        """
        Parsed een versie string naar een Version object.
        
        Args:
            version_string: De versie als string
            
        Returns:
            Version object
        """
        return version.parse(version_string)
    
    @staticmethod
    def get_version_components(v: version.Version) -> Tuple[int, int, int]:
        """
        Haalt de MAJOR, MINOR, PATCH componenten op van een versie.
        
        Args:
            v: Version object
            
        Returns:
            Tuple van (major, minor, patch)
        """
        # Voor Version objecten gebruiken we de release tuple
        release = v.release
        major = release[0] if len(release) > 0 else 0
        minor = release[1] if len(release) > 1 else 0
        patch = release[2] if len(release) > 2 else 0
        return major, minor, patch
    
    @classmethod
    def calculate_recommended_version(
        cls, 
        current_version: str, 
        latest_stable_version: str,
        has_security_bug: bool = False
    ) -> Optional[str]:
        """
        Berekent de aanbevolen versie op basis van de LCM-policy.
        
        Policy Regels:
        1. Major versie: Upgrade naar nieuwste, maar bij x.0 wacht tot x.2
        2. Minor versie: Mag max 3 versies achter zijn (x-3)
        3. Patch: Alleen bij security/bug fixes (via has_security_bug flag)
        
        Args:
            current_version: De huidige geïnstalleerde versie
            latest_stable_version: De laatste stabiele versie
            has_security_bug: Of er een bekende security issue of bug is (triggert patch update)
            
        Returns:
            De aanbevolen versie als string, of None als geen update nodig is
        """
        try:
            current = cls.parse_version(current_version)
            latest = cls.parse_version(latest_stable_version)
            
            # Als current al gelijk of hoger is, geen update nodig
            if current >= latest:
                logger.info(f"Huidige versie {current_version} is al up-to-date (>= {latest_stable_version})")
                return None
            
            current_major, current_minor, current_patch = cls.get_version_components(current)
            latest_major, latest_minor, latest_patch = cls.get_version_components(latest)
            
            # REGEL 1: Major versie logica
            # Als er een nieuwere major versie beschikbaar is
            if latest_major > current_major:
                # Check of de nieuwste major versie stabiel genoeg is
                # Bij x.0 versies, wacht tot x.2
                if latest_minor < cls.STABLE_MAJOR_MINOR:
                    # De nieuwste major is x.0 of x.1, niet stabiel genoeg
                    # Aanbeveling: blijf op huidige major, maar upgrade minor indien nodig
                    logger.info(
                        f"Nieuwste major versie {latest_major}.{latest_minor}.x is nog niet stabiel "
                        f"(wacht tot {latest_major}.{cls.STABLE_MAJOR_MINOR}). "
                        f"Blijf op major versie {current_major}."
                    )
                    # Check binnen huidige major versie
                    # We kunnen niet naar latest, dus we blijven op current major
                    # Dit betekent geen update tenzij security/bug
                    if has_security_bug:
                        # Update naar hoogste patch binnen huidige minor
                        return f"{current_major}.{current_minor}.{latest_patch}"
                    return None
                else:
                    # De nieuwste major is x.2 of hoger, dus stabiel
                    logger.info(
                        f"Major versie update aanbevolen: {current_version} -> {latest_stable_version} "
                        f"(major {current_major} -> {latest_major})"
                    )
                    return latest_stable_version
            
            # REGEL 2: Minor versie logica (binnen dezelfde major versie)
            # Bereken hoeveel minor versies we achterlopen
            minor_diff = latest_minor - current_minor
            
            if minor_diff > cls.MAX_MINOR_BEHIND:
                # We lopen meer dan 3 minor versies achter
                # Aanbeveling: upgrade naar (nieuwste minor - 3)
                target_minor = latest_minor - cls.MAX_MINOR_BEHIND
                recommended_version = f"{current_major}.{target_minor}.{latest_patch}"
                
                logger.warning(
                    f"Minor versie loopt {minor_diff} versies achter (max {cls.MAX_MINOR_BEHIND} toegestaan). "
                    f"Aanbevolen versie: {recommended_version}"
                )
                return recommended_version
            
            elif minor_diff > 0:
                # We lopen 1-3 minor versies achter (binnen policy)
                # Aanbeveling: upgrade naar de nieuwste minor versie
                logger.info(
                    f"Minor versie update aanbevolen: {current_version} -> {latest_stable_version} "
                    f"({minor_diff} minor versie(s) achter, binnen policy limiet)"
                )
                return latest_stable_version
            
            # REGEL 3: Patch versie logica (binnen dezelfde major.minor)
            # We zitten in dezelfde major en minor versie
            elif minor_diff == 0:
                patch_diff = latest_patch - current_patch
                
                if patch_diff > 0:
                    # Er zijn nieuwere patches beschikbaar
                    if has_security_bug:
                        # Security of bug fix: update naar nieuwste patch
                        logger.info(
                            f"Patch update aanbevolen vanwege security/bug fix: "
                            f"{current_version} -> {latest_stable_version}"
                        )
                        return latest_stable_version
                    else:
                        # Geen security/bug: geen patch update
                        logger.info(
                            f"Nieuwere patches beschikbaar ({current_version} -> {latest_stable_version}), "
                            f"maar geen security/bug flag. Geen update aanbevolen."
                        )
                        return None
                else:
                    # Geen nieuwere patch
                    return None
            
            # Fallback: geen update nodig
            return None
            
        except Exception as e:
            logger.error(f"Fout bij berekenen van aanbevolen versie: {e}")
            return None
    
    @classmethod
    def needs_update(
        cls, 
        current_version: str, 
        latest_stable_version: str,
        has_security_bug: bool = False
    ) -> bool:
        """
        Bepaalt of een update nodig is op basis van de LCM-policy.
        
        Args:
            current_version: De huidige versie
            latest_stable_version: De laatste stabiele versie
            has_security_bug: Of er een bekende security issue of bug is
            
        Returns:
            True als update nodig is, anders False
        """
        recommended = cls.calculate_recommended_version(
            current_version, 
            latest_stable_version,
            has_security_bug
        )
        
        if recommended is None:
            return False
        
        try:
            current = cls.parse_version(current_version)
            recommended_v = cls.parse_version(recommended)
            
            return recommended_v > current
            
        except Exception as e:
            logger.error(f"Fout bij bepalen update noodzaak: {e}")
            return False
    
    @classmethod
    def get_policy_status(
        cls, 
        current_version: str, 
        latest_stable_version: str,
        has_security_bug: bool = False
    ) -> dict:
        """
        Geeft gedetailleerde policy status informatie.
        
        Args:
            current_version: De huidige versie
            latest_stable_version: De laatste stabiele versie
            has_security_bug: Of er een bekende security issue of bug is
            
        Returns:
            Dictionary met policy status details
        """
        try:
            current = cls.parse_version(current_version)
            latest = cls.parse_version(latest_stable_version)
            
            current_major, current_minor, current_patch = cls.get_version_components(current)
            latest_major, latest_minor, latest_patch = cls.get_version_components(latest)
            
            minor_diff = latest_minor - current_minor if latest_major == current_major else None
            patch_diff = latest_patch - current_patch if latest_major == current_major and minor_diff == 0 else None
            
            recommended = cls.calculate_recommended_version(
                current_version, 
                latest_stable_version,
                has_security_bug
            )
            needs_update = recommended is not None
            
            # Check of latest major versie stabiel genoeg is
            is_latest_major_stable = True
            if latest_major > current_major and latest_minor < cls.STABLE_MAJOR_MINOR:
                is_latest_major_stable = False
            
            status = {
                'current_version': current_version,
                'latest_stable_version': latest_stable_version,
                'recommended_version': recommended or current_version,
                'needs_update': needs_update,
                'major_diff': latest_major - current_major,
                'minor_diff': minor_diff,
                'patch_diff': patch_diff,
                'has_security_bug': has_security_bug,
                'is_latest_major_stable': is_latest_major_stable,
                'within_policy': not needs_update,
                'policy_description': (
                    f"Major: Nieuwste (behalve x.0/x.1, wacht tot x.{cls.STABLE_MAJOR_MINOR}); "
                    f"Minor: Max {cls.MAX_MINOR_BEHIND} achter; "
                    f"Patch: Alleen bij security/bugs"
                )
            }
            
            return status
            
        except Exception as e:
            logger.error(f"Fout bij ophalen policy status: {e}")
            return {
                'current_version': current_version,
                'latest_stable_version': latest_stable_version,
                'recommended_version': current_version,
                'needs_update': False,
                'has_security_bug': has_security_bug,
                'error': str(e)
            }
