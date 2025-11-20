# LCM Tool v2.0 - Lifecycle Management voor Kritieke Applicaties

## 🎯 Overzicht

De **LCM Tool** is een robuust en geautomatiseerd Python-script voor het Lifecycle Management (LCM) van kritieke applicaties. Het identificeert automatisch de noodzaak tot updaten op basis van de nieuwste beschikbare versies en een gespecificeerde LCM-policy.

## ✨ Functionaliteit

### Kernfuncties
- ✅ **Automatische Versie Detectie**: Scraped de laatste stabiele versies van officiële download pagina's
- ✅ **LCM Policy Evaluatie**: Bepaalt update noodzaak op basis van versie achterstand (max 1 minor + 2 patch versies)
- ✅ **Helm Chart Mapping**: Haalt compatibele Helm chart versies op voor aanbevolen applicatie versies
- ✅ **Dual Reporting**: Genereert zowel mensleesbare Markdown rapporten als machine-leesbare configuraties
- ✅ **Kwartair Hergebruik**: Output configuratie kan direct gebruikt worden voor de volgende LCM-run

### LCM Policy Details

De tool hanteert de volgende **nieuwe bedrijfsregels**:

#### Update Policy Regels

**1. MAJOR Versie Updates**
- ✅ Upgrade naar de **nieuwste mogelijke major versie**
- ⚠️ **BEHALVE** bij x.0 of x.1 major releases → **Wacht tot x.2**
- Rationale: x.0 en x.1 releases zijn vaak nog instabiel; x.2 is bewezen stabiel

**2. MINOR Versie Updates**
- ✅ Maximaal **3 minor versies** achterlopen toegestaan (x-3)
- Bij > 3 minor achter: Upgrade naar (nieuwste minor - 3)
- Rationale: Voldoende flexibiliteit maar voorkom te grote achterstand

**3. PATCH Versie Updates**
- ✅ **Alleen** bij bekende bugs of security updates
- Geen automatische patch updates zonder security/bug flag
- Rationale: Stabiliteitsdoel - geen onnodige patch updates

#### Voorbeelden

##### Patch Updates
```
Scenario: Patch beschikbaar zonder security issue
Huidige: 5.7.0  →  Laatste: 5.7.5
Resultaat: ❌ Geen update (geen security flag)

Scenario: Patch beschikbaar MET security issue  
Huidige: 5.7.0  →  Laatste: 5.7.5  [🔒 Security]
Resultaat: ✅ Update naar 5.7.5
```

##### Minor Updates
```
Scenario: 1 minor achter (binnen policy)
Huidige: 5.6.0  →  Laatste: 5.7.3
Resultaat: ✅ Update naar 5.7.3

Scenario: 3 minor achter (grenswaarde)
Huidige: 5.4.0  →  Laatste: 5.7.3
Resultaat: ✅ Update naar 5.7.3

Scenario: 4 minor achter (buiten policy)
Huidige: 5.3.0  →  Laatste: 5.7.3
Resultaat: ✅ Update naar 5.4.3 (nieuwste - 3)
```

##### Major Updates
```
Scenario: Stabiele major versie (x.2+)
Huidige: 5.7.3  →  Laatste: 6.2.0
Resultaat: ✅ Update naar 6.2.0

Scenario: Instabiele major versie (x.0)
Huidige: 5.7.3  →  Laatste: 6.0.5
Resultaat: ❌ Geen update (wacht tot 6.2)

Scenario: Instabiele major versie (x.1)
Huidige: 5.7.3  →  Laatste: 6.1.0
Resultaat: ❌ Geen update (wacht tot 6.2)
```

## 📋 Vereisten

### Python Versie
- Python 3.8 of hoger

### Dependencies
```txt
requests>=2.31.0
beautifulsoup4>=4.12.0
PyYAML>=6.0
packaging>=23.0
```

## 🚀 Installatie

### 1. Clone of download het project
```bash
cd /home/iedeadu/ilt/poc_LCM
```

### 2. Installeer dependencies
```bash
pip install -r requirements.txt
```

Of met een virtual environment (aanbevolen):
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# of
venv\Scripts\activate     # Windows

