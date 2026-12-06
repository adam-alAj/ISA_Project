# Instructor disposition request: AC-06 / FR-21

**Purpose:** obtain an explicit requirements decision for the removed 3D
visualization. This record is intentionally blank until the instructor
responds. It does not itself approve a deviation.

## Decision context

- SRS v1.0 AC-06 is a **MUST** requiring the 3D route visualization acceptance
  behavior. FR-21 describes the optional 3D visualization.
- ADR-0022 records that the integrated 3D view failed visual acceptance and
  was removed. The retained application provides 2D map, route, and coverage
  visualization.
- No 3D acceptance test passes in the current product. AC-06 must not be
  marked passed based only on acknowledging that the feature was removed.
- The P9 release gate remains blocked until this requirement has a valid
  disposition and the rest of the P9 evidence passes.

## Instructor response (instructor to complete)

Please select or state one disposition:

- [ ] **Approve a requirements change:** AC-06 is removed or revised for this
  submission. Specify the new acceptance wording or authority document below.
- [ ] **Accept the documented scope deviation for grading:** 3D remains absent
  and AC-06 remains unmet; state whether the project may be graded/submitted
  with this explicit noncompliance. This is not a technical AC-06 pass.
- [ ] **Do not approve the deviation:** restore the 3D requirement and reopen
  implementation and acceptance work before release.
- [ ] Other disposition (describe precisely):

**Replacement requirement / conditions, if any:**

> _Instructor: complete here._

**Instructor name or course role:** ____________________

**Date:** ____________________

**Reply or approval evidence location:** ____________________

## Recording rule

Attach the instructor's original reply or signed decision. Update ADR-0022,
`docs/SRS_v1.1_deviations.md`, traceability, and the acceptance report to match
the decision. If the instructor accepts submission with AC-06 unmet, record
the exception accurately; do not change AC-06 to PASS. If the requirement is
restored, P9 cannot pass until implementation and its acceptance evidence are
complete.
