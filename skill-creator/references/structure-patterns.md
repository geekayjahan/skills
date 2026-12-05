# Structure Patterns

Recipes for the two things that decide whether a skill fires and reads well: the
description and the body layout. Read this during the build-minimal step, while
writing the description and body.

## The description

The description carries the entire triggering decision (see the loading model in
SKILL.md's intro), so a "When to Use" section in the body does nothing.

- Write in third person: the description is injected into a system prompt.
- Lead with when to use it ("Use whenever..."), naming concrete triggers: file
  types, task names, phrases a user would actually say. A what-the-skill-does
  clause may follow, but the triggers come first and do the work.
- Err on the pushy side. Skills undertrigger far more often than they overtrigger.
- Describe triggering conditions, never the workflow. A description that
  summarizes the steps invites the agent to follow the summary and skip the body.

```yaml
# Bad - won't fire, no triggers
description: Helps with documents

# Bad - summarizes workflow; agent may follow this instead of reading the body
description: Edits posts by checking the hook, tightening prose, then grading against evals

# Good - triggers first, concrete, third person
description: Use whenever the user mentions PDFs, forms, or document
  extraction - extracts text and tables, fills forms, merges documents.
```

Name the skill after the job it does (`processing-pdfs`, `brand-guidelines`),
never generically (`helper`, `utils`, `docs`). Format limits: the frontmatter
rules in [SKILL.md](../SKILL.md).

## Match the form to the failure

Each instruction's form follows from what the baseline run actually got wrong.
Picking the wrong form backfires (prohibition lists have tested *worse* than no
guidance when the failure was shape, not compliance):

| Baseline failure                        | Write it as                                          |
|-----------------------------------------|------------------------------------------------------|
| Violates a known rule under pressure    | Prohibition, with the tempting rationalizations named |
| Complies, but output has the wrong shape | Positive recipe: what the output IS, parts in order  |
| Omits a required element                | A required slot in the template, not a prose reminder |
| Behavior should be conditional          | Condition keyed to something observable              |

Two hard rules: no nuance clauses ("don't X unless it matters" turns a reliable
rule into a noisy one), and exemption clauses don't scope ("this limit doesn't
apply to code blocks" still suppresses code blocks; restructure instead).

## Body layouts

Pick the one that matches the job; mix only when the job genuinely mixes:

- **Workflow**: sequential process. Overview, then numbered steps, each producing
  an artifact. Use when order matters.
- **Task**: independent operations. Quick start, then one section per operation.
  Use for tool collections (merge PDFs / split PDFs / extract text).
- **Reference**: standards and specifications. Guidelines, then specifics (colors,
  typography, schema). Use when the skill constrains rather than instructs.

## Splitting content into references

The body holds the workflow and the decisions; depth goes to `references/`. Two
rules make the split work:

1. **Link every reference directly from SKILL.md, with the condition for reading
   it** ("For form filling, see references/forms.md"). Chains of references get
   partially read and silently dropped.
2. **Organize by domain or variant so only the relevant file loads.** A BigQuery
   skill splits into `finance.md` / `sales.md` / `product.md`; a deploy skill into
   `aws.md` / `gcp.md` / `azure.md`. A sales question then costs only `sales.md`.

Give any reference file over 100 lines a table of contents, so a preview shows its
full scope.

## Output formats

When the skill's output must follow a shape, show the shape. A template beats a
paragraph describing one:

- **Strict**: "ALWAYS use this exact structure" + the skeleton, when downstream
  tooling or brand rules depend on it.
- **Flexible**: "Sensible default, adapt as needed" + the skeleton, when no
  downstream tool or brand rule depends on the shape.

For style rather than structure, give one input/output pair per output type from
the gold examples. One excellent pair calibrates better than several mediocre ones.
