"""
Module voor het genereren van rapporten.
"""

from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
import logging


logger = logging.getLogger(__name__)


class ReportGenerator:
    """Genereert LCM rapporten in verschillende formaten."""
    
    @staticmethod
    def generate_markdown_report(results: List[Dict[str, Any]], output_path: str) -> None:
        """
        Genereert Rapport A: Markdown rapport voor menselijke review.
        
        Args:
            results: List van applicatie analyse resultaten
            output_path: Pad waar het rapport moet worden opgeslagen
        """
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        # Filter alleen applicaties die een update nodig hebben
        needs_update = [r for r in results if r.get('needs_update', False)]
        
        with open(path, 'w', encoding='utf-8') as f:
            # Header
            f.write("# LCM Update Rapport\n\n")
            f.write(f"**Gegenereerd op:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
            f.write(f"**Totaal aantal applicaties:** {len(results)}\n\n")
            f.write(f"**Applicaties die update nodig hebben:** {len(needs_update)}\n\n")
            
            f.write("---\n\n")
            
            # Samenvatting tabel
            f.write("## Samenvatting - Updates Nodig\n\n")
            
            if needs_update:
                f.write("| Applicatie | Huidige Versie | Laatste Stabiele Versie | Aanbevolen Versie | Update Nodig? | Aanbevolen Helm Chart Versie |\n")
                f.write("|------------|----------------|-------------------------|-------------------|---------------|-------------------------------|\n")
                
                for result in needs_update:
                    naam = result.get('naam', 'N/A')
                    huidige = result.get('huidige_versie', 'N/A')
                    laatste = result.get('latest_stable_version', 'N/A')
                    aanbevolen = result.get('recommended_version', 'N/A')
                    update = "✅ Ja" if result.get('needs_update', False) else "❌ Nee"
                    helm = result.get('helm_chart_version', 'N/A')
                    
                    f.write(f"| {naam} | {huidige} | {laatste} | {aanbevolen} | {update} | {helm} |\n")
            else:
                f.write("*Geen updates nodig. Alle applicaties zijn up-to-date volgens de LCM-policy.*\n")
            
            f.write("\n---\n\n")
            
            # Alle applicaties sectie
            f.write("## Alle Applicaties - Gedetailleerd Overzicht\n\n")
            
            f.write("| Applicatie | Huidige Versie | Laatste Stabiele Versie | Aanbevolen Versie | Update Nodig? | Aanbevolen Helm Chart Versie |\n")
            f.write("|------------|----------------|-------------------------|-------------------|---------------|-------------------------------|\n")
            
            for result in results:
                naam = result.get('naam', 'N/A')
                huidige = result.get('huidige_versie', 'N/A')
                laatste = result.get('latest_stable_version', 'N/A')
                aanbevolen = result.get('recommended_version', 'N/A')
                update = "✅ Ja" if result.get('needs_update', False) else "❌ Nee"
                helm = result.get('helm_chart_version', 'N/A')
                
                f.write(f"| {naam} | {huidige} | {laatste} | {aanbevolen} | {update} | {helm} |\n")
            
            f.write("\n---\n\n")
            
            # Gedetailleerde informatie per applicatie
            f.write("## Gedetailleerde Informatie\n\n")
            
            for result in results:
                naam = result.get('naam', 'N/A')
                f.write(f"### {naam}\n\n")
                
                f.write(f"- **Huidige Versie:** {result.get('huidige_versie', 'N/A')}\n")
                f.write(f"- **Laatste Stabiele Versie:** {result.get('latest_stable_version', 'N/A')}\n")
                f.write(f"- **Aanbevolen Versie:** {result.get('recommended_version', 'N/A')}\n")
                f.write(f"- **Update Nodig:** {'Ja' if result.get('needs_update', False) else 'Nee'}\n")
                f.write(f"- **Aanbevolen Helm Chart Versie:** {result.get('helm_chart_version', 'N/A')}\n")
                
                # Policy details
                policy = result.get('policy_status', {})
                if policy:
                    f.write(f"- **Versie Verschillen:**\n")
                    if policy.get('major_diff') is not None:
                        f.write(f"  - Major: {policy.get('major_diff')}\n")
                    if policy.get('minor_diff') is not None:
                        f.write(f"  - Minor: {policy.get('minor_diff')}\n")
                    if policy.get('patch_diff') is not None:
                        f.write(f"  - Patch: {policy.get('patch_diff')}\n")
                    f.write(f"- **Binnen Policy:** {'Ja' if policy.get('within_policy', True) else 'Nee'}\n")
                
                # URLs
                f.write(f"- **Download URL:** {result.get('download_url', 'N/A')}\n")
                f.write(f"- **Helm Repo URL:** {result.get('helm_repo_url', 'N/A')}\n")
                
                # Fouten
                if result.get('error'):
                    f.write(f"- **⚠️ Fout:** {result.get('error')}\n")
                
                f.write("\n")
            
            # Footer met policy uitleg
            f.write("---\n\n")
            f.write("## LCM Policy\n\n")
            f.write("De huidige LCM-policy staat toe dat een applicatie maximaal:\n\n")
            f.write("- **1 MINOR versie** achterloopt op de laatste stabiele versie\n")
            f.write("- **2 PATCH versies** achterloopt (binnen dezelfde MINOR versie)\n\n")
            f.write("Als een applicatie buiten deze grenzen valt, wordt een update aanbevolen.\n\n")
        
        logger.info(f"Markdown rapport gegenereerd: {output_path}")
    
    @staticmethod
    def generate_next_run_config(
        original_config: Dict[str, List[Dict[str, str]]], 
        results: List[Dict[str, Any]], 
        output_path: str,
        format: str = 'yaml'
    ) -> None:
        """
        Genereert Rapport B: Configuratiebestand voor de volgende LCM-run.
        
        Args:
            original_config: De originele configuratie
            results: List van applicatie analyse resultaten
            output_path: Pad waar het bestand moet worden opgeslagen
            format: 'yaml' of 'json'
        """
        from .config_loader import ConfigLoader
        
        # Maak een nieuwe configuratie op basis van de resultaten
        new_config = {'applications': []}
        
        # Maak een mapping van naam naar resultaat
        results_map = {r['naam']: r for r in results}
        
        for app in original_config.get('applications', []):
            naam = app['naam']
            result = results_map.get(naam, {})
            
            # Maak een kopie van de applicatie config
            new_app = app.copy()
            
            # Update de versie:
            # - Als er een update nodig is, gebruik de aanbevolen versie
            # - Anders behoud de huidige versie
            if result.get('needs_update', False):
                # Voor de volgende run gaan we ervan uit dat de aanbevolen versie is geïnstalleerd
                new_app['huidige_versie'] = result.get('recommended_version', app['huidige_versie'])
            else:
                # Behoud de huidige versie
                new_app['huidige_versie'] = app['huidige_versie']
            
            new_config['applications'].append(new_app)
        
        # Sla de configuratie op
        ConfigLoader.save_config(new_config, output_path, format)
        logger.info(f"Configuratie voor volgende run gegenereerd: {output_path}")
    
    @staticmethod
    def print_summary(results: List[Dict[str, Any]]) -> None:
        """
        Print een samenvatting naar de console.
        
        Args:
            results: List van applicatie analyse resultaten
        """
        needs_update = [r for r in results if r.get('needs_update', False)]
        
        print("\n" + "="*80)
        print("LCM ANALYSE SAMENVATTING")
        print("="*80)
        print(f"Totaal aantal applicaties: {len(results)}")
        print(f"Updates nodig: {len(needs_update)}")
        print(f"Up-to-date: {len(results) - len(needs_update)}")
        print("="*80)
        
        if needs_update:
            print("\nApplicaties die update nodig hebben:")
            print("-" * 80)
            for r in needs_update:
                print(f"  • {r['naam']}: {r['huidige_versie']} → {r['recommended_version']}")
        else:
            print("\n✅ Alle applicaties zijn up-to-date volgens de LCM-policy!")
        
        print("="*80 + "\n")
