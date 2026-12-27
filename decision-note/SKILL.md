---
name: decision-note
description: Record a concise engineering decision from the current task and visible changes.
disable-model-invocation: true
---
For the choice named in $ARGUMENTS, inspect only relevant non-sensitive changes and stated requirements. Return one JSON object containing decision, stated_requirement, evidence (relative file, symbol and line), stated_reason, possible_benefit, alternative, downside, verification_test and unknowns. Use null for missing information. Only quote an explicitly recorded reason as stated_reason, with its source. Label retrospective explanations as hypotheses. Never claim a candidate was considered without a record. Omit secrets and personal data. Do not modify files.
