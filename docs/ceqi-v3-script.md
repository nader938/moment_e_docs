---
id: ceqi-v3-script
title: Sequy 3 — Voiceover Script
---

# Composite Exposure Quality Inventory — Version 3
## Voiceover Script: Why We Do Exposures This Way

*Form version 3.0 · Draft · Written 2026-12-12 · Not yet deployed*

---

### Introduction

Hi. In this video I want to walk you through the Composite Exposure Quality Inventory — version 3 — and explain why each section is there and what it's measuring. The goal isn't simply to complete an exposure. The goal is to do it in a way that actually produces learning. So let me start with the theory, and then go through each part of the form.

---

### The Theoretical Rationale

The account we're working from — grounded in Popper and Deutsch — says that a person learns from an exposure when four things happen together:

1. They hold a prediction that *could* be proved wrong
2. They test it *fairly* — without doing things that reduce the challenge
3. The prediction *fails* — what they feared doesn't happen, or happens differently than expected
4. They *register* that error and *revise* the belief

That sequence is what changes anxiety. Not habituation. Not just staying in the situation until the anxiety comes down. It's the prediction error — the moment when what you expected doesn't match what actually happened — that updates how the brain responds.

The problem with the first version of this form is that it recorded some *conditions* for learning, but not the learning itself. You couldn't measure whether the belief actually changed. You couldn't separate a prediction that was genuinely tested from one that couldn't be tested at all. Version 3 is built to fix that.

---

### Part A — Before the Exposure

Part A is answered *before* the exposure begins. This is a design decision, not a convenience. If the prediction is recorded after the fact, it can be shaped by what happened. We need it fixed in advance.

**A1 — Do you have a prediction?**
The first question is simply whether the person has a specific prediction about what will happen. If not, the exposure may still be valuable, but it can't serve as a test in the sense we mean, and several items are skipped.

**A2 — What do you predict will happen?**
If there is a prediction, the person writes it in their own words — one sentence. This text never leaves the device. It's not uploaded, it doesn't go to S3, and it's not in any data file. The reason is that free text can name people and places, and automated scrubbing isn't reliable enough to call the result de-identified. What we capture in A2a and A2b carries what staff need in its place. The sentence is shown back to the person in the follow-up phase and then deleted.

**A2a — What kind of thing do you predict will happen?**
This captures the *content* of the prediction without identifying detail: harm or injury, illness or contamination, a mistake or carelessness, losing control, social judgment or rejection, intolerable anxiety, something bad but unspecifiable, or something else. Option 7 — "something bad, but I can't say what" — flags a prediction that cannot be proved wrong.

**A2b — Who would it happen to?**
Me, someone close to me, other people, or no one in particular. This tells us the scope of the feared outcome.

**A3 — When would you know whether it happened?**
During the exposure, within a day, within a week, later than a week, or it could never be known. This determines whether the exposure can test the prediction at all. A prediction with an unknowable or very distant outcome can't be refuted today.

**A4 — Could you, or someone with you, see or check whether it happened?**
Yes clearly, partly, or no. Together with A3, this defines whether the prediction is *refutable* — without asking the person to rate how specific it felt, which the data showed was unreliable.

**A5 — How likely is it that what you fear will happen?**
Rated on a seven-point scale from 0 (not at all likely) to 100 (certain). This is the baseline likelihood rating. The same scale is used again after the exposure, so the change is a direct measure of belief update.

**A6 — Are you open to being wrong about your prediction?**
Rated from 1 (not at all open, sure already) to 4 (very open, ready to test). The data showed this was one of the items with a signal in earlier analyses. If someone goes into an exposure already certain of the outcome — in either direction — the test is compromised.

**A7 — How hard do you expect this exposure to be?**
From 0 (not hard at all) to 100 (the hardest I could do). This is new in version 3. It separates the inherent difficulty of the exposure from the person's distress response to it, and allows us to hold difficulty constant when analysing belief change.

---

### Part B — At the Peak, or Straight After

Part B captures what happened during the exposure itself.

**B1 — At the peak, how anxious or uncomfortable did you feel?**
Rated 0 to 100 on the same seven-point scale the app uses throughout. Some distress at the peak is expected — it means the exposure was genuinely challenging. No distress at all may mean the situation wasn't challenging enough for learning to occur.

