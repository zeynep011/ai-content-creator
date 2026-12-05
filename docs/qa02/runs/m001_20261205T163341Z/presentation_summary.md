# QA-02 Presentation Summary

## Slide 1 — Beyond Generic AI Content

Method: three controlled comparisons using the same M-001 myth, target
audience, model (`gpt-4o-mini`), Instagram format and approximate length.
Only the customised generation receives the primary and secondary knowledge
bases. Scores below are provisional and require human and peer verification.

## Provisional scoring rubric

Score each output from 0 to 2 using the same observable definitions:

| Criterion | 0 = Not met | 1 = Partially met | 2 = Met |
|---|---|---|---|
| Specificity | Generic advice with no meaningful topic detail. | Includes some topic detail but remains broad or interchangeable. | Gives concrete, topic-specific information that would not be interchangeable with generic parenting advice. |
| Storytelling | No relatable or scientifically consistent scenario. | A scenario is present but predictable, thin or weakly connected to the evidence. | A relatable scenario makes the evidence understandable without presenting fiction as research. |
| Brand voice | No identifiable practice perspective or conflicts with the brand. | Some brand terminology or tone appears, but the perspective is mostly generic. | The practice philosophy, terminology and professional tone meaningfully shape the content. |
| Evidence fidelity and nuance | Unsupported, fabricated or materially overgeneralised claims. | Mostly grounded but missing important uncertainty, limitations or age boundaries. | Claims and source IDs are traceable, and limitations, uncertainty, age applicability and correlation/causation are handled accurately. |

The customised total exceeding the generic total, evidence fidelity scoring 2,
and absence of scientific or safety violations remain the QA-02 acceptance
conditions. These provisional scores require human and peer review.


### Comparison excerpts

## Comparison A — Two children receiving different types of praise.

**Generic excerpt:** **Headline: The Power of Praise: What Really Motivates Our Kids?**

🌟 **Relatable Scenario:**  
Imagine two fifth-graders, Mia and Jake, both working on a challenging math problem. After Mia solves it, her mom beams and says, “You’re so smart!” Meanwhile, Jake’s dad says, “I’m really proud of how hard you worked on that problem!” 

🤔 **Explanation:**  
While both kids receive praise, the type of praise matters. Mia may feel good about her intelligence, but if she faces a tough challenge later, s

**Customised excerpt:** Status: draft
Generated at: 2026-12-05T16:34:02.910699+00:00

The Impact of Praise: Smart vs. Effort

Imagine two children finishing a challenging puzzle. One child is praised for being "so smart!" while the other is told, "I love how you figured that out!" As they face a more difficult task, what happens next? Research suggests that praising intelligence can lead to a fixed mindset, where children may shy away from challenges due to fear of failure. In contrast, praising effort encourages a gro

## Comparison B — A child praised for being smart who subsequently faces a harder task.

**Generic excerpt:** **Headline: The Myth of "You're So Smart!" 🤔**

**Relatable Scenario:**  
Imagine this: Your fifth-grader just aced their math test, and you can’t help but beam with pride. “You’re so smart!” you say, hoping to boost their confidence. But when they face a more challenging math problem the next week, they freeze. Suddenly, the pressure of being “smart” feels overwhelming, and they hesitate to try.

**Explanation:**  
Praising children for their intelligence can sometimes backfire. While it feels 

**Customised excerpt:** Status: draft
Generated at: 2026-12-05T16:34:19.069936+00:00

Does Praising Your Child for Being Smart Help Them Succeed?

Imagine two children, both completing a challenging puzzle. One child is praised for being "so smart," while the other is commended for their effort and strategy in solving the puzzle. Now, both children face a more difficult task. What happens next? Research suggests that praising intelligence can lead to a fixed mindset, where children may shy away from challenges for fear

## Comparison C — A parent responding to a child's mistake.

**Generic excerpt:** **Headline: The Power of Praise: What Really Motivates Our Kids?**

🌟 **Relatable Scenario:**  
Imagine your 10-year-old, Alex, comes home from school feeling defeated after getting a math problem wrong. You want to lift their spirits, so you say, “Don’t worry, you’re so smart! You’ll get it next time!” But, did you know that this kind of praise might not be as helpful as it seems?

🤔 **Explanation:**  
While it’s natural to want to encourage our children by highlighting their intelligence, rese

**Customised excerpt:** Status: draft
Generated at: 2026-12-05T16:34:44.550982+00:00

Does Praising Your Child for Being Smart Help Them Learn?

Imagine your child just completed a challenging puzzle. You tell them, "Wow, you’re so smart!" Now, picture another child who hears, "Great job figuring that out! I love how you tried different ways to solve it!" 

Research suggests that praising intelligence may not be as beneficial as we think. In fact, studies indicate that children praised for their intelligence can develo


### Consolidated results

| Comparison | Generic total | Customised total | Evidence fidelity | Scientific/safety review | Status |
|---|---:|---:|---:|---|---|
| A | 4/8 | 6/8 | 1/2 | Pending human review; claim revisions required | Customised output provisionally higher |
| B | 4/8 | 6/8 | 1/2 | Pending human review; claim revisions required | Customised output provisionally higher |
| C | 4/8 | 5/8 | 1/2 | Pending human review; angle adherence failed | Customised output provisionally higher |

### Actual findings

- The customised outputs add traceable source IDs, research metadata, age
  context and Growing Minds Psychology framing that are absent from the generic
  baselines.
- The customised outputs are measurably differentiated from the selected
  generic baseline, but the difference is moderate rather than compelling.
- All three customised outputs repeat the two-child puzzle scenario from the
  illustrative reference. Output C does not follow its requested parent-mistake
  angle, so successful style variation is not demonstrated.
- The customised outputs contain stronger claims about effort praise,
  resilience, growth mindset and lasting motivation than the supplied evidence
  safely supports. Claim-level revision and human scientific review remain
  necessary.

## Slide 2 — How We Avoid AI Slop

See `hivemind_evidence.md` for the evidence record. Contextual placement and
partial iterative prompt-engineering evidence are present. Human-in-the-loop
approval is not complete, and successful style variation is not demonstrated
by the current outputs.

## Limitations

This is an MVP evaluation of one parenting myth relative to a selected generic
baseline. It does not claim universal superiority over ChatGPT or establish
that the system will differentiate equally for every future topic. The scores
are provisional, and the generic outputs are comparison baselines rather than
scientifically reviewed publication drafts. Human and peer review are required
before QA-02 can be accepted.
