# Coherence Gate, read aloud: the building blocks, then one document end to end

This is a spoken-style walkthrough. It is written in short sentences so a screen reader or
text-to-speech tool can read it cleanly. Every number in the worked example comes from the
showcase run stored under `runs/showcase/`, so you can open the files and check.

There are three parts. Part one is the building blocks and how each one is created. Part two
is the flow, step by step, following one real document. Part three is what happens when a new
product type arrives.

---

## Part one. The building blocks

The system has one job. It reads a trade document, reads the bank's booking record for the
same trade, and says whether they agree. Language models do the reading. Code does the
deciding. That one sentence explains almost every design choice below.

### Block one. The field schema

A schema is a JSON file that lists the fields we want out of a document. Each field has a
name, a type, a critical flag, and a one-line description. Some fields carry an enum, which
is the list of allowed values. A schema can also declare three optional blocks. Non-compared
fields, which the extractor reads but the comparator ignores. Relations, which are
arithmetic rules between fields. And tolerances, which say how close is close enough for a
given field.

There are two live product schemas. The structured note schema, `schema/termsheet_v2.json`,
has twenty seven fields. The OTC option schema, `schema/option_v1.json`, has twenty eight.
The original note schema, version one, is kept as a frozen record of the first release.

A schema is written by hand and then frozen. Changing it means a new version file, because
the schema is a judgment about what matters, and judgments are versioned artifacts.

### Block two. The product registry

The registry, `schema/products.json`, maps a product type to its schema file. It also holds
the detection keywords for each product. Those keywords are plain strings that code looks
for in the first four thousand characters of a document. The registry names a default
product, which is the note. It also points at the reference document, which is the Bloomberg
index methodology, with its own schema and its own prompt.

This registry is the only place the pipeline learns which schemas exist. Nothing else in the
code names a product.

### Block three. The prompts

There is one extraction prompt, `prompts/extract_v2.md`. It is a Jinja template. It contains
rules about how to extract, and it contains a slot where the schema's field table is
inserted at run time. So the same prompt serves the note and the option. The field list
comes from the schema, never from the prompt text.

The rules in the prompt are about reading, not deciding. Copy the value as written. Do not
convert units. Do not compute. Cite a verbatim passage. Declare a field absent when the
document does not state it. Nowhere does the prompt say what counts as a match, because that
is the comparator's job.

There is a second prompt for triage and a third for the reference lane. All three are
versioned files. A change to any of them means a new file and one line in the eval log.

### Block four. The golden set

The golden set is the eval. It was built before the extractor, and it is what every number
in the reports is measured against. It lives under `golden/`.

It has fifteen synthetic documents, G01 to G15. Twelve are structured notes and three are
OTC options. Each document exists as a canonical text file and as a PDF. Each has a booking
record, which is a JSON file named by trade id. Each has a truth file, which lists the
correct value of every field. And the manifest ties them together. For each document the
manifest records its product type, its trade id, and what was planted. A planted finding is
a deliberate discrepancy between the document and its booking, with the field and the
expected finding type. Some documents are clean controls with nothing planted. One document
carries a trap, which is a difference in wording that must resolve as clean.

### Block five. The booking store and its MCP server

Booking records are JSON files under `golden/bookings/`. The pipeline never reads those files
directly. It calls a tool named booking lookup, which takes a trade id and returns the record
or a not-found answer. That tool is served over the Model Context Protocol by a small stdio
server. The point is that booking truth reaches the pipeline through one door, and that door
is logged.

### Block six. The two extractors

There are two extractor classes, one for Gemini and one for Claude. They are deliberately
symmetrical. Both receive the same rendered prompt. Both are constrained by the same strict
JSON output schema, built from the field list. That output has three parts. A value map with
one entry per field. A citation map with one entry per field. And an absent list that must
name every field the document does not state. The model cannot leave a field out and it
cannot add one.

Each extractor never raises. An API error, a refusal, or unparseable output all come back as
an extraction whose fields are marked malformed, and the outcome is written to the trace.

### Block seven. The schema guard

After a model answers, the guard checks its work in code. Every field must be present. A
field is either extracted with a value and a citation, or declared absent with neither. A
citation must be found verbatim in the document. The guard searches exactly first, then
ignoring whitespace, then against a view of the document with HTML tags and table pipes
stripped. The character offsets are recomputed from the source, never trusted from the model.
Any violation demotes that one field to malformed. The rest of the extraction survives.

### Block eight. The deterministic core

Four small modules do the deciding. They have unit tests and no model calls.

The normalizer turns values as written into canonical values. Sixty five per cent becomes
the number sixty five. April fourteen, twenty twenty six becomes an ISO date. A coupon quoted
per quarter is multiplied up to per annum using the coupon frequency. The normalizer
dispatches on the field's type from the schema, and has a few named special cases.