**B2 — How much of the exposure did you spend doing something to reduce your anxiety or feel safer?**
From 0 (none of it) to 4 (all of it). This replaces the old yes/no avoidance question, which gave noisy values. Examples given to the person include avoiding eye contact, leaving early, distraction, checking, and repeating words. Safety behaviors are the quiet saboteurs of exposure therapy — they work in the moment, which is exactly the problem. When the person uses them, the brain doesn't learn that the situation was manageable without them. A score of 0 on this item is what we mean by a *fair* test.

**B3 — During the exposure, I wanted to stop what I was doing so I could feel better.**
Rated 1 (strongly disagree) to 7 (strongly agree). This item was kept because it showed a lead in the current data — it captures the pull toward escape even when the person didn't act on it.

**B4 — During the exposure, I could keep doing what I was doing regardless of how I felt.**
Rated 1 (strongly disagree) to 7 (strongly agree). This captures persistence — staying in the situation through discomfort. Combined with B3, it distinguishes people who wanted to stop and did from those who wanted to stop and kept going anyway.

---

### Part C — After the Exposure

Part C is the heart of the learning assessment.

**C1 — Did what you predicted happen?**
No it did not, partly, yes it happened, or I can't tell yet. This asks directly about the stated prediction, and it separates "can't tell yet" from the rest — something the previous version didn't handle cleanly. When C1 is "I can't tell yet," the form continues in a follow-up session.

**C2 — How different was what happened from what you expected?**
From 0 (not at all different) to 4 (completely different). This is new and it's measuring something the previous version missed entirely: whether the person *registered* the error. A prediction can be objectively refuted and the person can still explain it away — "it didn't happen this time, but it still could." C2 captures whether the discrepancy between expectation and outcome actually landed.

**C3 — If you did this exposure again, how likely is it that what you fear would happen?**
The same seven-point scale as A5. The difference between C3 and A5 is the direct measure of belief change — the proximal outcome we're trying to produce.

**C4 — What do you think now about your prediction?**
Options: it was wrong and I expect something different next time; it was partly wrong; it did not happen this time but it still could; it was right; or I'm not sure. This separates *revising the belief* from *explaining the result away*. Options 1 and 2 indicate revision. Option 3 — "it didn't happen this time, but it still could" — is the explaining-away response, and the data suggest it goes with little belief change even after a prediction was clearly refuted.

**C5 — Do you feel confident that you could do this exposure again in the future?**
Rated 0 to 100 on the app's standard confidence scale. Self-efficacy is kept from the previous version because it's one of the strongest predictors of whether people continue doing exposures on their own.

---

### Part D — Follow-Up

Part D is asked only when C1 was "I can't tell yet," or when A3 indicated the outcome would be known within a day, a week, or later.

**D1 — Has it happened?**
The person's own prediction from A2 is shown back to them: *"Last time you predicted: [what you wrote]. Has it happened?"* No, partly, yes, or still can't tell.

**D2 — How likely do you now think it is?**
The same seven-point scale as A5. This gives the belief change measure for delayed predictions — C3 minus A5 when the outcome was known immediately, D2 minus A5 when it was delayed.

---

### What Version 3 Makes Testable

The form is built around six specific predictions of the account, all to be pre-specified before data collection begins:

1. Belief change is larger after a *valid test* — a prediction that was refutable, tested fairly, and refuted — than after other exposures.
2. Among fair, refuted exposures, belief change is larger when the prediction was refutable. This is the test of whether specificity functions as a precondition.
3. Among valid tests, belief change is larger when the person was more open to being wrong (A6) and when they registered an error (C2).
4. Explaining the result away (C4 = "it didn't happen this time, but it still could") goes with little belief change even after a valid test.
5. Belief change accumulated over a week goes with a lower symptom score the following week.
6. All of the above hold with exposure difficulty (A7) held constant.

---

### What Was Dropped and Why

Several items from the previous version are not in version 3. Present-moment awareness and acceptance were on different scales in the app and in REDCap and showed no trend in the data. Emotional interference showed no trend or association. Away-from-uncertainty and uncertainty-paralysis read as traits rather than states of a single exposure and have been moved to the weekly battery. The older yes/no confidence item is replaced by the scaled self-efficacy rating. Avoidance and expectancy violation are replaced by B2 and C1 and will be dropped after a transition period.

---

### Closing

Taken together, the form is 18 items for a typical exposure — nine of them when there is no prediction, two more for delayed outcomes. Every item is there because it measures something the theory says matters, or because the data showed it had a signal. That's what version 3 is built to do.

---

*Form version 3.0 · Draft · Not deployed · Status reviewed by PI 2026-12-12*
*A change to this form would normally require an IRB amendment.*
