# SurviveOfflineProject

> **A Civilizational Operating System for Surviving & Thriving Without the Internet (or Electricity) — for Humans, Animals, and Local Ecosystems.**

[![License: CC BY-SA 4.0](https://img.shields.io/badge/Docs%20License-CC%20BY--SA%204.0-lightgrey.svg)](LICENSE.md)
[![Offline-First](https://img.shields.io/badge/Format-Offline--First%20%7C%20Print--Ready-green.svg)](#offline-first-philosophy)
[![Live Offline PWA](https://img.shields.io/badge/Live%20PWA-Install%20Offline-b45309.svg)](https://kovderuns.github.io/SurviveOfflineProject/)

**Live Offline Handbook (PWA):** **[https://kovderuns.github.io/SurviveOfflineProject/](https://kovderuns.github.io/SurviveOfflineProject/)** *(open once on your phone or laptop and tap "Add to Home Screen" — works 100% in Airplane Mode, or press `Ctrl+P` to print as a binder).*

![SurviveOffline Field Handbook Preview](assets/og-image.png)

---

## Why This Project Exists

Modern civilization runs on fragile, tightly coupled digital networks. A global or regional Internet and grid shutdown—whether triggered by **critical-infrastructure cyberattacks**, **Carrington-class solar storms**, **subsea cable sabotage**, **EMP/geopolitical conflict**, **severe pandemics**, or **prolonged extreme weather**—rapidly cascades into failures of banking, water pumps, supply chains, healthcare, and social trust.

Most existing offline survival projects (such as Kiwix, Internet-in-a-Box, or local-LLM appliances) assume you still have **electricity, working computers, and technical expertise**, and they focus almost exclusively on human stockpiling.

**SurviveOfflineProject** bridges the gaps they leave behind:
1. **Zero-Tech & Zero-Electricity Ready:** Designed for ordinary urban and rural households even if the power grid and electronics fail permanently.
2. **Humans + Animals + Ecosystems as One Organism:** Integrates companion animals, livestock, veterinary triage, and local ecological stewardship into every phase.
3. **Mental Health & Digital Withdrawal First:** Addresses acute social-media withdrawal, panic attacks, and information starvation in the first hours of a blackout.
4. **Local Governance, Barter & Zero-Telephone Comms:** Provides civilian leadership models, analog communication networks, and post-digital economic transitions.
5. **Civilizational Continuity (Ancient Wisdom + First Principles):** Combines modern physics/engineering with millennia-tested ancient resilience systems—compressed into printable booklets, stories, and memorizable **"Survival Sutras."**

---

## The 4 Infrastructure Impact Tiers

Rather than organizing survival by speculative causes, all playbooks map to **what infrastructure is actually down**:

| Tier | Internet | Electricity | Hardware / GPS | Example Triggers |
| :--- | :--- | :--- | :--- | :--- |
| **Tier 1: Net-Dark** | Down | Grid Intact | Working | AI kill-switch, BGP/DNS collapse, cable sabotage |
| **Tier 2: Brownout** | Down | Intermittent | Mostly Working | Smart-grid cyberattack, pandemic workforce loss |
| **Tier 3: Blackout** | Down | Out (Months–Years) | Local Devices Work | Carrington-class CME, regional war |
| **Tier 4: Scorched / Analog** | Down | Out (Long-Term) | Fried / Unusable | HEMP, extreme geomagnetic storm, EM jamming |

See [`00-prepare-before-day-0/scenarios-and-tiers.md`](00-prepare-before-day-0/scenarios-and-tiers.md) for the full threat model.

---

## Repository Map

```text
SurviveOfflineProject/
├── README.md                                  # Project manifesto & overview
├── ARCHITECTURE.md                            # Cognitive design principles & multi-medium strategy
├── CONTRIBUTING.md                            # Citation standards, safety gates & localization guide
├── LICENSE.md                                 # Dual license (CC BY-SA 4.0 for docs, MIT for tools)
│
├── 00-prepare-before-day-0/
│   ├── scenarios-and-tiers.md                 # Full threat taxonomy (AI, natural, geopolitical, cosmic) & Tiers
│   ├── before-day-0.md                        # What to prepare TODAY while Internet & grid still work
│   └── expert-roster.md                       # Interdisciplinary domain experts who design & review this guide
│
├── 01-emergency-first-72h/
│   └── first-72-hours.md                      # Hour-by-hour triage: water capture, fire, high-rises & accessibility
│
├── 02-health-water-sanitation/
│   └── water-health-sanitation.md             # Zero-tech water purification, austere first aid, chronic meds & toilets
│
├── 03-animals-and-ecosystems/
│   └── animals-and-ecosystems.md              # Companion animals, livestock, strays/rabies & local ecological care
│
├── 04-mind-and-culture/
│   └── digital-detox-and-pfa.md               # Social media withdrawal, panic triage & solar/analog culture
│
├── 05-community-governance/
│   ├── crisis-councils.md                     # 5-role civilian councils, village vs. megacity scaling & open ledgers
│   └── barter-and-comms.md                    # Barter -> mutual credit, zero-phone comms, diplomacy & reconnection
│
├── 06-long-term-continuity/
│   └── ancient-wisdom-and-urban-mine.md       # Urban salvage, 5 chemistries, passive energy, living food & guilds
│
├── 07-bootstrap-kernel/
│   └── survival-sutras-and-simulations.md     # Pocket Sutras, tabletop crisis drills & field ratios
│
├── regional-packs/
│   ├── tropical-monsoon.md                    # Climate Pack: Tropical floods, humidity & vector control
│   ├── sub-zero-winter.md                     # Climate Pack: Freezing blackouts (-20°C+), pipes, CO & snow water
│   └── arid-extreme-heat.md                   # Climate Pack: Extreme heatwaves (35–45°C+), dust storms & cooling
│
└── scripts/
    └── build_offline_book.py                  # Zero-dependency single-file HTML / print-to-PDF handbook builder
```

---

## Build the Offline Handbook & Installable PWA

Generate the self-contained HTML handbook + Offline PWA assets (`manifest.json`, `sw.js`, `icon.svg`) using zero external dependencies:

```bash
python3 scripts/build_offline_book.py
# Output: dist/SurviveOfflineHandbook.html + dist/index.html + PWA files
```

Once this repository is published with **GitHub Pages** enabled (`Settings → Pages → Source: GitHub Actions`), the site auto-deploys as an **installable Offline PWA** (tap *"Add to Home Screen"* on Android/iOS to keep the entire handbook available in Airplane Mode) via [`.github/workflows/publish-handbook.yml`](.github/workflows/publish-handbook.yml).

---

## Offline-First Philosophy

Every document in this repository is authored in **plain, dependency-free Markdown** so it can be distributed across **three redundant survival layers**:
1. **Digital Offline:** Cloned to USB drives, SD cards, e-readers, or bundled alongside Kiwix / Appropedia.
2. **Physical Paper:** Formatted cleanly to print into waterproof household and neighborhood binders.
3. **Living Human Memory:** Distilled into 1-line **Survival Sutras**, tabletop drills, and stories that survive even if paper and electronics are lost.

---

## Complementary Open-Source Projects

We aim to **complement, not duplicate** existing open-knowledge initiatives:
* **Kiwix** & **Internet-in-a-Box (IIAB)** — Offline Wikipedia & digital reference libraries.
* **Appropedia** — Open-source appropriate technology wiki.
* **Hesperian Health Guides** — Open-access austere medical manuals (*Where There Is No Doctor*).
* **Open Source Ecology** — Open blueprints for civilization-scale machinery.
* **Meshtastic** — Off-grid LoRa mesh communications.

---

## Safety Disclaimer & Citations

This project is an open-source educational and disaster-preparedness initiative. It is **not** a substitute for licensed medical, veterinary, engineering, or emergency services when available. All medical, veterinary, sanitation, and water protocols cite authoritative institutional field manuals—see [`SOURCES.md`](SOURCES.md) for direct links and [`CONTRIBUTING.md`](CONTRIBUTING.md) for verification standards.