pip install -r requirements.txt
```

## 📝 Configuratie

### Configuratiebestand Structuur

Maak een YAML of JSON configuratiebestand met de volgende structuur:

#### YAML Voorbeeld (`config.yaml`):
```yaml
applications:
  - naam: SonarQube
    huidige_versie: "9.9.0"
    download_url: "https://www.sonarsource.com/products/sonarqube/downloads/"
    helm_repo_url: "https://artifacthub.io/packages/helm/sonarqube/sonarqube"
    helm_chart_naam: "sonarqube"
    has_security_bug: false  # Optioneel: true = force patch update
  
  - naam: PostgreSQL
    huidige_versie: "14.5.0"
    download_url: "https://www.postgresql.org/ftp/source/"
    helm_repo_url: "https://artifacthub.io/packages/helm/bitnami/postgresql"
    helm_chart_naam: "postgresql"
    has_security_bug: true   # Optioneel: trigger patch update voor security fix
```

#### JSON Voorbeeld (`config.json`):
```json
{
  "applications": [
    {
      "naam": "SonarQube",
      "huidige_versie": "9.9.0",
      "download_url": "https://www.sonarsource.com/products/sonarqube/downloads/",
      "helm_repo_url": "https://artifacthub.io/packages/helm/sonarqube/sonarqube",
      "helm_chart_naam": "sonarqube",
      "has_security_bug": false
    }
  ]
}
```

### Vereiste Velden

| Veld | Beschrijving | Verplicht |
|------|--------------|-----------|
| `naam` | Naam van de applicatie | ✅ Ja |
| `huidige_versie` | Momenteel geïnstalleerde versie (semver formaat: X.Y.Z) | ✅ Ja |
| `download_url` | URL naar officiële download/release pagina | ✅ Ja |
| `helm_repo_url` | URL naar Helm chart repository (bijv. Artifact Hub) | ✅ Ja |
| `helm_chart_naam` | Naam van de Helm chart | ✅ Ja |
| `has_security_bug` | Boolean flag voor bekende security/bug issue (triggert patch update) | ❌ Nee (default: false) |

## 🎮 Gebruik

### Basis Gebruik

```bash
python lcm_tool.py -c config.yaml
```

### Geavanceerde Opties

```bash
# Met custom output directory
python lcm_tool.py -c config.yaml -o my_reports/

# JSON output voor volgende run
python lcm_tool.py -c config.yaml -f json

# Met debug logging
python lcm_tool.py -c config.yaml --log-level DEBUG

# Met log bestand
python lcm_tool.py -c config.yaml --log-file lcm.log

# Custom timeout (voor langzame websites)
python lcm_tool.py -c config.yaml --timeout 60
```

### CLI Opties

```
-c, --config         Pad naar configuratiebestand (verplicht)
-o, --output-dir     Output directory voor rapporten (default: reports/)
-f, --format         Formaat voor volgende-run config: yaml of json (default: yaml)
--timeout            Timeout voor HTTP requests in seconden (default: 30)
--log-level          Logging level: DEBUG, INFO, WARNING, ERROR (default: INFO)
--log-file           Pad naar log bestand (optioneel)
```

## 📊 Output

De tool genereert twee rapporten:

### Rapport A: Update Noodzaak Rapport (Markdown)
- **Bestandsnaam**: `lcm_update_rapport_YYYYMMDD_HHMMSS.md`
- **Inhoud**:
  - Samenvatting van alle applicaties
  - Tabel met update noodzaak per applicatie
  - Gedetailleerde informatie per applicatie
  - Policy uitleg

**Voorbeeld output:**
```markdown
# LCM Update Rapport

**Gegenereerd op:** 2025-11-20 14:30:00
**Totaal aantal applicaties:** 3
**Applicaties die update nodig hebben:** 1

## Samenvatting - Updates Nodig

