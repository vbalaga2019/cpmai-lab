# Adoption and Training Plan: AP Clerks

**For:** the AP Manager (who is the AP process owner), the AP leads and the sponsor
**Methodology:** CPMAI Phase VI, Model Operationalization
**Date:** 2026-12-20
**Status:** **Draft.** Nothing here is approved, and no model is approved for live use. This plan applies only if one is
**Related:** [Deployment and support plan](13-deployment-and-support-plan.md) | [Human review design](09-hitl-design-invoice-triage.md) | [Clerk rule](19-privacy-impact-assessment-track-3.md) | [Risk register](11-risk-register.md), risk 2

> **Practice case.** The company is fictional and the data is synthetic. No real clerk has been consulted or tested.

**Labels:** **[Proposed]** needs approval. **[Judgment]** is a placeholder to confirm.

**In one sentence:** clerks will be busy, so the plan protects their time to check, makes it safe to disagree, and tests both before go-live.

## Decisions needed

1. **Sponsor and HR:** what can we truthfully tell clerks about their jobs? Nothing is announced until this is settled.
2. **AP Manager:** will you protect time for checking, and drop any target for invoices cleared per hour? **[Proposed]**
3. **AP Manager and HR:** do you confirm the clerk rule? The sponsor approved it on 2026-12-19 (practice role).

## What we expect to go wrong

**The main risk is rushing, not refusing.** A rushed clerk can take either of two shortcuts:

| Shortcut | What it looks like | What it costs |
|---|---|---|
| **Accept every flag** without reading it | Almost no disagreement, seconds per invoice | Good invoices stay on hold and suppliers wait |
| **Release to clear the queue** | Many releases, weak or wrong reasons | A wrong payment goes out. This is the costlier mistake |

**What our two practice sessions showed** (the same untrained person both times):

| Session | Behavior | Time per decision |
|---|---|---|
| First 10 invoices, no PO price on screen | Accepted all 10 flags | About 0.3 seconds |
| 20-invoice test, evidence on screen | Released 13, and 7 of those were wrong | 9 seconds (median) |

Both were too fast to check the evidence. One person cannot show what trained clerks will do, so the pilot has to measure it.

**Ignoring the tool is the later risk.** It is likely if early flags are often wrong, or if clerks report problems and hear nothing back.

## What we will do about it

| Cause | Action | Owner |
|---|---|---|
| **No time to check** | Agree the hours with the AP Manager before the pilot. Today's estimate is about 34 hours a week across the team (15 minutes per worked hold). Plan no time savings during the pilot | AP Manager |
| **Speed is rewarded** | No target for invoices cleared per hour. Report seeded errors caught first, and hours saved last | AP Manager |
| **Agreeing feels safer** | Nobody is criticized for a disagreement with a reason code. Leads share one good catch a week, named only with the clerk's consent | AP lead |
| **Releasing feels quicker** | Releases over $10,000 and every duplicate flag need a second approval (existing design). Train the two rules most often missed | AP lead |
| **Fear of being watched** | Tell clerks what is recorded before anything is. Managers see team results only | AP Manager, HR |
| **Fear for their jobs** | Answer the question in the first briefing, with HR's agreed words | Sponsor, HR |
| **Reports vanish** | Every reported miss gets an answer within 2 weeks (existing design) | Model owner |

## Timeline

Tied to the stages in the [go-live checklist](17-go-live-checklist.md), not to dates.

| When | What happens | Done when |
|---|---|---|
| **Before stage 2 closes** | Jobs answer agreed. Two or three clerks review the screen and this plan | HR and the AP Manager have signed |
| **Before anything is recorded** | Briefing for all AP staff, led by the AP Manager, then one-to-one time for questions | Every clerk has been told, in person or in writing |
| **During shadow running** | Training and the sign-off test for pilot clerks | Each pilot clerk has passed |
| **Pilot weeks 1 to 4** | 15-minute daily check-in. The AP lead sits with each clerk once a week | Questions are falling, not rising |
| **Pilot weeks 5 and 6** | Clerks work without daily help | The measures below are green |
| **Before full use** | Pilot clerks tell the other teams what went wrong as well as what worked | Sponsor decides at stop 4 |

