# Migration Guide: v2.0 → v3.0

## 📋 Overzicht

Versie 3.0.0 introduceert **nieuwe update policy regels** die een breaking change vormen ten opzichte van v2.0. Dit document begeleidt je door de migratie.

---

## 🔴 Breaking Changes

### Policy Wijzigingen

| Aspect | v2.0 (Oud) | v3.0 (Nieuw) |
|--------|-----------|--------------|
| **Minor Achterstand** | Max 1 versie | Max **3 versies** |
| **Patch Updates** | Max 2 versie achter | **Alleen** bij security/bug flag |
| **Major Upgrades** | Altijd naar latest | Wacht tot **x.2** (niet x.0/x.1) |

### API Wijzigingen

Alle policy functies hebben nu een extra optionele parameter:

```python
# Oud (v2.0)
LCMPolicy.calculate_recommended_version(current, latest)
LCMPolicy.needs_update(current, latest)
LCMPolicy.get_policy_status(current, latest)

# Nieuw (v3.0)
LCMPolicy.calculate_recommended_version(current, latest, has_security_bug=False)
LCMPolicy.needs_update(current, latest, has_security_bug=False)
LCMPolicy.get_policy_status(current, latest, has_security_bug=False)
```

---

## 🔄 Configuratie Migratie

### Nieuwe Optionele Velden

Voeg het optionele veld `has_security_bug` toe aan je configuratie:

#### Voor (v2.0):
```yaml
applications:
  - naam: PostgreSQL
    huidige_versie: "14.5.0"
    download_url: "https://www.postgresql.org/ftp/source/"
    helm_repo_url: "https://artifacthub.io/packages/helm/bitnami/postgresql"
    helm_chart_naam: "postgresql"
```

#### Na (v3.0):
```yaml
applications:
  - naam: PostgreSQL
    huidige_versie: "14.5.0"
    download_url: "https://www.postgresql.org/ftp/source/"
    helm_repo_url: "https://artifacthub.io/packages/helm/bitnami/postgresql"
    helm_chart_naam: "postgresql"
    has_security_bug: false  # NIEUW: Optioneel veld (default: false)
```

### Security Flag Gebruik

Zet `has_security_bug: true` als:
- Er een bekende CVE is voor de applicatie
- Er kritieke bugs zijn die een patch update rechtvaardigen
- Vendor een security advisory heeft gepubliceerd

**Voorbeeld:**
```yaml
applications:
  - naam: Log4j
    huidige_versie: "2.14.0"
    # ... andere velden ...
    has_security_bug: true  # CVE-2021-44228 (Log4Shell)
```

---

## 📊 Gedragswijzigingen - Voorbeelden

### Scenario 1: Patch Updates

**Situatie:** Huidige 5.7.0 → Laatste 5.7.5

| v2.0 | v3.0 zonder security | v3.0 met security |
|------|---------------------|-------------------|
| ⚠️ Update (> 2 patch) | ✅ Geen update | ⚠️ Update |

**Actie:** Als je patch updates wilt, zet `has_security_bug: true`

---

### Scenario 2: Minor Achterstand

**Situatie:** Huidige 5.5.0 → Laatste 5.8.3 (3 minor achter)

| v2.0 | v3.0 |
|------|------|
| ⚠️ Update naar 5.6.3 (max 1 minor) | ✅ Update naar 5.8.3 (binnen 3 minor) |

**Actie:** Geen - nieuwe policy is flexibeler

---

### Scenario 3: Grote Minor Achterstand

**Situatie:** Huidige 5.3.0 → Laatste 5.7.3 (4 minor achter)

| v2.0 | v3.0 |
|------|------|
| ⚠️ Update naar 5.4.3 (current+1) | ⚠️ Update naar 5.4.3 (latest-3) |

**Actie:** Beide adviseren 5.4.3, maar om andere redenen

---

### Scenario 4: Nieuwe Major Versie (x.0)

**Situatie:** Huidige 5.7.3 → Laatste 6.0.5

| v2.0 | v3.0 |
|------|------|
| ⚠️ Update naar 6.0.5 | ✅ Geen update (wacht op 6.2) |