The merger takes the two normalized extractions and, field by field, says whether they agree.
Same value, agree. Both absent, agree. Anything else, disagree. There is no third input, no
confidence score, and no tie-breaker. That is a rule of the project.

The comparator takes the merged result and the booking record and produces one finding per
comparison key. Both agree and match the booking, clean. Both agree and differ from the
booking, mismatch. The two families disagree, extractor disagreement. Document silent but
booking has a value, term sheet absent. Document has a value but booking is empty, booking
absent. A field was malformed, malformed extraction. The comparator also evaluates the
schema's relations, such as premium equals rate times notional, on both the document and the
booking.

The lane assigner sorts findings into three lanes. Clean goes to auto clear. A check that
could not be performed goes to info. Everything else goes to triage. A document auto clears
only if every performed check is clean.

### Block nine. The reference lane

The Bloomberg index methodology is a rulebook. It is extracted once per run, by both
families, into a small schema of rules and defaults. Then, for every document that makes
claims about its underlying index, the reference check compares each claim to the rulebook.
A binding rule that the document contradicts is a reference inconsistent finding. A default
that the document may legitimately override is not checkable and is recorded as not
evaluable.

### Block ten. The triage agent

For each finding in the triage lane, one Claude call drafts a desk query. It receives the
finding, the citations, and the booking field. It never sees the whole document. It
classifies the likely cause as advisory, and it writes the question a human would send to the
desk. It never changes the finding type or the lane. Those were decided by code.

### Block eleven. The trace

Every step writes one line to `trace.jsonl`. Model calls record the model id, the version,
tokens in and out, latency, cost, and the outcome. Deterministic steps record their outcome
and a detail. The trace is what lets a reviewer reconstruct a run without rerunning it.

### Block twelve. The eval harness and the scorer

The harness runs the pipeline over the golden set, one pass, no retries. The scorer reads the
manifest and counts. Catch rate is how many planted findings were reported on the right field
with the right type. False flag rate is how many clean fields were flagged. Auto clear
correctness is whether anything planted slipped through as clean. Extraction accuracy is each
family against the truth files. Every rate is printed with its n. Red stays red.

The outputs of a run land in a timestamped folder. An eval report in markdown. A summary in
JSON. An HTML run report. An HTML desk view. And one folder per document with every
intermediate artifact.

---

## Part two. The flow, following document G01

G01 is a structured note. Northbridge Capital Markets, trade id SN-2026-0101, five million
US dollars, linked to the S&P 500, maturing April 2029. The manifest says one thing was
planted. The document states a knock-in barrier of sixty five per cent. The booking says
seventy. Here is what happens.

### Step one. Load

The pipeline reads the document. In a PDF run, the PDF is parsed to markdown by an external
parser and that markdown becomes the text every citation must anchor into. In a text run,
the canonical text file is read directly. The text is hashed. The trace records the source,
the hash, and the character count.

### Step two. Detect the product

Code scans the first four thousand characters for the registry's keywords. G01's title reads
Indicative Term Sheet, Autocallable Contingent Coupon Notes linked to S&P 500 Index. That
matches a note keyword. The product type is note, and the twenty seven field note schema is
selected. The trace records the product, the keyword that matched, and the schema version.
No model was asked.

### Step three. Extract, twice, in parallel

The prompt is rendered with the note schema's field table and the document text. The same
prompt goes to Gemini and to Claude at the same time in two threads. Neither sees the other.

Both return the strict JSON shape. For the notional, Gemini wrote five comma zero zero zero
comma zero zero zero space USD. Claude wrote five comma zero zero zero comma zero zero zero
without the currency. Same fact, different wording. For the barrier, both wrote sixty five
per cent, but they cited different passages. Gemini cited section four, the knock-in clause,
at characters 1821 to 1872. Claude cited section seven, the summary table, at characters
2864 to 2935. Both citations are real, and both are in the document.

### Step four. Guard

The guard finds each cited passage in the text and recomputes its character range. It checks
that every extracted field has a citation and every absent field has none. For G01 both
extractions pass with no violations. The trace records the outcome of each call, the tokens,
the latency, and the cost. This document cost about eighteen cents to extract.

### Step five. Normalize

Both extractions go through the normalizer under the note schema. The notional becomes the
integer five million in both. The barrier becomes the number sixty five in both. The dates
become ISO dates. The coupon of seven point five per cent per annum stays seven point five,
because the basis field says per annum. Had it said per quarter, the normalizer would have
multiplied by four. That conversion is code, and it has a test.

### Step six. Merge

The merger walks the twenty six comparison keys. Coupon rate basis is not compared, because
it exists only to feed the normalizer. On every key the two families agree after
normalization. The trace records twenty six of twenty six agree.

