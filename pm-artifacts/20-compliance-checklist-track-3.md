# Compliance Checklist: Track 3

**For:** the Data Protection Officer, legal counsel and the sponsor
**Methodology:** CPMAI, responsible AI and governance
**Date:** 2026-12-19. The sources were read on this date, and these laws are changing
**Status:** **Draft for legal review. Not legal advice, and nothing here is signed off**
**Related:** [Privacy impact assessment](19-privacy-impact-assessment-track-3.md) | [Agent rules](18-agent-rules.md) | [Go-live checklist](17-go-live-checklist.md)

> **Practice case.** The company is fictional and the invoice data is synthetic. Owners are roles, not named people.

**Labels:** **[Reading]** is our interpretation, for counsel to confirm. **[Unverified]** means we could not read an official source.

**In one sentence:** the supplier report probably falls outside the EU AI Act because it is a fixed rule. Privacy law is the larger task, and scoring clerks with AI is the line not to cross.

## 1. First question: which laws apply?

Nobody has answered this yet, and the rest depends on it. **Owner: legal counsel.**

| Law | Likely applies if | Known? |
|---|---|---|
| **GDPR** | The company is established in the EU, or the data covers people there in ways the law reaches. It protects people, so sole traders count and companies as such do not | No |
| **CCPA** (California) | A for-profit business does business in California and meets one threshold: $26.625 million or more in yearly revenue, personal information of 100,000 or more residents or households bought, sold or shared, or half its revenue from selling or sharing it. Confirm the current revenue figure | No |
| **EU AI Act** | An AI system is placed on the market or used in the EU, or its output is used there | No |

**CCPA covers employees and business contacts too.** Those exemptions ended on December 31, 2022.

## 2. EU AI Act: which tier? [Reading]

| Part | Is it an AI system? | Likely tier | What would change that |
|---|---|---|---|
| **Supplier report (Window 20)** | Probably not. People set every rule and limit | **Outside the Act** | Replacing the count with a trained model |
| **Invoice classifier v0.1** (a no-go, not in use) | Yes. It learned its limits from examples | **Minimal risk** | Using it to assess people |
| **Invoice follow-up agent** | Probably not. It uses fixed rules and templates | **Outside the Act** | Adding a language model. If it then dealt directly with vendors, they would have to be told it is AI (Article 50) |
| **Any AI that scores clerks** (not planned) | Yes | **High risk** | - |

**Why scoring clerks is different.** Annex III, point 4(b) lists AI used "to monitor and evaluate the performance and behaviour of persons" at work. Such a system counts as high risk whenever it profiles people. The employer must also tell workers and their representatives before using it.

**The [clerk rule](19-privacy-impact-assessment-track-3.md) helps keep us off that list:** results are simple counts, reported for the team, and never used for pay, ranking or discipline.

**Dates.** A 2026 amendment, Regulation (EU) 2026/1744, moved the high-risk duties for this list from August 2, 2026 to **December 2, 2027**. The Article 50 transparency duties mostly kept their August 2, 2026 date. Two legal websites agree on this. We could not open the official text **[Unverified]**.

## 3. Checklist

**Met** needs evidence. A draft does not count.

