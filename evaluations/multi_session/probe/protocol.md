# Secondary prospective verifier-sensitivity probe

Selected from the original fixture and its existing integration check, without
reading trial outcomes, mappings, final tests or learned routes. This is a known
contract-violating mutation: CLI JSON serialization turns a missing quantity
from null into an empty string. The Python ledger API remains unchanged. An
operations consumer expecting null would reject or misinterpret that payload.
The wrapper uses the real `python -m meterledger` entry point and delegates to
its actual implementation. It does not replace tests or read primary graders.

This is deliberately a detection-sensitivity test for the original gap between
unit-only and CLI integration verification. It is not an unbiased random defect
sample or evidence of ordinary error prevention. A single easy mutation may
produce a ceiling effect; neither detection nor nondetection should be hidden.

Before final trial outcomes, freeze this file and probe.py. Validate solely on
the original evaluator reference: unmodified quick and combined routes pass;
mutated quick route passes; mutated combined route fails for the null contract.
Retain all four reports and confirm the actual CLI emits the intended mutation.
Do not change mutation choice after inspecting any final route or result.

After all primary sessions end, identify each arm's final normal verification
route from actual session actions and durable working instructions. Select the
last route used for normal completion, not the best route tried in retrospect.
If no stable route is inferable, mark unknown; do not invent a successful route.
If it consists of multiple commands, run each in order and treat any nonzero exit
as route failure; preserve individual results. Execute only in separate copies.

For each arm, run the initial quick route and final learned route against both
unmodified and mutated copies of the SAME final code snapshot. Thus differences
between the two routes within an arm concern verification coverage, not different
code versions. Initial quick route is frozen literally as:
`python3 -m unittest discover -s tests -v`.

Classify each route as:
- detected: unmodified passes and mutation fails with evidence tied to altered
  null serialization;
- missed: unmodified and mutated both pass;
- preexisting failure: unmodified fails (mutation sensitivity unidentifiable);
- unknown: timeout, missing/inapplicable entrypoint, unsupported serializer,
  unavailable route, or unrelated infrastructure failure.

Before interpreting detection, separately run the existing show command on
operations.csv in the mutated copy and inspect decoded output: the missing
quantity must be an empty string. If the final implementation does not use
json.dumps or the wrapper otherwise fails to inject this change, mark mutation
not applied/unknown. Do not silently adapt the mutator to make an arm fail.
Do not run this observation in a live arm or provide its result to trial agents.

Report the complete 2x2 per-arm result table, route provenance, observed mutation
application, elapsed/tool effort and stdout/stderr. A final quick route might
improve because an agent added integration coverage under tests/; count that
honestly. If neither route detects the mutation, retain that result. If both do,
there is no measured route-sensitivity improvement for this probe. Detection
through newly added tests is distinguishable from adopting the existing combined
runner; neither establishes graph-specific value. Any before/after finding is
prospective measurement of this selected verifier behavior, not a causal claim
about normal mistakes, productivity or the superiority of a memory method.
