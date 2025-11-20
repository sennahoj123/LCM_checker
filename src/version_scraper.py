"""
Module voor het scrapen van versie-informatie van websites.
"""

import re
import requests
from bs4 import BeautifulSoup
from packaging import version
from typing import Optional, List
import logging


logger = logging.getLogger(__name__)


class VersionScraper:
    """Scraped versie-informatie van download pagina's."""
    
    def __init__(self, timeout: int = 30):
        """
        Initialiseer de scraper.
        
        Args:
            timeout: Timeout voor HTTP requests in seconden
        """
        self.timeout = timeout
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def get_latest_stable_version(self, url: str, app_name: str = "") -> Optional[str]:
        """
        Haalt de laatste stabiele versie op van een download URL.
        
        Args:
            url: De URL om te scrapen
            app_name: Naam van de applicatie (voor logging)
            
        Returns:
            De laatste stabiele versie als string, of None bij falen
        """
        try:
            logger.info(f"Scrapen van {app_name or url}...")
            response = requests.get(url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            versions = self._extract_versions(soup)
            
            if not versions:
                logger.warning(f"Geen versies gevonden voor {app_name or url}")
                return None
            
            # Filter en sorteer versies
            stable_versions = self._filter_stable_versions(versions)
            
            if not stable_versions:
                logger.warning(f"Geen stabiele versies gevonden voor {app_name or url}")
                return None
            
            latest = max(stable_versions, key=version.parse)
            logger.info(f"Laatste stabiele versie voor {app_name}: {latest}")
            return latest
            
        except requests.RequestException as e:
            logger.error(f"Fout bij ophalen van {url}: {e}")
            return None
        except Exception as e:
            logger.error(f"Onverwachte fout bij scrapen van {app_name or url}: {e}")
            return None
    
    def _extract_versions(self, soup: BeautifulSoup) -> List[str]:
        """
        Extraheert versienummers uit HTML.
        
        Args:
            soup: BeautifulSoup object met de HTML
            
        Returns:
            List van gevonden versienummers
        """
        # Patroon voor semver: MAJOR.MINOR.PATCH (optioneel met v prefix)
        version_pattern = re.compile(r'v?(\d+\.\d+\.\d+)')
        
        versions = set()
        
        # Zoek in tekst content
        text = soup.get_text()
        matches = version_pattern.findall(text)
        versions.update(matches)
        
        # Zoek in links (href attributes)
        for link in soup.find_all('a', href=True):
            matches = version_pattern.findall(link['href'])
            versions.update(matches)
            matches = version_pattern.findall(link.get_text())
            versions.update(matches)
        
        # Zoek in headers en emphasized text
        for tag in soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'strong', 'b', 'span']):
            matches = version_pattern.findall(tag.get_text())
            versions.update(matches)
        
        return list(versions)
    
    def _filter_stable_versions(self, versions: List[str]) -> List[str]:
        """
        Filtert alleen stabiele versies (geen pre-releases).
        
        Args:
            versions: List van versienummers
            
        Returns:
            Gefilterde list van stabiele versies
        """
        stable = []
        
        for v in versions:
            try:
                parsed = version.parse(v)
                # Filter pre-releases (alpha, beta, rc, etc.)
                if not parsed.is_prerelease:
                    stable.append(v)
            except Exception:
                # Skip ongeldige versies
                continue
        
        return stable


class HelmChartScraper:
    """Scraped Helm chart versie-informatie."""
    
    def __init__(self, timeout: int = 30):
        """
        Initialiseer de scraper.
        
        Args:
            timeout: Timeout voor HTTP requests in seconden
        """
        self.timeout = timeout
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def get_helm_chart_version(self, helm_url: str, app_version: str, chart_name: str = "") -> Optional[str]:
        """
        Haalt de Helm chart versie op die compatibel is met de gegeven app versie.
        
        Args:
            helm_url: URL naar de Helm repository
            app_version: De versie van de applicatie
            chart_name: Naam van de chart (voor logging)
            
        Returns:
            De Helm chart versie als string, of None bij falen
        """
        try:
            logger.info(f"Ophalen Helm chart versie voor {chart_name} (app versie {app_version})...")
            response = requests.get(helm_url, headers=self.headers, timeout=self.timeout)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Zoek naar chart versie mapping
            # Dit is afhankelijk van de structuur van de Helm repo
            # Voor Artifact Hub: zoek naar de versie tabel
            chart_version = self._find_compatible_chart_version(soup, app_version)
            
            if chart_version:
                logger.info(f"Helm chart versie voor {chart_name}: {chart_version}")
            else:
                logger.warning(f"Geen compatibele Helm chart versie gevonden voor {chart_name}")
            
            return chart_version
            
        except requests.RequestException as e:
            logger.error(f"Fout bij ophalen van Helm chart info van {helm_url}: {e}")
            return None
        except Exception as e:
            logger.error(f"Onverwachte fout bij ophalen Helm chart versie: {e}")
            return None
    
    def _find_compatible_chart_version(self, soup: BeautifulSoup, app_version: str) -> Optional[str]:
        """
        Vindt de Helm chart versie die compatibel is met de app versie.
        
        Args:
            soup: BeautifulSoup object met de HTML
            app_version: Versie van de applicatie
            
        Returns:
            Helm chart versie of None
        """
        # Zoek naar versie informatie in tabellen
        # Voor Artifact Hub is er vaak een tabel met chart versies en app versies
        
        chart_versions = []
        
        # Zoek in tabellen
        for table in soup.find_all('table'):
            rows = table.find_all('tr')
            for row in rows:
                cells = row.find_all(['td', 'th'])
                for cell in cells:
                    text = cell.get_text(strip=True)
                    # Zoek naar app versie match
                    if app_version in text:
                        # Probeer de chart versie te vinden in dezelfde rij
                        version_pattern = re.compile(r'\d+\.\d+\.\d+')
                        for c in cells:
                            matches = version_pattern.findall(c.get_text())
                            chart_versions.extend(matches)
        
        # Als geen directe match, zoek naar de meest recente chart versie
        if not chart_versions:
            version_pattern = re.compile(r'chart[:\s]+v?(\d+\.\d+\.\d+)', re.IGNORECASE)
            text = soup.get_text()
            matches = version_pattern.findall(text)
            chart_versions.extend(matches)
        
        # Als nog steeds niks gevonden, zoek naar elke versie in de HTML
        if not chart_versions:
            version_pattern = re.compile(r'\d+\.\d+\.\d+')
            # Zoek in de eerste paar headers of emphasized text
            for tag in soup.find_all(['h1', 'h2', 'h3', 'strong', 'b'], limit=10):
                matches = version_pattern.findall(tag.get_text())
                chart_versions.extend(matches)
        
        if chart_versions:
            # Neem de hoogste versie
            try:
                return max(chart_versions, key=version.parse)
            except Exception:
                return chart_versions[0] if chart_versions else None
        
        return None
