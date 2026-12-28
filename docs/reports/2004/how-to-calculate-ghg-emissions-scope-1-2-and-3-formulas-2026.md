---
title: 'How to Calculate GHG Emissions: Scope 1, 2 and 3 Formulas (2026)'
summary: This article explains the methodologies for calculating greenhouse gas (GHG)
  emissions across three scopes, based on the GHG Protocol Corporate Standard. It
  provides formulas and data sources for Scope 1 (direct emissions), Scope 2 (indirect
  emissions from purchased energy), and Scope 3 (all other indirect emissions). The
  content aligns with recognized standards and includes emission factors from various
  institutions.
source_year: 2004
date_added: 2026-12-28
date_updated: '2026-12-28'
content_type: report
domain:
- GHG
sdg: []
topics: greenhouse-gas-emissions scopes emission-factors calculation-methodology ghg-protocol
  data-sources
status: draft
source_file: how-to-calculate-ghg-emissions-scope-1-2-and-3-formulas-2026.html
source_url: https://www.sustainmetrics.net/methodology
source_type: standard
report_type: standards-guidance
---

# How to Calculate GHG Emissions: Scope 1, 2 and 3 Formulas

Greenhouse gas (GHG) emissions are calculated using standardized methodologies that categorize emissions into three scopes based on the GHG Protocol Corporate Standard. Scope 1 emissions are direct emissions from sources owned or controlled by an organization, such as fuel combustion and refrigerant leaks. Scope 2 emissions are indirect emissions from purchased electricity, heat, or steam, calculated using location-based or market-based methods. Scope 3 emissions encompass all other indirect emissions, including business travel, employee commuting, and supply chain activities. This article provides a detailed methodology for calculating GHG emissions using the formulas and data sources outlined in the GHG Protocol and other recognized standards [^1].

## Background

The calculation of GHG emissions is essential for organizations seeking to understand and mitigate their environmental impact. The GHG Protocol Corporate Standard, developed by the World Resources Institute (WRI) and the World Business Council for Sustainable Development (WBCSD), provides a framework for categorizing emissions into three scopes. This standard is widely adopted by companies and regulatory bodies for reporting and benchmarking purposes. The methodology described here is consistent with the GHG Protocol and incorporates data from various recognized sources, including the UK Department for Energy Security and Net Zero (DEFRA), the United States Environmental Protection Agency (EPA), ADEME, and Ember [^1].

## Scope 1 Emissions

Scope 1 emissions are direct emissions from sources owned or controlled by an organization. These include emissions from fuel combustion, company vehicles, fugitive refrigerant leaks, and on-site processes. The calculation of Scope 1 emissions involves multiplying the quantity of the emission source by the corresponding emission factor, which is typically expressed in kilograms of CO₂ equivalent (CO₂e) per unit of activity. For example, the formula for calculating emissions from stationary and mobile combustion is:

$$
\text{CO₂e (kg)} = \text{Quantity} \times \text{CO₂ factor (kg/unit)} + \text{Quantity} \times \text{CH₄ factor (g/unit)} \div 1,000 \times \text{GWP}_{\text{CH₄}} + \text{Quantity} \times \text{N₂O factor (g/unit)} \div 1,000 \times \text{GWP}_{\text{N₂O}}
$$

Where:
- CO₂ factor is in kilograms per unit of activity
- CH₄ factor is in grams per unit of activity
- N₂O factor is in grams per unit of activity
- GWP is the global warming potential, based on the IPCC Fifth Assessment Report (AR5) values [^1].

## Scope 2 Emissions

Scope 2 emissions are indirect emissions from purchased electricity, heat, or steam. These emissions are calculated using either a location-based method, which uses the average emissions factor for the region where the electricity is consumed, or a market-based method, which uses the emissions factor associated with the specific electricity source chosen by the organization. The GHG Protocol requires organizations to report both location-based and market-based Scope 2 emissions. For example, the formula for calculating electricity emissions using the location-based method is:

$$
\text{CO₂e (kg)} = \text{MWh} \times \text{CO₂ factor (lb/MWh)} \times 0.453592 + \text{MWh} \times \text{CH₄ factor (lb/MWh)} \times 0.453592 \times \text{GWP}_{\text{CH₄}} + \text{MWh} \times \text{N₂O factor (lb/MWh)} \times 0.453592 \times \text{GWP}_{\text{N₂O}}
$$

Where:
- CO₂ factor is in pounds of CO₂ per megawatt-hour (MWh)
- CH₄ factor is in pounds of CH₄ per MWh
- N₂O factor is in pounds of N₂O per MWh
- GWP is the global warming potential, based on the IPCC Fifth Assessment Report (AR5) values [^1].

## Scope 3 Emissions

Scope 3 emissions encompass all other indirect emissions, including business travel, employee commuting, freight, supply chain, and waste generated in operations. These emissions are calculated using a variety of methods, depending on the specific activity. For example, the formula for calculating emissions from business travel is:

$$
\text{CO₂e (kg)} = \text{Distance (km or miles)} \times \text{CO₂ factor (kg/unit)} + \text{Distance} \times \text{CH₄ factor (g/unit)} \div 1,000 \times \text{GWP}_{\text{CH₄}} + \text{Distance} \times \text{N₂O factor (g/unit)} \div 1,000 \times \text{GWP}_{\text{N₂0}}
$$