## Training

The content, lengths and pass marks are in the [deployment plan](13-deployment-and-support-plan.md#training-for-ap-staff). For clerks:

| Part | Length **[Judgment]** | What they do |
|---|---|---|
| Why we are doing this | 15 minutes | Hear the jobs answer, and what is recorded |
| Read a flag | 45 minutes | Work real-looking examples, and find the reason and the evidence |
| When to disagree | 60 minutes | Practice both mistakes: accepting a wrong flag and releasing a right one |
| Sign-off test and review | 60 minutes | 20 new invoices, then go through every miss |

- **Two rules to practice most:** receiving the goods does not settle a price gap, and a true duplicate goes back to the supplier.
- **Pass mark:** 18 of 20, every wrong flag overruled, and a median of 20 seconds or more **[Judgment]**. Try it on two or three trained clerks first.
- **If a clerk does not pass:** more coaching, then a test with different invoices. They keep working the normal hold list, and it is not a performance matter.
- **Cost:** about 3 hours, or $135, per clerk at $45 an hour **[Estimate]**. This is not yet in the business case.

## How we will know it is working

Team results only, every week of the pilot.

| Measure | Healthy | Act when | First response |
|---|---|---|---|
| Seeded bad invoices stopped | All | Any is released | Review releases of that type by everyone, then coach |
| Disagreement with flags | 2% to 30% | Below 2% | Compare with a blind sample: are clerks checking? |
| | | Above 30% | Are the flags wrong, or are clerks releasing too easily? |
| Median time per decision | 20 seconds or more | Under 20 seconds | Ask about workload first |
| Wrong-flag and miss reports answered | Within 2 weeks | Any is late | Model owner explains to the team |

**Read them together.** A 10% disagreement rate looks healthy, even if every disagreement is wrong. Only the seeded invoices and the time show whether anyone is checking.

**In a small team,** one person's results are easy to guess. With fewer than 5 clerks, report by month, and show no rate based on fewer than 20 decisions. If that hides a weekly figure, the AP lead handles it through coaching.

**Stop the pilot rollout to other teams** if a seeded invoice is released in two weeks running **[Proposed]**.

## Draft message to AP staff

For the AP Manager to send. **Do not send it until decision 1 is made and a model is approved.**

> **A new tool to help with held invoices**
>
> From [date], [team] will try a tool that points out invoices that may have a problem and shows why. It can't pay, hold or release anything. You decide.
>
> **It will be wrong sometimes.** When it is, overrule it and choose a reason. That is part of the job, and nobody will be criticized for it.
>
> **Take the time you need.** There is no target for how many you clear.
>
> **What is recorded:** your decision, the reason and the time. You and your AP lead see your own results, for coaching. Managers see team results. Audit can see who released a payment, as now. If fraud is suspected, the Controller and HR can open a case. Results are never used for pay, ranking or discipline. Records are kept for [period].
>
> **Your job:** [words agreed by the sponsor and HR].
>
> You'll have about 3 hours of training and a practice test before you use it. Questions or worries? Talk to [AP lead] or come to [session].

**About the jobs line:** our own business case says savings become cash only through less overtime, fewer temporary staff or less hiring. So don't promise "nothing will change". If the honest answer is "no job cuts, but we may hire less", say that.

## Open points

| Point | Who settles it |
|---|---|
| How many clerks there are, and the hours they really have | AP Manager |
| How long records are kept. The message can't be sent without it | Data owner, with the Data Protection Officer |
| Whether a union or works council must be consulted | HR and legal counsel |
| Who sees a sign-off result. The clerk rule limits individual results to the clerk and the AP lead, so the AP Manager would see only "ready" or "not yet" **[Proposed]** | AP Manager and HR |
| A back-up for the AP lead, who carries most of this plan | AP Manager |
