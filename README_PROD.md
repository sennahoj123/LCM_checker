# LCM Tool v3.0 - Lifecycle Management POC

Automatische lifecycle management tool voor applicaties met GitHub scraping en policy-based updates.

## 🎯 Overzicht

Deze tool automatiseert het proces van applicatie updates door:
1. GitHub releases te scrapen voor de laatste versies
2. LCM policy regels toe te passen
3. Update aanbevelingen te genereren
4. Deployment plannen te maken

## 📋 Update Policy Regels (v3.0)

1. **MAJOR versie**: Upgrade naar nieuwste, maar wacht bij x.0/x.1 tot x.2 (stabiel)
2. **MINOR versie**: Max 3 versies achter toegestaan
3. **PATCH versie**: Alleen bij security/bug fixes (via `has_security_bug` flag)

## 🚀 Quick Start

### Installatie

```bash
pip install -r requirements.txt
```

### Workflow

```bash
# Stap 1: Analyseer (scrape GitHub + policy check)
python lcm_processor.py analyze apps_inventory.yaml

# Stap 2: Review en bewerk output/apps_analysis_*.yaml indien nodig

# Stap 3: Valideer en genereer deployment plan
python lcm_processor.py validate output/apps_analysis_*.yaml

# Stap 4: Voer deployments uit volgens deployment_plan_*.yaml

# Stap 5: Update inventory met nieuwe versies
python lcm_processor.py update-inventory output/apps_validated_*.yaml
```

## 📂 Bestandsstructuur

```
├── apps_inventory.yaml              # Basis inventaris (jij beheert)
├── lcm_processor.py                 # Hoofd script
├── requirements.txt                 # Python dependencies
├── README.md                        # Deze file
│
├── src/                             # Source modules
│   ├── config_loader.py
│   ├── lcm_policy.py                # Policy engine
│   ├── version_scraper.py           # GitHub scraping
│   └── report_generator.py
│
├── output/                          # Gegenereerde bestanden
│   ├── apps_analysis_*.yaml         # Analyse resultaat (te reviewen)
│   ├── apps_validated_*.yaml        # Gevalideerde versie (audit trail)
│   └── deployment_plan_*.yaml       # Deployment instructies
│
└── tests/                           # Unit tests
    └── test_lcm_policy.py
```

## 📝 Configuratie

### apps_inventory.yaml

```yaml
applications:
  - name: Nexus
    current_version: "3.86.2"
    github_url: "https://github.com/sonatype/nexus-public/releases"
    helm_chart_url: ""                    # Optioneel
    helm_chart_name: ""                   # Optioneel
    has_security_bug: false               # true = force patch update
```

### Velden

| Veld | Beschrijving | Verplicht |
|------|--------------|-----------|
| `name` | Applicatie naam | ✅ |
| `current_version` | Huidige versie | ✅ |
| `github_url` | GitHub releases URL | ✅ |
| `helm_chart_url` | Helm chart URL | ❌ |
| `helm_chart_name` | Helm chart naam | ❌ |
| `has_security_bug` | Security/bug flag | ❌ (default: false) |

## 📊 Output Bestanden

### 1. apps_analysis_*.yaml
Analyse resultaat met aanbevelingen. **Je kunt dit bestand handmatig aanpassen** voor de versies.

### 2. apps_validated_*.yaml
Bewaarde versie voor audit trail en version control.

### 3. deployment_plan_*.yaml
Simpel overzicht van te deployen componenten:

```yaml
updates:
  - name: SonarQube
    version: "25.11.0"
    helm_chart: "N/A"
```

## 🔄 Kwartaal Cyclus

1. **Kwartaal 1**: Run analyse → Review → Deploy → Update inventory
2. **Kwartaal 2**: Start opnieuw met bijgewerkte `apps_inventory.yaml`
3. Herhaal elke 3 maanden

## 🧪 Testing

```bash
# Run unit tests
python -m unittest tests.test_lcm_policy -v

# Test met live GitHub URLs
python lcm_processor.py analyze apps_inventory.yaml
```

## 📚 Policy Voorbeelden

### Major Upgrade
```
Huidige: 5.7.3 → Laatste: 6.0.5
Beslissing: ❌ Geen update (6.0 nog instabiel, wacht op 6.2)

Huidige: 5.7.3 → Laatste: 6.2.0
Beslissing: ✅ Update naar 6.2.0 (stabiel)
```

### Minor Flexibiliteit
```
Huidige: 5.4.0 → Laatste: 5.7.3
Beslissing: ✅ Update (3 minor achter, binnen limiet)

Huidige: 5.3.0 → Laatste: 5.7.3
Beslissing: ✅ Update naar 5.4.3 (4 minor achter, max 3 toegestaan)
```

### Patch Updates
```
Huidige: 5.7.0 → Laatste: 5.7.5 (has_security_bug: false)
Beslissing: ❌ Geen update (geen security flag)

Huidige: 5.7.0 → Laatste: 5.7.5 (has_security_bug: true)
Beslissing: ✅ Update naar 5.7.5 (security fix)
```

## 🔧 Dependencies

- `requests>=2.31.0` - HTTP client voor scraping
- `beautifulsoup4>=4.12.0` - HTML parsing
- `PyYAML>=6.0` - YAML support
- `packaging>=23.0` - Semantic versioning

## 📄 Documentatie

- `CHANGELOG.md` - Versie geschiedenis en wijzigingen
- `MIGRATION_GUIDE_v3.md` - Migratie van v2.0 naar v3.0

## 📧 Support

Voor vragen of problemen, neem contact op met het development team.

---

**Versie**: 3.0.0  
**Datum**: November 2025