**Actie:** Verwacht geen major upgrade totdat x.2 beschikbaar is

---

### Scenario 5: Stabiele Major Versie (x.2+)

**Situatie:** Huidige 5.7.3 → Laatste 6.2.0

| v2.0 | v3.0 |
|------|------|
| ⚠️ Update naar 6.2.0 | ⚠️ Update naar 6.2.0 |

**Actie:** Geen - beide adviseren upgrade

---

## ✅ Migratie Checklist

### Stap 1: Backup
- [ ] Backup je huidige configuratiebestanden
- [ ] Bewaar oude rapporten voor vergelijking

### Stap 2: Code Update
- [ ] Update naar versie 3.0.0
- [ ] Run `pip install -r requirements.txt` (dependencies ongewijzigd)

### Stap 3: Configuratie Aanpassen
- [ ] Voeg `has_security_bug: false` toe aan alle applicaties (optioneel maar aanbevolen)
- [ ] Identificeer applicaties met bekende security issues
- [ ] Zet `has_security_bug: true` voor die applicaties

### Stap 4: Testen
- [ ] Run demo script: `python demo_policy.py`
- [ ] Run unit tests: `python -m unittest tests.test_lcm_policy -v`
- [ ] Test met je eigen configuratie: `python lcm_tool.py -c je_config.yaml`

### Stap 5: Valideren
- [ ] Vergelijk nieuwe rapporten met oude rapporten
- [ ] Check of major x.0/x.1 versies niet meer worden aanbevolen
- [ ] Verifieer dat patch updates alleen met security flag gebeuren
- [ ] Controleer of minor flexibiliteit toegenomen is

### Stap 6: Documentatie
- [ ] Update interne documentatie met nieuwe policy regels
- [ ] Communiceer wijzigingen naar stakeholders
- [ ] Train team members op nieuwe gedrag

---

## 🐛 Troubleshooting

### "Geen patch updates meer"
**Probleem:** v3.0 adviseert geen patch update, terwijl v2.0 dat wel deed.

**Oplossing:** Dit is expected gedrag. Zet `has_security_bug: true` als patch update gewenst is.

---

### "Major upgrade wordt overgeslagen"
**Probleem:** v3.0 adviseert geen upgrade naar major 6.0 of 6.1.

**Oplossing:** Dit is expected gedrag. De nieuwe policy wacht op x.2 voor stabiliteit. Wacht tot 6.2 beschikbaar is.

---

### "Meer minor achterstand toegestaan"
**Probleem:** v3.0 accepteert 3 minor versies achterstand, v2.0 slechts 1.

**Oplossing:** Dit is expected gedrag. De nieuwe policy is flexibeler maar geeft wel een aanbeveling om te upgraden.

---

## 📞 Support

Bij vragen over de migratie:
1. Lees de [CHANGELOG.md](./CHANGELOG.md) voor gedetailleerde wijzigingen
2. Check de [README.md](./README.md) voor updated documentatie
3. Run `python demo_policy.py` voor voorbeelden
4. Neem contact op met het development team

---

## 🎯 Rationale Nieuwe Policy

### Waarom deze wijzigingen?

**1. Major Stabiliteit (x.2 regel)**
- x.0 releases bevatten vaak kinderziektes
- x.1 releases zijn vaak eerste bugfixes
- x.2 releases zijn bewezen stabiel in productie
- **Voordeel:** Minder breaking changes en onverwachte issues

**2. Minor Flexibiliteit (max 3)**
- Geeft meer ruimte voor planning
- Vermindert update druk
- Blijft binnen supportbare range
- **Voordeel:** Betere resource planning en minder urgente updates

**3. Gerichte Patches (security only)**
- Patch updates brengen risico zonder veel voordeel
- Alleen security/bugs rechtvaardigen patch update risico
- Vermindert test overhead
- **Voordeel:** Stabielere omgeving met minder wijzigingen

---

**Document Versie:** 1.0  
**Datum:** November 2025  
**Voor LCM Tool:** v3.0.0
