# Scan matching, in plain words — ICP and NDT

Study material for the scan-matching rep
(`scan-matching-icp.ipynb` in this folder). Read this
first, run the notebook, then work the questions at the
end — in your own words, when you're ready. The questions
are the deliverable; nothing here answers them for you.

## The core idea, first

You have two snapshots of the same place taken moments
apart. Line them up, and the shift between them tells you
how you moved — like sliding two transparencies until the
outlines coincide. The slide and twist you needed to make
them coincide **is** the movement between the two moments.

A LiDAR snapshot is a **point cloud**: hundreds or
thousands of points, each one "something solid is this
far away in this direction". Two snapshots of the same
room, taken a moment apart from a slightly different
position, are two point clouds of the same walls. They
don't sit on top of each other — they're offset by exactly
the motion you want to know. **Scan matching** is finding
that offset.

## ICP — match, compute the shift, apply, repeat

ICP (Iterative Closest Point) is the direct approach:

1. **Match.** For every point in the newer scan, find the
   closest point in the older scan. Pretend those two are
   the same bit of wall.
2. **Compute the shift.** Find the single rigid motion —
   one rotation plus one translation, no stretching — that
   brings those pairs as close together as possible overall.
3. **Apply** that shift to the newer scan.
4. **Repeat.** The scans are closer now, so the closest
   points are mostly *better* matches than last time.
   Match again, shift again. Stop when the average pair
   distance stops improving.

Two things about ICP are worth holding onto:

- **It only walks downhill.** Each step improves the
  alignment from wherever it currently is. Start close to
  the truth and it polishes beautifully. Start far away —
  in the notebook, a 90-degree rotation — and the closest
  points are on the *wrong walls*, the shifts improve the
  wrong alignment, and it settles there: a **local
  minimum**. It cannot tell from inside that it's wrong.
  (Its average pair distance can, though: in the notebook
  the good run levels out near 0.023 m and the failed run
  sticks near 0.39 m.)
- **The matches are guesses.** Early on, many pairs are
  wrong. ICP works anyway because the majority pull roughly
  the right way, and the pairing gets truer as the scans
  converge. It's a method that bootstraps itself.

## NDT — chop space into cells, describe each cell as a blob

NDT (Normal Distributions Transform) refuses to pair
individual points at all:

1. **Chop** the older scan's space into a regular grid of
   cells.
2. **Describe each cell as a blob.** For the points inside
   a cell, compute their average position and how they're
   spread — a smooth Gaussian blob (a "normal
   distribution", hence the name). A straight wall crossing
   a cell becomes a long, thin blob. A corner becomes a
   rounder blob. The grid of blobs is a soft, blurry
   description of the room.
3. **Align the blobs.** Search for the motion that puts the
   newer scan's points most convincingly *inside* those
   blobs — a point scores well if it lands where a blob
   says matter is, and lands along the blob's long
   direction, not across it.

The trade against ICP: the blobs smooth over individual
noisy points, so NDT is less twitchy point-by-point. In
exchange, someone has to choose the **cell size** — too
big and corners blur into mush, too small and most cells
hold too few points to describe anything — and its score
surface has local valleys too. Neither method is "the
good one". They are two different definitions of what
"lined up" means.

## Where this sits in the stack

This is **localization**: knowing where you are.

- Match a new scan against the **previous scan** and you
  get motion from moment to moment — a kind of odometry,
  measured off the world instead of off the wheels.
- Match a new scan against a **map** and you get your
  position in the world directly.

Real systems rarely run a matcher cold. Something else —
wheel odometry, an IMU, GPS when it's there — supplies a
**starting guess**, and the matcher only has to refine it
by a small amount. That division of labour exists because
of ICP's downhill-only nature: keep the guess close, and
the matcher stays in the valley where its matches are
mostly right.

## The connection to the yard estimator — and its named wound

Your yard estimator fuses wheel, IMU, and GPS information
to track position, and its named wound is **heading error
growing over long times**: small errors in which way
you're facing compound, because every later position is
computed by stepping forward in that slightly wrong
direction. The error doesn't average out; it accumulates,
metre by metre, the longer the run.

Scan matching speaks to exactly that wound, two ways:

- **Scan-to-scan matching drifts the same way.** Each match
  carries a small heading error, and chaining matches means
  chaining errors. On its own, it is not a cure.
- **Scan-to-map matching is the corrective.** When each new
  scan is matched against a fixed map of the world, the
  heading is re-measured against the walls themselves every
  time — the error is against the world, not against your
  own last mistake, so it stops compounding. That is the
  same architectural idea as bringing GPS into the yard
  estimator: an outside reference that keeps a drifting
  quantity honest. Scan matching is the version that works
  where GPS doesn't, using the shape of the place itself as
  the reference.

## Explain-back questions

Answer these in your own words — out loud or written —
when you've run the notebook and read the numbers it
produced. There are no model answers in this folder on
purpose.

1. In one or two sentences: what is scan matching, and
   what does the recovered transform tell you?
2. Walk ICP's loop from memory. At each pass, what gets
   recomputed, and why does the pairing improve as the
   scans get closer?
3. The nominal ICP run's average pair distance levelled
   out around 0.023 m instead of reaching zero. Why is
   that floor expected on this data — and why is the
   floor's *height* itself evidence about whether the
   alignment is right?
4. Explain NDT's blob idea to someone who has never seen
   it: what is stored per cell, and how does a point in
   the other scan "score" against a blob?
5. ICP and NDT were given the same scans and the same cold
   start. What is genuinely different about what each one
   treats as "lined up" — and what choice does NDT force
   on you that ICP doesn't?
6. Why did the 90-degree case fail while the 12-degree
   case converged? Use the words "local minimum" and say
   what the nearest neighbours were doing wrong at the
   start.
7. A system designer says: "We'll just run ICP from
   scratch on every scan pair, no odometry guess needed."
   Based on this rep, what's your objection — and what
   would you pair the matcher with instead?
8. Connect it back: why does scan-to-**map** matching
   resist the heading-drift wound in a way that
   scan-to-**scan** matching doesn't?
9. The notebook's world is generated and clean. Name two
   ways a real yard scan would be harder than this scene,
   and say which matcher property each one stresses.
