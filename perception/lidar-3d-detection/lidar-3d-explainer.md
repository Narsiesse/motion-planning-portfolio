# Explainer — LiDAR 3D object detection, in plain words

Study material for the `lidar-3d-detection.ipynb` build.
Read this first, run the notebook second, then take the
explain-back questions at the end — in your own words, when
you get there. The questions are the deliverable; there are
deliberately no answers written anywhere in this file.

## The core idea, first

A LiDAR unit is a spinning laser. It fires pulses of light
in every direction, thousands of times per second, and times
how long each pulse takes to come back. Distance is just
light's speed multiplied by that time, so every returning
pulse becomes one measured point in 3D space: this far
forward, this far to the side, this high. One full sweep is
a **point cloud** — tens of thousands of points that trace
the real shape of everything around the vehicle.

**3D object detection** is the step that reads that cloud
and finds the clusters of points that are *things*: that
cluster is a car, that one is a pedestrian, that one is a
cyclist. Around each one it draws a **3D box** — where the
thing is, how long, wide and tall it is, and which way it
faces — and attaches a label and a confidence score.

That is perception in three dimensions instead of a flat
photo. A camera tells you something is *in that direction*.
A point cloud tells you it is *there, that big, facing that
way* — measured, not guessed from pixels.

## The vocabulary that carries the idea

- **Point cloud** — the raw output of one LiDAR sweep: a
  list of (x, y, z) points, usually with a reflectivity
  value per point (how strongly the surface bounced the
  laser back).
- **Bird's-eye view (BEV)** — the scene drawn from directly
  above. Distances on a BEV plot are true metres, which is
  why almost all LiDAR work is drawn and much of it is
  *computed* in BEV.
- **3D bounding box** — seven numbers: centre (x, y, z),
  size (length, width, height), and yaw (which way the
  front points, as a rotation around the vertical axis).
- **Score / confidence** — the detector's own estimate of
  how sure it is. A threshold decides which boxes get
  reported; the threshold is a choice, not a truth line.
- **Pretrained** — the network's weights were learned
  earlier, by someone else, on a large labelled dataset
  (here: KITTI). This build runs those weights; it trains
  nothing.

## The two main families of approach (headline level)

**Voxel / pillar methods** — grid first, then detect.
Divide the ground into a regular grid. A *voxel* is one 3D
cell of that grid; a *pillar* is a full-height column of
cells. Summarise the points inside each pillar into one
feature list, lay the summaries back on the grid, and you
have a picture-like grid — a "pseudo-image" — that a fast,
ordinary 2D convolutional network can read. **PointPillars**
(the model in this build) is the pillar member of the
family. Strength: speed, because it reuses mature 2D
machinery. Cost: the grid blurs fine detail — a pedestrian
is only a few pillars wide.

**Point-based methods** — detect from the raw points.
Networks in this family (PointRCNN is the classic name)
work on the points themselves, proposing boxes from the
geometry directly. Strength: nothing is blurred by a grid.
Cost: raw points are irregular and heavy to compute on, so
these are usually slower.

Most production-flavoured systems you will meet are in the
grid family, or hybrids of the two. Knowing the split —
*grid the world, or work the points* — is enough to place
almost any LiDAR detector paper you will ever be handed.

## Where it sits in the stack

The stack runs: **sensors → perception → tracking →
prediction → planning → control.**

This build is **perception**, and specifically the LiDAR
half of it. Its output — the list of labelled 3D boxes — is
the input everything downstream consumes. The tracker
stitches boxes into objects that persist over time, the
predictor guesses where each object is heading, and the
planner (the subject of the rest of this portfolio) finds a
path that respects all of them. A planner can only be as
honest as the boxes it is handed: a missed pedestrian in
perception is a hazard the planner never even sees.

## The camera-vs-LiDAR thread

This build is the other side of a question that runs
through the whole programme: can cameras alone do this job,
or do you need the laser?

- A camera is cheap, high-resolution and reads colour,
  text and lights — but depth from a flat image is
  *inferred*, and inference can be confidently wrong.
- LiDAR *measures* depth directly, works the same in the
  dark, and gives true-scale geometry — but it is sparser
  than a photo, costs more, and its points carry no colour
  or text.
- The detector in this notebook never sees a photograph.
  Every box it reports is argued from measured geometry
  alone. Running it is the fastest way to feel both the
  strength of that (boxes land where things measurably are)
  and the weakness (far away, a cyclist is a handful of
  points, and the detector starts to miss).

Neither side "wins" in this file. The point of the build is
to have run the LiDAR side with real machinery, so the
argument is grounded in something operated, not something
read.

## Why this is the heaviest of the five builds

Three honest reasons:

1. **Data size.** One LiDAR frame is small, but the real
   datasets are not: full KITTI is tens of gigabytes, and
   the larger driving datasets run to terabytes. Serious
   work starts with a data logistics problem.
2. **Library weight.** The detector is not a pip one-liner.
   The first version of this build ran it through a big
   detection library standing on compiled operations that
   must match the Python, PyTorch and CUDA versions almost
   exactly — and that stack would not install on a modern
   runtime at all, so the detector never ran. The rebuild
   (Nov 22, 2026) routes around the weight instead of
   lifting it: the network travels as one published ONNX
   model file, a single standard runtime executes it, and
   everything the library used to hide — pillarization,
   decoding, NMS — is written out in plain NumPy in the
   notebook. The lesson survives the fix: in real
   perception work the dependency stack is part of the
   engineering, and choosing a lighter one is a design
   decision, not a shortcut.
3. **Compute.** Training one of these detectors from
   scratch is days of GPU time — that part has not changed,
   and this build still trains nothing. Inference is the
   honest surprise of the rebuild: once the compiled
   library is out of the way, a single frame runs in about
   two seconds on a plain CPU, so the notebook no longer
   refuses to run without a GPU. Heavy to train, light to
   run once — both halves are worth knowing.

That heaviness is also why the notebook is built around a
**seam** — and why, when the first seam proved fatal, the
build was re-cut around a better one rather than varnished.
Everything (downloads, hashes, loading, plotting, box
geometry, and now the detector itself) is proven
independently, and each stage fails loudly if its inputs
are not what they claim to be. A heavy build you can
interrogate beats a light one you have to take on faith.

## Explain-back questions

Answer these in your own words when the build has run —
spoken or written, but yours. (Questions only, by design.)

1. In one breath: what does a LiDAR actually measure, and
   how does a pile of those measurements become a point
   cloud?
2. What are the seven numbers of a 3D box, and why does the
   planner downstream care about the seventh (yaw) at all?
3. PointPillars turns the cloud into pillars and then a
   pseudo-image. What is gained by that trick, and what is
   lost?
4. How does a point-based detector differ, and what would
   you expect to pay for the difference?
5. The notebook reports detections above a score of 0.30.
   What changes if the threshold moves to 0.10, or to 0.60 —
   and who should get to choose it?
6. Why does this notebook refuse to quote an accuracy
   number for its run — and what extra material would you
   need before one could honestly be computed?
7. A box appears in the plot where the raw cloud shows no
   cluster. Walk through what you would check, in order,
   before believing or discarding it.
8. Where does this build's output go next in the stack,
   and what breaks downstream if a pedestrian is missed
   here?
9. State the camera-vs-LiDAR trade in your own words, one
   strength and one weakness each, using something you saw
   in this build's plots as your evidence.
10. This build's heaviest seam was the library install, not
    the model — the first version's detector never ran
    because its compiled stack would not install. Why is
    that a normal thing to say about real perception work,
    and what did the ONNX rebuild change about where the
    seam now sits?
