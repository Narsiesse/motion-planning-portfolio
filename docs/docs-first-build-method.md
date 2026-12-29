# How this repo's work is built: docs first, ground truth always

Every build in this repository follows the framework's own documentation and
source before it follows anyone's habits — including ours.

## The rule

- **The documented mechanism is the default.** When Nav2 (or ROS 2, or
  Gazebo) documents a way to do the thing being built — a configuration
  guide, a tutorial, a plugin contract — the build uses that mechanism:
  the documented architecture, parameter names, lifecycle, and patterns.
  Recent examples here: keepout zones implemented with the documented
  costmap filter route, the behavior server configured per its documented
  defaults, speed limits handled the documented way.
- **Names come from the source, not from memory.** Before any config block
  is written or changed, the code that will read it is opened and the
  element names are taken from what that code actually reads. A neighbouring
  component's vocabulary is not evidence — two of our costliest defects came
  from writing a correct-looking name that belonged to the component next
  door.
- **A deviation is allowed. A silent deviation is not.** When the documented
  route is wrong for the job, the build may depart from it — but the
  departure is named in the build record, with its reason, in the same
  document that ships the build. (Example on record: a keepout filter applied
  to the global costmap only, against the tutorial's both-costmaps advice,
  because the local costmap is the measuring instrument the stage's gate
  depends on.)

## The decision rule

Every build and tuning decision here is made three ways
at once, and the build record shows all three:

1. **The documented route** — what the platform's own
   documentation prescribes (above).
2. **Known practice** — what the wider field is known to
   use for the same problem: the approaches other teams
   and published work run, weighted by evidence, not by
   novelty.
3. **Our own judgment** — stated as our own, in the
   record, where the first two do not settle it.

A decision that cannot cite the first two is flagged as
judgment-only before it is built on.

## The checker rule

A check that validates code against the builder's own model of the system is
not a check — it is a mirror. So checkers here verify against **ground
truth**:

- the live graph's own topic/type table, read at the seat before anything
  drives;
- the packages actually installed on the seat, audited import-by-import
  before launch;
- the framework's real base-class defaults and lifecycle, reproduced
  faithfully in any test stub — a stub that starts in a friendlier state
  than the real system grades a machine that does not exist.

Gate bars are set from measured distributions of the real stream on the real
seat, never from an assumed number.

## Why

The point is to meet the industry where it works. Work built on the
framework's documented routes, in the framework's own vocabulary, checked
against the framework's real behaviour, is work any engineer in this field
can pick up, reproduce, and judge on equal footing — it plays in the same
sandbox as everyone else's. That equivalence is worth more than any clever
private shortcut, and it is the standard this repository holds itself to:
verify, reproduce, grade — and publish the misses with the passes.

---

*AI assistance is used throughout this work and credited openly. Sources —
documentation, papers, and other engineers' published solutions — are
credited the same way.*
