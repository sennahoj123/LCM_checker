#!/usr/bin/env python3
"""
LCM Processor - Lifecycle Management voor Applicaties

Workflow:
1. analyze:          Scrape GitHub + Policy check → apps_analysis.yaml
2. validate:         Handmatige review → apps_validated.yaml + deployment_plan.yaml
3. update-inventory: Update apps_inventory.yaml met nieuwe versies
"""

import argparse
import logging
import sys
from pathlib import Path
from datetime import datetime
import yaml

from src.version_scraper import VersionScraper, HelmChartScraper
from src.lcm_policy import LCMPolicy


# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class LCMProcessor:
    """Hoofdklasse voor LCM processing."""
    
    def __init__(self, timeout: int = 15):
        """Initialize LCM processor."""
        self.version_scraper = VersionScraper(timeout=timeout)
        self.helm_scraper = HelmChartScraper(timeout=timeout)
        self.policy = LCMPolicy()
        
    def analyze(self, inventory_file: str, output_dir: str = "output") -> str:
        """
        Stap 1: Analyseer applicaties (scrape + policy check).
        
        Args:
            inventory_file: Path naar apps_inventory.yaml
            output_dir: Output directory
            
        Returns:
            Path naar gegenereerde analysis file
        """
        logger.info("="*80)
        logger.info("STAP 1: ANALYSE - Scraping GitHub & Policy Check")
        logger.info("="*80)
        
        # Lees inventory
        with open(inventory_file, 'r') as f:
            inventory = yaml.safe_load(f)
        
        applications = inventory.get('applications', [])
        logger.info(f"Gevonden {len(applications)} applicatie(s) in inventory")
        
        # Analyseer elke applicatie
        results = []
        for app in applications:
            logger.info(f"\n{'='*80}")
            logger.info(f"Analyseren: {app['name']}")
            logger.info(f"{'='*80}")
            
            result = self._analyze_application(app)
            results.append(result)
        
        # Genereer analysis file
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        analysis_file = output_path / f"apps_analysis_{timestamp}.yaml"
        
        analysis_data = {
            'metadata': {
                'generated_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'policy_version': '3.0.0',
                'source_file': inventory_file
            },
            'applications': results
        }
        
        with open(analysis_file, 'w') as f:
            yaml.dump(analysis_data, f, default_flow_style=False, sort_keys=False)
        
        logger.info(f"\n{'='*80}")
        logger.info(f"✅ Analyse compleet!")
        logger.info(f"Output: {analysis_file}")
        logger.info(f"{'='*80}")
        logger.info(f"\n📋 VOLGENDE STAP:")
        logger.info(f"1. Review en bewerk: {analysis_file}")
        logger.info(f"2. Run: python lcm_processor.py validate {analysis_file}")
        logger.info("")
        
        return str(analysis_file)
    
    def _analyze_application(self, app: dict) -> dict:
        """Analyseer een enkele applicatie."""
        name = app['name']
        current_version = app['current_version']
        github_url = app['github_url']
        helm_url = app.get('helm_chart_url', '')
        helm_name = app.get('helm_chart_name', '')
        current_helm_version = app.get('helm_chart_version', '')
        has_security = app.get('has_security_bug', False)
        
        result = {
            'name': name,
            'current_version': current_version,
            'current_helm_version': current_helm_version,
            'github_url': github_url,
        }
        
        # Stap 1: Scrape laatste versie
        logger.info(f"  → Scraping GitHub releases...")
        latest_version = self.version_scraper.get_latest_stable_version(github_url, name)
        
        if not latest_version:
            logger.warning(f"  ⚠️  Kon geen versie ophalen")
            result.update({
                'latest_version': 'N/A',
                'recommended_version': current_version,
                'needs_update': False,
                'policy_status': {
                    'error': 'Kon laatste versie niet ophalen'
                },
                'helm_chart_version': 'N/A'
            })
            return result
        
        logger.info(f"  ✅ Laatste versie: {latest_version}")
        result['latest_version'] = latest_version
        
        # Stap 2: Policy evaluatie
        logger.info(f"  → Policy evaluatie...")
        status = self.policy.get_policy_status(
            current_version, 
            latest_version,
            has_security
        )
        
        result['recommended_version'] = status['recommended_version']
        result['needs_update'] = status['needs_update']
        
        # Policy status details
        policy_info = {
            'within_policy': status['within_policy'],
            'major_diff': status['major_diff'],
            'minor_diff': status.get('minor_diff'),
            'patch_diff': status.get('patch_diff'),
        }
        
        if status['needs_update']:
            # Bepaal reden
            if status['major_diff'] > 0 and not status.get('is_latest_major_stable', True):
                policy_info['reason'] = f"Major versie {status['latest_stable_version'].split('.')[0]}.0/x.1 nog instabiel, wacht op x.2"
            elif status.get('minor_diff') is not None and status.get('minor_diff', 0) > 3:
                policy_info['reason'] = f"{status.get('minor_diff')} minor versies achter (max 3), upgrade naar (nieuwste - 3)"
            elif status.get('minor_diff') is not None and status.get('minor_diff', 0) > 0:
                policy_info['reason'] = f"{status.get('minor_diff')} minor versie(s) achter"
            elif status['major_diff'] > 0:
                policy_info['reason'] = f"Major versie upgrade ({status['major_diff']} major verschil)"
            elif has_security:
                policy_info['reason'] = "Security/bug fix vereist"
            else:
                policy_info['reason'] = "Update aanbevolen"
            
            logger.info(f"  ⚠️  Update nodig: {current_version} → {status['recommended_version']}")
            logger.info(f"     Reden: {policy_info['reason']}")
        else:
            policy_info['reason'] = "Binnen policy grenzen, geen update nodig"
            logger.info(f"  ✅ Geen update nodig")
        
        result['policy_status'] = policy_info
        
        # Stap 3: Helm chart (optioneel)
        if helm_url and status['needs_update']:
            logger.info(f"  → Helm chart versie ophalen...")
            helm_version = self.helm_scraper.get_helm_chart_version(
                helm_url,
                status['recommended_version'],
                helm_name
            )
            # Als scraping faalt, gebruik huidige Helm versie als basis
            result['helm_chart_version'] = helm_version or current_helm_version or 'N/A'
            if helm_version:
                logger.info(f"  ✅ Helm chart: {helm_version}")
            else:
                logger.info(f"  ⚠️  Kon Helm chart niet ophalen")
                if current_helm_version:
                    logger.info(f"  ℹ️  Huidige Helm chart versie: {current_helm_version}")
        else:
            result['helm_chart_version'] = current_helm_version or 'N/A'
            if not helm_url:
                logger.info(f"  ℹ️  Geen Helm chart geconfigureerd")
        
        return result
    
    def validate(self, analysis_file: str, output_dir: str = "output") -> tuple:
        """
        Stap 2: Valideer analysis en genereer deployment plan.
        
        Args:
            analysis_file: Path naar apps_analysis_*.yaml
            output_dir: Output directory
            
        Returns:
            Tuple van (validated_file, deployment_plan_file)
        """
        logger.info("="*80)
        logger.info("STAP 2: VALIDATIE - Genereer Deployment Plan")
        logger.info("="*80)
        
        # Lees analysis file
        with open(analysis_file, 'r') as f:
            analysis = yaml.safe_load(f)
        
        applications = analysis.get('applications', [])
        
        # Filter applicaties die update nodig hebben
        updates = []
        for app in applications:
            if app.get('needs_update', False):
                updates.append({
                    'name': app['name'],
                    'current_version': app['current_version'],
                    'approved_version': app['recommended_version'],
                    'helm_chart_version': app.get('helm_chart_version', 'N/A'),
                    'notes': app.get('policy_status', {}).get('reason', '')
                })
        
        # Genereer validated file
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        validated_file = output_path / f"apps_validated_{timestamp}.yaml"
        
        validated_data = {
            'metadata': {
                'validated_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'source_analysis': str(analysis_file)
            },
            'applications': updates
        }
        
        with open(validated_file, 'w') as f:
            yaml.dump(validated_data, f, default_flow_style=False, sort_keys=False)
        
        logger.info(f"✅ Validated file: {validated_file}")
        
        # Genereer deployment plan (simpel formaat)
        deployment_file = output_path / f"deployment_plan_{timestamp}.yaml"
        
        deployment_updates = []
        for app in updates:
            deployment_updates.append({
                'name': app['name'],
                'version': app['approved_version'],
                'helm_chart': app['helm_chart_version']
            })
        
        deployment_data = {
            'metadata': {
                'generated_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            },
            'updates': deployment_updates
        }
        
        with open(deployment_file, 'w') as f:
            # Custom formatting voor leesbaarheid
            f.write(f"# Deployment Plan - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"# Componenten die geüpdatet moeten worden\n\n")
            f.write("updates:\n")
            for update in deployment_updates:
                f.write(f"  - name: {update['name']}\n")
                f.write(f"    te_updaten_app_version: {update['version']}\n")
                f.write(f"    te_updaten_chart_version: {update['helm_chart']}\n")
                f.write(f"\n")
        
        logger.info(f"✅ Deployment plan: {deployment_file}")
        
        logger.info(f"\n{'='*80}")
        logger.info(f"✅ Validatie compleet!")
        logger.info(f"{'='*80}")
        logger.info(f"\n📋 VOLGENDE STAP:")
        logger.info(f"1. Review deployment plan: {deployment_file}")
        logger.info(f"2. Na deployment, update inventory:")
        logger.info(f"   python lcm_processor.py update-inventory {validated_file}")
        logger.info("")
        
        return str(validated_file), str(deployment_file)
    
    def update_inventory(self, validated_file: str, inventory_file: str = "apps_inventory.yaml"):
        """
        Stap 3: Update inventory met gevalideerde versies.
        
        Args:
            validated_file: Path naar apps_validated_*.yaml
            inventory_file: Path naar apps_inventory.yaml
        """
        logger.info("="*80)
        logger.info("STAP 3: UPDATE INVENTORY - Bijwerken met nieuwe versies")
        logger.info("="*80)
        
        # Lees validated file
        with open(validated_file, 'r') as f:
            validated = yaml.safe_load(f)
        
        # Lees huidige inventory
        with open(inventory_file, 'r') as f:
            inventory = yaml.safe_load(f)
        
        # Update versies
        updates = {app['name']: app['approved_version'] for app in validated.get('applications', [])}
        
        for app in inventory.get('applications', []):
            if app['name'] in updates:
                old_version = app['current_version']
                new_version = updates[app['name']]
                app['current_version'] = new_version
                logger.info(f"✅ {app['name']}: {old_version} → {new_version}")
        
        # Backup oude inventory
        backup_file = f"{inventory_file}.backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        Path(inventory_file).rename(backup_file)
        logger.info(f"💾 Backup: {backup_file}")
        
        # Schrijf nieuwe inventory
        with open(inventory_file, 'w') as f:
            yaml.dump(inventory, f, default_flow_style=False, sort_keys=False)
        
        logger.info(f"✅ Inventory updated: {inventory_file}")
        logger.info(f"\n{'='*80}")
        logger.info(f"✅ Inventory update compleet!")
        logger.info(f"{'='*80}\n")


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description='LCM Processor - Lifecycle Management voor Applicaties',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Workflow:
  1. Analyze:          python lcm_processor.py analyze apps_inventory.yaml
  2. Review & Edit:    Bewerk apps_analysis_*.yaml handmatig
  3. Validate:         python lcm_processor.py validate apps_analysis_*.yaml
  4. Deploy:           Voer updates uit volgens deployment_plan_*.yaml
  5. Update Inventory: python lcm_processor.py update-inventory apps_validated_*.yaml

Voorbeelden:
  python lcm_processor.py analyze apps_inventory.yaml
  python lcm_processor.py validate output/apps_analysis_20251120_143000.yaml
  python lcm_processor.py update-inventory output/apps_validated_20251120_143000.yaml
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Commands')
    
    # Analyze command
    analyze_parser = subparsers.add_parser('analyze', help='Stap 1: Analyseer applicaties')
    analyze_parser.add_argument('inventory', help='Path naar apps_inventory.yaml')
    analyze_parser.add_argument('-o', '--output-dir', default='output', help='Output directory')
    analyze_parser.add_argument('--timeout', type=int, default=15, help='Scraping timeout (seconden)')
    
    # Validate command
    validate_parser = subparsers.add_parser('validate', help='Stap 2: Valideer en genereer deployment plan')
    validate_parser.add_argument('analysis', help='Path naar apps_analysis_*.yaml')
    validate_parser.add_argument('-o', '--output-dir', default='output', help='Output directory')
    
    # Update inventory command
    update_parser = subparsers.add_parser('update-inventory', help='Stap 3: Update inventory met nieuwe versies')
    update_parser.add_argument('validated', help='Path naar apps_validated_*.yaml')
    update_parser.add_argument('-i', '--inventory', default='apps_inventory.yaml', help='Path naar apps_inventory.yaml')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    try:
        processor = LCMProcessor(timeout=getattr(args, 'timeout', 15))
        
        if args.command == 'analyze':
            processor.analyze(args.inventory, args.output_dir)
        elif args.command == 'validate':
            processor.validate(args.analysis, args.output_dir)
        elif args.command == 'update-inventory':
            processor.update_inventory(args.validated, args.inventory)
            
    except Exception as e:
        logger.error(f"❌ Error: {e}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    main()
