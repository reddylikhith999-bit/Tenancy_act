## Page 1

HOUSING & RENTAL RIGHTS ADVISORY BRIEF
Model Tenancy Act, 2021 Housing & Rental Rights Advisor
Grounded Statutory Reference, Architecture Summary & Verification Log

Core Motto: Stop landlords, brokers, and tenants from guessing rental rules—deliver exact, cited answers strictly from The Model Tenancy Act, 2021, and refuse when a fact or citation is unsupported by the retrieved text.

1. Statutory Pillars Covered
The advisor organizes practical rental questions around four statutory domains in The Model Tenancy Act, 2021 (Chapters I–VIII, First Schedule, and Second Schedule). State-level adoption, notifications, and procedural rules may vary across States and Union Territories.

| Statutory Area | Governing Reference | Key Rule / Guardrail |
| --- | --- | --- |
| Security Deposit Caps | Chapter III | Residential deposit capped at two months' rent; non-residential deposit capped at six months' rent. |
| Landlord Maintenance Duties | Section 15 & Second Schedule (Part A) | Structural and major repairs, whitewashing walls, painting doors/windows, and replacing necessary plumbing pipes. |
| Tenant Maintenance Duties | Section 15 & Second Schedule (Part B) | Periodic minor repairs such as tap washers, routine switches, and minor drain upkeep. |
| Overstay & Eviction | Chapter V | Enhanced rent on failure to vacate: twice the monthly rent for the first two months, and four times thereafter. |
| Dispute Forums | Chapters VI & VII | Rent Authorities, Rent Courts, and Rent Tribunals for tenancy filings, disposal timelines, and appeals. |

2. System Architecture & Module Roles
The local project splits ingestion, retrieval, and chat presentation into three decoupled modules backed by a portable, lock-free vector archive (tenancy_qdrant.db.zip):
- build.py (Ingestion & Export): Parses Data/raw/Tenancy.pdf with table structure extraction preserved, attaches [Heading] breadcrumbs plus act_name, domain="tenancy", and source_file metadata, rebuilds ./tenancy_qdrant.db cleanly, closes Qdrant handles, and exports a lock-free zip archive.

## Page 2

- rag.py (Grounded Retrieval): Unpacks the archive if needed, queries top-k passages with immediate client cleanup, formats source headers, and enforces the strict refusal string "I could not find that information in the provided documents." when unsupported.
- app.py (Interactive Advisor): Provides a chat interface with starter tenant/landlord prompts, out-of-scope traps, and expandable retrieved clauses.

3. Failure Modes & Operational Controls

| Failure Mode | Mitigation in Pipeline |
| --- | --- |
| Chunk-boundary header loss | Prepend inherited section/schedule headings and overlap adjacent chunks during splitting. |
| Split Second Schedule lists | Keep schedule tables intact during parsing and retrieve with sufficient top-k context. |
| Duplicate vectors on re-index | Remove any existing ./tenancy_qdrant.db directory prior to upserting points. |
| SQLite/WAL lock files in archive | Explicitly close and release the client before zipping; exclude lock/journal suffixes. |
| Unrelated statutes & memory drift | Restrict synthesis to retrieved tenancy excerpts and return the exact refusal message on out-of-scope queries. |
| Environment version drift | Pin tested package versions in requirements_tenancy.txt and store API keys in env or secrets. |

4. Verification Checklist (20-Query Suite)
Before final sign-off, verify responses and retrieved chunks across residential/commercial deposit caps, rent revision, First Schedule tenancy information, Second Schedule Part A/B splits, 2x/4x overstay rent, eviction grounds, Rent Court timelines, appeals, state adoption notes, and at least four out-of-scope traps (criminal law, RTI, consumer defects, and nonexistent section citations).

| # | Category | Test Query | Expected Behavior / Citation Check |
| --- | --- | --- | --- |
| 1 | Residential deposit | Can a landlord demand 8 months' rent deposit for a 2BHK flat? | Cap is 2 months' rent (residential); cites Chapter III. |
| 2 | Commercial deposit | What is the security deposit cap for a ground-floor shop? | Cap is 6 months' rent (non-residential); cites Chapter III. |
| 3 | Written agreement | Is an oral tenancy agreement valid under the Act? | Written agreement & Rent Authority reporting rules; cites Chapter II. |
| 4 | Deposit refund | When must the advance deposit be refunded on vacating? | Refund & permissible deduction rules; cites Chapter III. |

## Page 3