### Step seven. Look up the booking

Both families read the trade id as SN-2026-0101 and agreed. The pipeline calls booking lookup
with that id. The tool returns the record. The trace records found, the transport used, and
the latency, which was forty two milliseconds.

### Step eight. Compare

The comparator produces twenty six findings. Twenty five are clean. Notional five million
against five million, match. Coupon seven point five against seven point five, match. And so
on. One is a mismatch. Barrier level, document sixty five, booking seventy. The detail reads
term sheet sixty five is not equal to booking seventy.

The note schema has no relations, so no relation findings are added. G01 has no underlying
index section, so the reference check reports no claims.

### Step nine. Assign lanes

Twenty five clean findings go to auto clear. The barrier mismatch goes to triage. Because one
performed check is not clean, the document lane is triage. The trace records the document's
lane and a count of finding types.

### Step ten. Triage

One Claude call is made, for the barrier finding only. It receives the finding, both
citations, and the booking field with its value. It returns a classification of booking
likely wrong, and a desk query. The query it drafted reads, in part:

Term sheet G01 states Knock-in Level of sixty five per cent of the Initial Level,
corroborated by a second span in the summary table. The booking record carries barrier level
seventy, a five point discrepancy on a critical risk term. Please confirm the correct knock-in
barrier is sixty five per cent and authorise amendment of the booking, or identify the
executed document that supports seventy.

The rationale it gave is that both extractors agree with two consistent verbatim spans, so
the document is internally coherent and the booking is the likely error. That is advice. The
finding type and lane were already fixed by code.

### Step eleven. Persist

The document's folder gets the two raw extractions, the merged result, the booking record as
retrieved, the findings, the triage notes, the auto clear list, a summary, and a provenance
diagram. The summary holds the document hash and the hashes the extractions were attested
against, so a later recheck can reuse them without a new model call.

### Step twelve. Score

After all fifteen documents, the scorer opens the manifest. For G01 it looks for a finding on
barrier level of type mismatch. It found one, so that is a strict catch. It then looks at the
other twenty five keys, which the manifest says are clean, and confirms each finding is clean.
None were flagged, so G01 contributes zero false flags on twenty five clean fields. It
compares each family's normalized values to the truth file, field by field.

On the showcase run the whole set scored seventeen of seventeen planted findings caught, zero
false flags on three hundred ninety nine clean fields, all three clean controls auto cleared,
and one hundred per cent agreement between the families. Eighteen checks were not evaluable
and are listed separately, excluded from every rate.

### Step thirteen. Report

The eval report is written as markdown with every number beside its n. The run report and
the desk view are rendered as static HTML from Jinja templates. The desk view leads with
the findings that need a human, each with its citation, its booking value, and its drafted
query.

### The same flow for an option

For G15, an OTC option, step two matches the keyword OTC Index Option and selects the
twenty eight field option schema. The prompt is rendered with that table instead. The option
schema declares a relation, premium amount equals premium rate times notional. In step eight
the comparator evaluates that relation on the document and on the booking. On G15 the booking
fails it, and the finding names the arithmetic: four point one five per cent times twenty five
million is not eight hundred thirty thousand. The scorer counts that relation as its own key.

---

## Part three. When a new product type arrives

Suppose a new document type appears, say an equity swap, with fields nobody has extracted
before.

First, write a schema file for it. List every field with a name, a type from the existing
set, a critical flag, and a description. Add non-compared fields, relations, and tolerances
if the product needs them.

Second, register it. Add an entry to the product registry naming the schema file and the
title keywords that identify the document.

Third, build its golden set. Write documents, bookings, and truth files. Plant discrepancies.
Add a clean control. Add the entries to the manifest with the new product type.

Fourth, run the eval before anything else. The prompt renders the new field table. The
output schema constrains both models to the new fields. The guard, normalizer, merger,
comparator, and scorer all iterate over the schema, so they need no change.

There are three places where code may need to grow. If the product needs a value type the
normalizer does not know, add a normalizer and a unit test. If a field needs a special
conversion, like the coupon per-period rule, add it as a named case in the normalizer, not in
the prompt. And if the field count gets large, check that Claude's structured output grammar
still compiles, because the current two-map shape was chosen after a three-map shape
overflowed at twenty seven fields.

### A note on the fix made today

Until today, the eval harness built a run context that carried a single default schema, the
frozen version one note schema, alongside the per-product registry. Nothing read that field,
but the scorer's truth canonicalizer also had a silent fallback to the same default. Both
were removed. The scorer now requires the document's own schema and has no default. A test
scores an OTC option document and asserts it is measured under the twenty eight field option
schema, and that asking for an option field under the note schema fails loudly rather than
quietly.