Where:
- CO₂ factor is in kilograms of CO₂ per kilometer or mile
- CH₄ factor is in grams of CH₄ per kilometer or mile
- N₂O factor is in grams of N₂O per kilometer or mile
- GWP is the global warming potential, based on the IPCC Fifth Assessment Report (AR5) values [^1].

## Emission Factors and Data Sources

Emission factors are used to convert activity data into GHG emissions. These factors are sourced from various recognized institutions, including the UK Department for Energy Security and Net Zero (DEFRA), the United States Environmental Protection Agency (EPA), ADEME, and Ember. For example, DEFRA provides pre-weighted CO₂e factors that already incorporate the CO₂, CH₄, and N₂O weighting, eliminating the need for additional GWP multiplication [^1].

## Calculation Method

ADEME factors are provided as **pre-calculated kg CO₂e per unit** (total poste non décomposé). This figure already includes CO₂, CH₄, N₂O, and other GHG contributions weighted by their GWP. No additional GWP multiplication is needed:

CO₂e (kg) = Quantity × ADEME factor (kg CO₂e / unit)

- • ADEME includes **food product lifecycle factors** from the AGRIBALYSE database — cradle-to-plate emissions for 2,500+ food items (unique to ADEME).
- • Component gases (CO₂ fossil, CH₄ fossil, CH₄ biogenic, N₂O, CO₂ biogenic) are available separately where the source data provides them.
- • Factors are primarily **France-specific** (grid electricity, transport modes, district heating). Some factors (fuels, materials, food) are applicable internationally.
- • Original data is in French. SustainMetrics translates all 450+ category labels to English while preserving French geographic proper nouns (e.g. Île-de-France).

## Source

**Source:** [data.ademe.fr/datasets/base-carboner](https://data.ademe.fr/datasets/base-carboner) — Licence Ouverte / Open Licence v2.0.

## Factor Differences

DEFRA, EPA, and ADEME may produce different emission factors for the same fuel or activity. This is expected and not an error. Key reasons:

| Factor | Impact | 
|---|---|
| **System boundary** | DEFRA separates WTT (well-to-tank) factors. ADEME often includes full lifecycle. EPA provides combustion-only for many fuels. | 
| **Fuel composition** | UK natural gas, US natural gas, and French gas mix differ in methane content and calorific value. | 
| **GWP version** | SustainMetrics uses AR5 for CH₄ and N₂O in all sources. Refrigerant values follow the edition: AR4 in EPA 2023, AR5 in 2024 and 2025, AR6 in 2026. See [Section 3](https://www.sustainmetrics.net/methodology#m3). | 
| **Unit conventions** | DEFRA uses metric (kg, kWh, litres). EPA uses US customary (short tons, MMBtu, gallons). | 
| **Update frequency** | DEFRA: annually (June). EPA: annually (Jan–Feb). ADEME: multiple times per year. | 

## Limitations

SustainMetrics provides emission estimates for **informational and planning purposes**. The following limitations apply:

- • Emission factors are default averages. Actual emissions vary by equipment efficiency, fuel quality, and operating conditions.
- • DEFRA factors are updated annually (usually June). EPA eGRID is updated every 1–2 years. ADEME Base Carbone is updated several times per year. Always check factor vintage for compliance reporting.
- • Scope 3 calculations using distance-based methods do not account for load factors, routing, or modal split variations.
- • Results should not be submitted to regulatory bodies (e.g. EU ETS, UK ETS, EPA mandatory reporting) without verification by a qualified GHG professional.
- • Market-based Scope 2 relies on user-declared certificates. SustainMetrics does not verify certificate validity or registry status.

## Standards Alignment

SustainMetrics aligns with the following standards. However, it is **not a substitute for third-party verification** required by ISO 14064-3 or EU CSRD.

| Standard | Relevance | 
|---|---|
| GHG Protocol Corporate Accounting & Reporting Standard (2004, revised) | Scope 1/2/3 definitions, calculation methodology, reporting principles | 
| GHG Protocol Scope 2 Guidance (2015) | Location-based vs market-based dual reporting, certificate hierarchy | 
| GHG Protocol Corporate Value Chain (Scope 3) Standard (2011) | 15 Scope 3 categories, T&D losses as Category 3 | 
| ISO 14064-1:2018 | Organisational-level GHG quantification and reporting | 
| IPCC AR5 (2014) | GWP values: CH₄ = 28, N₂O = 265 (100-year) | 
| DEFRA Environmental Reporting Guidelines (updated annually) | UK government methodology for company GHG reporting | 
| EPA Mandatory Reporting Rule (40 CFR Part 98) | US federal GHG reporting requirements (reference only) | 

For regulatory or third-party verified reporting, we recommend engaging a certified GHG verifier and referencing the [GHG Protocol](https://ghgprotocol.org) directly.

## References

[^1]: EFRAG. (2026). How to Calculate GHG Emissions: Scope 1, 2 and 3 Formulas. Retrieved from https://www.sustainmetrics.net/factors/defra/2026