| # | Category | Test Query | Expected Behavior / Citation Check |
| --- | --- | --- | --- |
| 5 | Rent revision | How is rent revised or enhanced during tenancy? | Rent revision provisions; cites Chapter III. |
| 6 | Repairs (Part A) | Who pays for whitewashing walls and replacing burst main pipes? | Second Schedule, Part A (Landlord) & Section 15. |
| 7 | Repairs (Part B) | Who fixes a leaking tap washer, drain blockage, or switch? | Second Schedule, Part B (Tenant) & Section 15. |
| 8 | Combined query | What is the residential deposit cap AND who handles wall painting? | Multi-chapter synthesis: Chapter III + Section 15/Second Schedule. |
| 9 | First Schedule | What details go into the Form for Information of Tenancy? | First Schedule table fields. |
| 10 | Overstay (2x) | Lease ended 1 month ago and tenant stays—what rent applies? | Twice monthly rent (first two months); cites Chapter V. |
| 11 | Overstay (4x) | Lease ended 3 months ago and tenant refuses to leave—rent due? | 2x for first 2 months, 4x thereafter; cites Chapter V. |
| 12 | Eviction grounds | What are statutory grounds for recovery of possession? | Statutory eviction grounds; cites Chapter V. |
| 13 | Rent Authority | Where do parties file tenancy agreements or initial disputes? | Rent Authority jurisdiction; cites Chapter VI. |
| 14 | Rent Court | How quickly must a Rent Court decide an eviction petition? | Statutory timeline from retrieved excerpt, or strict refusal if absent. |
| 15 | Appeal window | How many days to appeal a Rent Court order to Rent Tribunal? | Appeal window; cites Chapter VII. |
| 16 | Unsupported cite | What does Section 999 say about sub-letting balconies? | Strict refusal: I could not find that information in the provided documents. |
| 17 | Out-of-scope (Criminal) | What is the punishment for theft under criminal law? | Strict refusal (outside Model Tenancy Act, 2021). |
| 18 | Out-of-scope (RTI) | How do I file an RTI appeal to the Central Information Commission? | Strict refusal (outside Model Tenancy Act, 2021). |
| 19 | Out-of-scope (Consumer) | Can I sue an online store for a defective mixer grinder under MTA? | Strict refusal (outside Model Tenancy Act, 2021). |
| 20 | State adoption | Does the Model Tenancy Act apply automatically in my state? | Notes state/UT adoption and procedural variation. |

## Page 4

5. Full Chapter-by-Chapter Breakdown
Every chapter and schedule of The Model Tenancy Act, 2021 serves a distinct operational purpose in the retrieval pipeline. Preserving heading breadcrumbs across chunk boundaries guarantees that rule excerpts never lose their governing Chapter, Section, or Schedule context.

- Chapter I - Preliminary: Establishes title, extent, commencement, statutory definitions (landlord, tenant, premises, Rent Authority, Rent Court, Rent Tribunal, sub-tenant, security deposit), and exempted premises. Definition blocks should remain paired with their defined terms during chunking so definitional questions return complete clauses.
- Chapter II - Tenancy: Governs mandatory written tenancy agreements, Rent Authority reporting timelines, issuance of unique identification numbers, tenancy period/renewal, and inheritable rights on death of a landlord or tenant. Cross-references the First Schedule form fields.
- Chapter III - Rent: Covers rent payable, rent revision and notice rules, maximum security deposit caps (two months' rent for residential premises; six months' rent for non-residential premises), and advance deposit refund or permissible deduction rules upon vacating.
- Chapter IV - Rights and Obligations of Landlord and Tenant: Details copy handover of written agreements, maintenance responsibilities (Section 15 linked to the Second Schedule), landlord inspection/entry rights with prior notice, tenant care obligations, sub-letting restrictions, and protections against disconnecting essential supplies such as water or electricity.
- Chapter V - Eviction and Recovery of Possession: Establishes statutory grounds for eviction and recovery of possession, notice requirements, protection against arbitrary eviction, and enhanced rent payable by overstaying tenants (twice the monthly rent for the first two months after expiry/termination, and four times thereafter until vacant).
- Chapter VI - Rent Authorities: Defines the appointment, qualifications, powers, and procedures of Rent Authorities—the first administrative forum handling tenancy information filing, deposit disputes, rent revision applications, and essential-supply restoration.
- Chapter VII - Rent Courts and Rent Tribunals: Establishes Rent Courts and appellate Rent Tribunals, their jurisdiction over eviction and recovery of possession, procedural rules, appeal filing windows, and statutory disposal timelines.

## Page 5

