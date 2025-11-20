# Changelog

Alle belangrijke wijzigingen aan dit project worden gedocumenteerd in dit bestand.

Het formaat is gebaseerd op [Keep a Changelog](https://keepachangelog.com/nl/1.0.0/),
en dit project hanteert [Semantic Versioning](https://semver.org/lang/nl/).

## [3.0.0] - 2025-11-20

### 🔄 MAJOR UPDATE - Nieuwe Update Policy Regels

**Breaking Changes:**
De LCM policy is volledig herzien volgens nieuwe bedrijfsregels. Dit is een breaking change omdat de policy logica fundamenteel anders is.

#### Nieuwe Policy Regels

**1. MAJOR Versie Updates**
- ✅ Upgrade naar de nieuwste mogelijke major versie
- ⚠️ **BEHALVE** bij x.0 of x.1 major releases → Wacht tot x.2
- Rationale: x.0 en x.1 releases zijn vaak nog instabiel; x.2 is bewezen stabiel

**2. MINOR Versie Updates**
- ✅ Maximaal 3 minor versies achterlopen toegestaan (was: 1 minor)
- Bij > 3 minor achter: Upgrade naar (nieuwste minor - 3)
- Rationale: Meer flexibiliteit maar voorkom grote achterstand

**3. PATCH Versie Updates**
- ✅ **Alleen** bij bekende bugs of security updates (was: max 2 patch achter)
- Geen automatische patch updates zonder security/bug flag
- Rationale: Stabiliteit - geen onnodige patch updates

### Gewijzigd

**Core Policy Engine (`lcm_policy.py`):**
- `MAX_MINOR_BEHIND`: 1 → **3** (verruiming)
- `MAX_PATCH_BEHIND`: 2 → **verwijderd** (alleen op basis van security flag)
- Nieuwe constante: `STABLE_MAJOR_MINOR = 2` (wacht tot x.2 bij nieuwe major)
- `calculate_recommended_version()`: Nieuwe parameter `has_security_bug: bool = False`
- `needs_update()`: Nieuwe parameter `has_security_bug: bool = False`
- `get_policy_status()`: Nieuwe parameter `has_security_bug: bool = False`
- Nieuwe veld in status: `is_latest_major_stable` (check of major x.2+ is)

**Configuratie Schema:**
- Nieuw optioneel veld: `has_security_bug` (boolean, default: false)
- Dit veld triggert patch updates ook zonder minor versie verschil

**Tests (`tests/test_lcm_policy.py`):**
- 19 nieuwe/aangepaste test cases voor nieuwe policy regels
- Tests voor patch updates met/zonder security flag
- Tests voor major versie stabiliteit (x.0/x.1 vs x.2+)
- Tests voor minor versie grenzen (3 vs 4 minor achter)

**Demo Script (`demo_policy.py`):**
- 14 scenario's (was: 10) met nieuwe policy voorbeelden
- Voorbeelden van security flag gebruik
- Voorbeelden van unstabiele vs stabiele major versies
- Uitgebreide uitleg van nieuwe policy in samenvatting

**Documentatie:**
- **README.md**: Volledig herziene policy sectie met voorbeelden
- **config_example.yaml**: Toegevoegde `has_security_bug` voorbeelden
- **CHANGELOG.md**: Deze versie!

### Toegevoegd

**Policy Features:**
- 🔒 Security/bug flag voor gerichte patch updates
- 🎯 Major versie stabiliteit check (x.0/x.1 → wacht op x.2)
- 📊 Verbeterde minor versie flexibiliteit (max 3 achter)
- 🛡️ Conservatieve patch policy (alleen security/bugs)

**Test Coverage:**
- Test voor patch zonder security → geen update
- Test voor patch met security → wel update  
- Test voor unstabiele major (x.0, x.1) → geen upgrade
- Test voor stabiele major (x.2+) → wel upgrade
- Test voor 4-5 minor achter → upgrade naar (latest - 3)

### Verwijderd
- `MAX_PATCH_BEHIND` constante (niet meer relevant)
- Automatische patch updates zonder security rationale

### Migration Guide

**Voor bestaande configuraties:**

1. **Optioneel**: Voeg `has_security_bug: false` toe aan elke applicatie
   ```yaml
   applications:
     - naam: MyApp
       huidige_versie: "5.7.0"
       # ... andere velden ...
       has_security_bug: false  # Nieuw optioneel veld
   ```

2. **Patch Updates**: Als je patch updates wilt, zet `has_security_bug: true`

3. **Major Versie Verwachtingen**: 
   - Oude policy: Major upgrades werden altijd aanbevolen
   - Nieuwe policy: x.0 en x.1 major versies worden overgeslagen (wacht op x.2)

4. **Minor Versie Flexibiliteit**:
   - Oude policy: Max 1 minor achter
   - Nieuwe policy: Max 3 minor achter (meer flexibiliteit)

**Gedragswijzigingen:**

| Scenario | Oude Policy (v2.0) | Nieuwe Policy (v3.0) |
|----------|-------------------|---------------------|
| Patch 5.7.0 → 5.7.5 (geen security) | ⚠️ Update (> 2 patch) | ✅ Geen update |
| Patch 5.7.0 → 5.7.5 (met security) | ⚠️ Update (> 2 patch) | ⚠️ Update (security) |
| Minor 5.3.0 → 5.7.3 (4 achter) | ⚠️ Update naar 5.6.3 | ⚠️ Update naar 5.4.3 |
| Major 5.7.3 → 6.0.5 | ⚠️ Update naar 6.0.5 | ✅ Geen update (wacht op 6.2) |
| Major 5.7.3 → 6.2.0 | ⚠️ Update naar 6.2.0 | ⚠️ Update naar 6.2.0 |

## [2.0.0] - 2025-11-20

### Toegevoegd
- 🎯 **LCM Policy Engine**: Geïmplementeerde policy checker met max 1 minor + 2 patch versies achterstand
- 🌐 **Web Scraping**: Automatische versie detectie met BeautifulSoup en Requests
- 📊 **Dual Reporting**: 
  - Rapport A: Markdown rapport voor menselijke review
  - Rapport B: YAML/JSON configuratie voor volgende kwartaal run
- ⚙️ **Helm Chart Mapping**: Automatische detectie van compatibele Helm chart versies
- 🔄 **Kwartair Hergebruik**: Output kan direct gebruikt worden als input voor volgende run
- 📝 **Uitgebreide Logging**: Configureerbare logging met file en console output
- 🧪 **Unit Tests**: Tests voor policy logica en configuratie laden
- 📚 **Documentatie**: Uitgebreide README met voorbeelden en troubleshooting
- 🚀 **Quick Start Script**: Bash script voor snelle setup en installatie
- 🎨 **Demo Script**: Interactieve demonstratie van policy scenario's

### Modules
- `config_loader.py`: YAML/JSON configuratie inlezen en validatie
- `version_scraper.py`: Web scraping voor versie-informatie (applicaties + Helm)
- `lcm_policy.py`: LCM policy implementatie en versie berekeningen
- `report_generator.py`: Markdown en configuratie rapport generatie
- `lcm_tool.py`: Hoofd CLI applicatie met argumenten parsing

### Configuratie
- Ondersteuning voor YAML en JSON configuratiebestanden
- Validatie van verplichte velden (naam, huidige_versie, download_url, helm_repo_url, helm_chart_naam)
- Flexibele output formaten

### CLI Features
- `-c, --config`: Configuratiebestand (verplicht)
- `-o, --output-dir`: Output directory voor rapporten
- `-f, --format`: Output formaat (yaml/json)
- `--timeout`: HTTP request timeout configuratie
- `--log-level`: Logging niveau (DEBUG/INFO/WARNING/ERROR)
- `--log-file`: Optioneel log bestand

### Policy Specificaties
- **Max Minor Achterstand**: 1 versie
- **Max Patch Achterstand**: 2 versies (binnen dezelfde minor)
- Automatische berekening van aanbevolen versie
- Ondersteuning voor major versie verschillen
- Semantic versioning compliance via `packaging` library

### Error Handling
- Graceful degradation bij scraping fouten
- Continue processing bij individuele applicatie fouten
- Gedetailleerde error logging en rapportage
- Exit codes: 0 (OK), 1 (updates nodig), 2 (fout)

### Rapportage Features
- Samenvatting van alle applicaties
- Tabel met update noodzaak per applicatie
- Gedetailleerde informatie per applicatie
- Policy uitleg en versie verschillen
- Timestamps voor traceerbaarheid

### Testing
- Unit tests voor LCM Policy
- Unit tests voor ConfigLoader
- Test scenarios voor edge cases
- Demo script voor policy demonstratie

### Dependencies
- `requests>=2.31.0`: HTTP client
- `beautifulsoup4>=4.12.0`: HTML parsing
- `PyYAML>=6.0`: YAML support
- `packaging>=23.0`: Semantic versioning

### Documentatie
- README.md met volledige gebruiksinstructies
- Inline code documentatie (docstrings)
- Voorbeeld configuraties
- Troubleshooting sectie
- Kwartair workflow beschrijving

## [1.0.0] - Conceptuele Versie

### Concept
- Initiële concept voor LCM tool
- Basis requirements definitie

---

## Roadmap / Toekomstige Verbeteringen

### Potentiële Features voor v2.1
- [ ] Parallelle verwerking voor meerdere applicaties
- [ ] Caching mechanisme voor scraped data
- [ ] Support voor meer versie formaten (Maven, npm, etc.)
- [ ] Webhook notificaties bij updates
- [ ] HTML rapport generatie
- [ ] Database integratie voor historische data
- [ ] API endpoints voor CI/CD integratie
- [ ] Docker container support
- [ ] Kubernetes operator mode

### Verbeteringen
- [ ] Performance optimalisatie voor grote configuraties
- [ ] Meer intelligente versie detectie algoritmes
- [ ] Machine learning voor release note analyse
- [ ] Automatische rollback suggesties
- [ ] Dependency conflict detectie

---

**Notities:**
- Alle versies volgen [Semantic Versioning](https://semver.org/)
- Breaking changes worden aangekondigd in major versies
- Bug fixes en patches worden uitgebracht als patch versies
