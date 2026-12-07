# Glow — System Build Prompts

Engineering prompts for building Glow's core business systems with Claude (or any engineer).

| File | Use it for |
|---|---|
| `00_SHARED_PLATFORM_CONTEXT.md` | **Always paste first.** Domain, glossary, invariants, data model, order lifecycle, unit economics, engineering standards, open decisions. |
| `01_USER_APP_SYSTEMS.md` | Customer app: auth + parallel location, serviceability, servable catalog (greyscale availability), face scan, recommendation engine, ETA, pricing, offers and coupons, checkout/COD, **dispatch engine**, live tracking, refunds and Skin Satisfaction Guarantee. |
| `02_VENDOR_APP_SYSTEMS.md` | Dark-store app: 4-section KYC onboarding, online toggle, inventory, order inbox (60 s accept / pack SLA / OTP handover), VQS performance scoring, tiers, penalties, incentives, vendor offers and paid boost, payouts, analytics, ops console. |

## How to run a session

1. Open Claude Code inside the **real Glow backend/app repository** (not this one).
2. Paste `00_SHARED_PLATFORM_CONTEXT.md`, then the app prompt you're working on.
3. Add one line telling it what to build in this session, for example:
   *"Start with Discovery (§0). Then build U2 Serviceability Resolver and U3 Servable Catalog only."*
4. Answer the **Open Decisions** (shared §9) when Claude asks. They change money and legal behaviour.

### Suggested build order
1. Shared: ledger, config service, outbox/events, state-machine base.
2. Vendor: V1 onboarding → V2 online toggle → V3 inventory.
3. User: U2 serviceability → U3 servable catalog → U6 ETA (pre-order quote).
4. User: U10 dispatch engine ⇄ Vendor: V4 order inbox (build these together).
5. User: U11 tracking → U9 checkout/payments → U7 pricing → U8 offers and coupons.
6. User: U5 recommendation engine (on top of the existing face scan, U4).
7. User: U12 refunds/guarantee → Vendor: V5 VQS → V6 penalties → V7 incentives → V9 payouts.
8. Shared §7 unit economics dashboard → Vendor V8 offers and boost → V10 analytics.

## Mismatches between the brief and glowvai.in (resolve before launch)
- Delivery promise: brief **30 min** vs. site **~15 min**.
- Guarantee: brief **"even after ~1 month of use"** vs. site **14 days and ≥50% remaining**.
- Vendor anonymity vs. seller-disclosure and GST invoicing rules: needs legal/CA sign-off.