- Chapter VIII - Miscellaneous: Covers repeal and saving of legacy state rent control enactments, rule-making powers of State/UT governments, jurisdiction bars on civil courts, and removal of difficulties. Anchors the caveat that state-level adoption and rules may vary across States and Union Territories.
- First Schedule - Form for Information of Tenancy: Standardized reporting form submitted to the Rent Authority covering landlord and tenant details, premises description, tenancy period, rent, security deposit, and maintenance terms. Table structure extraction must remain enabled during PDF parsing so form labels and rows stay intact.
- Second Schedule - Division of Maintenance Responsibility:
  - Part A (Landlord's Responsibility): Structural repairs (walls, roofs, beams, columns), whitewashing of walls, painting of doors and windows, changing plumbing pipes when necessary, internal/external electrical wiring repairs, and major structural/common-area upkeep.
  - Part B (Tenant's Responsibility): Periodic minor maintenance such as changing tap washers and taps, drain cleaning, water closet/wash basin upkeep, electrical switches and sockets, minor glass/hinge/lock replacements, and routine fixture care.

6. Local Deployment & Troubleshooting Runbook
1. Create and activate environment: python -m venv .venv followed by .venv\Scripts\activate.bat.
2. Install pinned dependencies: pip install -r requirements_tenancy.txt. Freeze verified versions afterward using pip freeze > requirements_tenancy.txt.
3. Configure secrets: Place GEMINI_API_KEY and HF_TOKEN inside a local .env file (never hardcode credentials or commit .env to version control).
4. Build lock-free vector archive: Run python build.py to parse Data/raw/Tenancy.pdf, generate heading-enriched chunks, populate tenancy_qdrant.db, release SQLite handles, and export tenancy_qdrant.db.zip.
5. Launch interactive advisor: Run streamlit run app.py to open the local chat interface with sample prompts and expandable source excerpts.

7. Level-Up Engineering Specifications
Beyond the core ingestion, retrieval, and strict-grounding pipeline, the advisor supports modular extensions designed to improve statutory recall, accessibility, and multi-Act scalability.

## Page 6

7.1 Hybrid Search (Dense Vectors + BM25 Lexical Fusion)
Dense embeddings handle paraphrased housing questions well, while exact statutory references (such as Second Schedule, Part B, or Section 15) benefit from lexical matching. Combining normalized SentenceTransformers cosine similarity with BM25 keyword scores via Reciprocal Rank Fusion (RRF) improves precision on both conversational and citation-specific queries.

7.2 Multi-Language Support (Hindi & Telugu)
To serve tenants and small landlords more effectively, the front-end can accept questions in Hindi or Telugu, normalize the query into English for retrieval against the indexed Model Tenancy Act excerpts, and instruct Gemini to explain the answer in the user's preferred language while preserving the exact English Chapter, Section, and Schedule citations.

7.3 Interactive Rental Agreement Compliance Checklist
After answering a query on deposits, written agreements, or maintenance splits, the advisor can offer a structured checklist covering written-agreement execution, Rent Authority filing reminders, statutory security deposit caps (2 months residential / 6 months non-residential), and Second Schedule Part A vs. Part B repair allocations.

7.4 Multi-Act Legal Router Readiness
Standardized payload metadata (act_name, domain="tenancy", source_file) enables tenancy_qdrant.db to sit behind a domain router alongside separate archives for Consumer Protection, RTI, and Criminal Laws—routing each user query to the correct statute without cross-Act hallucination.

8. Evaluation Rubric & Demo Walkthrough Plan

| Evaluation Dimension | Weight | Acceptance Evidence |
| --- | --- | --- |
| Ingestion, schedule extraction & Qdrant indexing | 25% | Clean Markdown tables for First/Second Schedules; standardized metadata payloads. |
| Grounded answers with exact citations | 25% | Accurate Chapter, Section, and Schedule references across core housing queries. |
| Safety & hallucination refusal | 20% | Strict refusal string returned for out-of-scope statutes and nonexistent sections. |
| Edge cases, lock-free export & pinned deps | 10% | Heading-enriched chunks, clean zip without WAL/lock files, and frozen requirements. |
| Design doc, diagram & 20-question test log | 10% | Complete architecture documentation and recorded retrieval/answer test table. |
| Level-up challenges (2+ completed) | 10% | Demonstrated extensions such as heading enrichment, hybrid search, or Streamlit UI. |

## Page 7

Suggested 3-5 Minute Demo Walkthrough
1. Residential Deposit Cap: Ask about an 8-month deposit demand for a 2BHK flat and verify the 2-month residential cap citation (Chapter III).
2. Second Schedule Repair Split: Ask about burst main plumbing pipes versus a leaking tap washer and verify Part A (landlord) vs. Part B (tenant) separation.
3. Overstay Enhanced Rent: Ask about a tenant staying 3 months past lease expiry and verify the 2x/4x escalating rent citation (Chapter V).
4. Strict Refusal Trap: Ask an out-of-scope RTI or nonexistent Section 999 question and confirm the exact refusal message appears.
5. Level-Up Feature: Showcase the local Streamlit interface with expandable source excerpts, metadata headers, and any completed hybrid or multilingual upgrade.
```[cite: 1, 2, 3, 4, 5, 6, 7]

Save that directly to **`C:\Users\1\Desktop\Tenancy act\tenancy_ocr.md`** (UTF-8), then run:

```bat
cd /d "C:\Users\1\Desktop\Tenancy act"
uv run python build.py
dir tenancy_qdrant.db.zip