| Applicatie | Huidige Versie | Laatste Stabiele Versie | Aanbevolen Versie | Update Nodig? | Aanbevolen Helm Chart Versie |
|------------|----------------|-------------------------|-------------------|---------------|------------------------------|
| SonarQube  | 9.9.0          | 10.2.1                  | 10.0.0            | ✅ Ja         | 8.0.0                        |
```

### Rapport B: Configuratie voor Volgende Run (YAML/JSON)
- **Bestandsnaam**: `config_next_run_YYYYMMDD_HHMMSS.yaml` (of `.json`)
- **Inhoud**: Configuratiebestand met bijgewerkte versies, klaar voor de volgende kwartaal-run
- **Gebruik**: Dit bestand kan direct gebruikt worden als input voor de volgende LCM-run

## 🔄 Kwartair Workflow

### Eerste Run (Q1)
```bash
python lcm_tool.py -c config_Q1.yaml -o reports_Q1/
```

### Na Updates Uitvoeren
- Review het Markdown rapport
- Voer de aanbevolen updates uit
- (Optioneel) Pas de output config aan indien niet alle updates zijn uitgevoerd

### Volgende Run (Q2)
```bash
# Gebruik de gegenereerde config van Q1
python lcm_tool.py -c reports_Q1/config_next_run_*.yaml -o reports_Q2/
```

## 🏗️ Project Structuur

```
poc_LCM/
├── lcm_tool.py              # Hoofd CLI script
├── requirements.txt         # Python dependencies
├── config_example.yaml      # Voorbeeld configuratie
├── .gitignore              # Git ignore bestand
├── README.md               # Deze documentatie
│
├── src/                    # Bron code modules
│   ├── __init__.py
│   ├── config_loader.py    # Configuratie inlezen/opslaan
│   ├── version_scraper.py  # Web scraping voor versies
│   ├── lcm_policy.py       # LCM policy logica
│   └── report_generator.py # Rapport generatie
│
└── reports/                # Output directory (wordt aangemaakt)
    ├── lcm_update_rapport_*.md
    └── config_next_run_*.yaml
```

## 🧪 Testing & Validatie

### Test met Voorbeeld Configuratie
```bash
python lcm_tool.py -c config_example.yaml -o test_reports/
```

### Valideer Output
1. Check het Markdown rapport in `test_reports/`
2. Controleer de console output voor eventuele fouten
3. Bekijk het log bestand (indien gebruikt)

## 🔍 Troubleshooting

### Probleem: "Kon laatste stabiele versie niet ophalen"
**Oplossingen:**
- Controleer of de `download_url` bereikbaar is
- Verhoog de timeout: `--timeout 60`
- Check of de website een andere HTML-structuur gebruikt
- Bekijk de debug logs: `--log-level DEBUG`

### Probleem: "Geen compatibele Helm chart versie gevonden"
**Oplossingen:**
- Controleer of de `helm_repo_url` correct is
- De Helm chart pagina heeft mogelijk een andere structuur
- Voeg handmatig de Helm versie toe na inspectie van de repository

### Probleem: Dependencies installatie faalt
**Oplossingen:**
```bash
# Upgrade pip eerst
pip install --upgrade pip

# Installeer individueel
pip install requests beautifulsoup4 PyYAML packaging
```

## 📚 Technische Details

### Versie Extractie Strategie
De tool gebruikt meerdere methoden om versies te vinden:
1. Regex pattern matching voor semver (X.Y.Z)
2. Zoeken in HTML links, headers, en emphasis tags
3. Filteren van pre-release versies (alpha, beta, rc)
4. Sorteren met `packaging.version` voor betrouwbare vergelijking

### LCM Policy Implementatie
De policy checker:
1. Parsed versies met `packaging.version.parse()`
2. Extraheert MAJOR, MINOR, PATCH componenten
3. Berekent verschillen tussen current en latest
4. Bepaalt aanbevolen versie binnen policy grenzen

### Error Handling
- Graceful degradatie bij scraping fouten
- Continue processing bij individuele applicatie fouten
- Gedetailleerde logging voor debugging
- Exit codes: 0 (OK), 1 (updates nodig), 2 (fout)

## 🤝 Contributing

Suggesties voor verbetering:
- Voeg ondersteuning toe voor meer versie formaten
- Implementeer caching voor scraped data
- Voeg unit tests toe
- Implementeer parallelle verwerking voor meerdere applicaties

## 📄 Licentie

Internal gebruik voor Kwartair LCM Management

## 📧 Contact

Voor vragen of ondersteuning, neem contact op met het development team.

---

**Versie:** 3.0.0  
**Laatste Update:** November 2025  
**Breaking Change:** Nieuwe update policy regels - zie CHANGELOG.md voor details