| # | Requirement | Source | Owner | Evidence needed | Status |
|---|---|---|---|---|---|
| **Scope** | | | | | |
| 1 | Decide which laws apply, and record why | All | Legal counsel | Signed note | **Not started** |
| 2 | Record the tier of each part, and why | AI Act | Legal counsel, model owner | Section 2, confirmed | **Draft** |
| **Privacy: GDPR** | | | | | |
| 3 | Decide whether a formal impact assessment is required, and complete it before any processing | Article 35 | Data Protection Officer | Signed assessment | **Draft** |
| 4 | State the legal basis for each use. Be careful with employee consent: it is rarely a free choice | Article 6 | Data Protection Officer | Written record | **Not started** |
| 5 | Tell clerks and sole traders what is held, why, and for how long | Articles 13 and 14 | AP Manager, Procurement Manager | The notice, and the date it was sent | **Not started** |
| 6 | Answer requests within one month | Article 12 | Data Protection Officer | Named contact, and one test request | **Not started** |
| 7 | Make sure no decision with serious effects is fully automated | Article 22 | AP process owner | Process walk-through | **Designed.** A person checks every listing |
| 8 | Check national employment rules, and any works council | Article 88 | HR, legal counsel | Counsel's note | **Not started** |
| 9 | Set how long data is kept, and who reads it | Article 5 | Data owner | Approved schedule | **Not started** |
| **Privacy: CCPA** | | | | | |
| 10 | Give a notice when data is collected, employees and vendor contacts included | CCPA | Legal counsel | The notice | **Not started** |
| 11 | Confirm requests in 10 business days and answer in 45 calendar days | CCPA | Data Protection Officer | One test request | **Not started** |
| 12 | Check whether any tool makes significant decisions about people, such as employment. Those rules apply from **January 1, 2027** | CCPA regulations | Legal counsel | Counsel's note | **Not started.** None is planned |
| **AI Act** | | | | | |
| 13 | Train staff who use AI. The 2026 amendment rewrote this duty, so confirm the wording **[Unverified]** | Article 4 | AP Manager | Training record | **Not started** |
| 14 | Reassess the tier before any change in use, or before adding a language model | AI Act | Model owner | Entry in the change record | **Not started.** Add it to the change process |
| 15 | Never use AI to score, rank or assign work to clerks without legal review | Annex III, 4(b) | Sponsor | Clerk rule in force | **Rule approved, not in force** |

**Result: 0 of 15 met.** Two are drafts, one is designed, one rule is approved but not in force, and 11 are not started.

## 4. What to do first

1. **Items 1 and 3.** Everything else depends on them. No real data until both are closed.
2. **Item 5 for clerks.** It is also a condition of the clerk rule.
3. **Item 12.** It is a short check, and the date is close.

## 5. What this checklist does not cover

- **Other laws:** tax and record-keeping, contract confidentiality, competition law, and other countries or US states.
- **The AI provider,** if a language model is ever added. That needs a contract review.
- **Legal certainty.** The European Commission's guidance on what counts as an AI system is not binding, and lawyers disagree about its edges.

## Sources, read 2026-12-19

| Topic | Source |
|---|---|
| AI Act, high-risk list | [Annex III](https://ai-act-service-desk.ec.europa.eu/en/ai-act/annex-3), [Article 6](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-6) |
| AI Act, telling workers and the public | [Article 26](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-26), [Article 50](https://ai-act-service-desk.ec.europa.eu/en/ai-act/article-50) |
| 2026 amendment (legal websites, not official) | [regulation-ai.eu](https://www.regulation-ai.eu/en/omnibus/), [aiactinsight.eu](https://aiactinsight.eu/en/eu-ai-act/digital-omnibus/) |
| What counts as an AI system (search summary only, page not read) | [Commission guidelines](https://digital-strategy.ec.europa.eu/en/library/commission-publishes-guidelines-ai-system-definition-facilitate-first-ai-acts-rules-application), [CMS summary](https://cms.law/en/int/legal-updates/eu-commission-issues-guidelines-on-the-definition-of-ai-systems) |
| GDPR (unofficial copy of the text) | Articles [12](https://gdpr-info.eu/art-12-gdpr/), [22](https://gdpr-info.eu/art-22-gdpr/), [35](https://gdpr-info.eu/art-35-gdpr/), [88](https://gdpr-info.eu/art-88-gdpr/), [recital 14](https://gdpr-info.eu/recitals/no-14/). Articles 5, 6, 13 and 14 are from general knowledge **[Unverified]** |
| CCPA | [California Privacy Protection Agency FAQ](https://cppa.ca.gov/faq.html) |

## Decisions needed

1. **Legal counsel:** which of the three laws apply?
2. **Legal counsel:** confirm the tiers in section 2, above all that the supplier report is outside the Act.
3. **Sponsor:** agree that no real data is used until items 1 and 3 are closed.
