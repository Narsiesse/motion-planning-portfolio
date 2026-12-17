# Explainer — object detection, and training a CNN yourself

Study material for the object-detection rep
(`object-detection-cnn.ipynb`, same folder). Plain words first,
vocabulary after. The questions at the end are yours to answer
in your own words when you are ready — there are no answers
written anywhere in this file, on purpose.

## The core idea, in plain words

A **convolutional neural network (CNN)** learns to see in
layers.

- The first layers learn tiny patterns: edges, corners, a
  patch of red next to a patch of white.
- The middle layers combine those into bigger patterns:
  circles, triangles, arrows, stripes.
- The last layers combine those into whole things: *that is a
  stop sign*, *that is a speed-limit sign*.

Nobody programs those patterns in. The network finds them by
itself, by being shown thousands of labelled images, guessing,
being told how wrong it was, and adjusting a little — millions
of small adjustments, over and over. That adjusting **is**
training.

**Object detection** is then two jobs done at once:

1. **Classification — what is it?** (a pedestrian, a truck, a
   traffic light, a stop sign)
2. **Localization — where is it?** Draw a **bounding box**
   around each thing found: this box, at these coordinates,
   in this image.

Detection = classification + where-is-it boxes. A detector
runs the "what is it?" question at many places and scales in
one image, keeps the boxes it is confident about, and throws
away duplicates.

The notebook beside this file trains the **classification**
half only: the sign is already cropped out of its photo, and
the model answers "which of the 58 signs is this?" It does
not draw boxes, and it does not claim to. That is the honest
bounded form of the rep — the training skill is the same one
a detector's classifier uses, and the box half is covered in
words below so you can explain what is missing and why.

## Where this sits in the stack

**Perception is the eyes.** The stack runs roughly:

perception (what is around me?) → prediction (where is it
going?) → planning (what do I do?) → control (do it).

Everything downstream trusts perception's report. A planner
can only route around a pedestrian it has been told about;
a missed detection is not a planning error, it is an eyes
error, and no planner downstream can fix it.

Two connections to work you already have:

- **Cameras vs LiDAR.** A camera stack has to *learn* what
  things look like from pixels — there is no direct distance
  measurement to fall back on. A trained CNN is exactly the part that does
  that learning. When a camera-based system fails to see
  something, this — features learned from training data — is
  the layer where the failure lives. LiDAR measures geometry
  directly; a camera detector *infers* the world from
  appearance, and inference is only as good as the training.
- **AutoE2E, from the other side of the table.** In the
  AutoE2E work you evaluated a model somebody else trained:
  you ran it, measured its predictions against ground truth,
  and graded what came out. This rep is the other side of
  that table. This time you chose the data, built the model,
  set the training running, and chose the baseline it has to
  beat. Evaluating a detector and training one are the same
  conversation seen from opposite ends — and the evaluator's
  questions (what data? what baseline? what does the headline
  number hide?) are the questions a trainer has to answer
  before anyone else asks them.

## The vocabulary that goes with it

- **Feature** — a pattern the network has learned to respond
  to: an edge at this angle, a red rim, an arrow shape. Early
  features are simple; deep features are close to whole
  objects.
- **Convolution / kernel** — the operation that builds
  features: a small pattern-matcher slid across the whole
  image, lighting up wherever the pattern appears. Sliding
  the same matcher everywhere is why a CNN can find a sign
  in any corner of the frame.
- **Pooling** — shrinking the picture as it goes deeper:
  less "exactly where", more "what is present". The network
  trades position detail for meaning.
- **Classifier head** — the final layer that turns the deep
  features into one answer per class: 58 numbers for 58 sign
  types, biggest number wins.
- **Bounding box** — the rectangle a detector reports for
  each thing it finds, usually as corner coordinates.
- **IoU (intersection over union)** — the standard way to
  score a predicted box against the true box: overlap area
  divided by total covered area. 1.0 is a perfect match;
  a prediction usually counts as a hit at IoU ≥ 0.5.
- **Non-maximum suppression (NMS)** — detectors propose many
  overlapping boxes for one object; NMS keeps the most
  confident box and deletes its near-duplicates.
- **mAP (mean average precision)** — the standard headline
  score for a true detector: for each class, how good the
  ranked detections are (right class, box overlapping
  enough), averaged over classes. This rep reports **no
  mAP**, because it predicts no boxes — it reports plain
  classification accuracy, and says so.
- **False positive / false negative** — reporting something
  that is not there / missing something that is. On the road
  they are not symmetric: a missed pedestrian and a phantom
  pedestrian lead to very different failures.
- **Class imbalance** — when some classes have many more
  examples than others, a lazy model can score well by
  favouring the common classes. It is why the notebook
  compares against an always-predict-the-majority-class
  baseline and looks at the worst classes, not just the
  headline accuracy.
- **Held-out set** — images the model never trains on, kept
  aside for judging. Judging on training images proves
  memory, not sight.
- **Overfitting** — when the model learns the training
  images instead of the general pattern: training score
  climbs, held-out score stalls or falls.

## The honest scale note

This rep is small, and the file says so wherever a number
appears:

- **This rep:** one small CNN trained from scratch on the
  archive's 4,170 files, which hold only 1,615 distinct
  photos — after dedupe, 1,299 photos in the training split
  and 316 in validation — 58 classes, 12 training passes
  (epochs), judged on a held-out slice of the same dataset.
- **A production detector:** trained on millions of images,
  finds many kinds of road users at once, draws boxes,
  tracks objects across video frames, runs in real time on
  vehicle hardware, and is validated against edge cases
  (night, rain, glare, occlusion) that a benchmark subset
  barely touches.

Same family of ideas — features in layers, classify and
locate, judge against held-out truth — at a completely
different scale. The rep's job is to make the ideas
*operable*: you have run the training side yourself, so the
words above describe something you have done, not something
you have only read. It is not a production detector, and
nothing in the notebook dresses it up as one.

## Explain-back questions

Answer these in your own words, out loud or in writing, when
the notebook has run. Questions only — the answers are the
rep's second deliverable, and they have to be yours.

1. In plain words, what does each stage of a CNN learn —
   early layers versus deep layers — and how does it learn
   it if nobody programs the patterns in?
2. Detection is classification plus what? What extra output
   does a detector produce that the classifier in this
   notebook does not?
3. Why does the notebook compare the trained CNN against an
   "always predict the most common class" baseline? What
   would it mean if the CNN could not beat it?
4. Why is the model judged on a held-out slice instead of
   the images it trained on? What lie does judging on
   training images tell?
5. Why does the notebook *not* flip sign images left-right
   as a training augmentation, when flipping is a standard
   trick for ordinary photos?
6. A headline accuracy can look strong while one rare sign
   class is missed every time. How does that happen, and
   where in the notebook's outputs would you catch it?
7. What are IoU and non-maximum suppression for, and why
   does this rep need neither?
8. Where does perception sit in the stack, and what does
   the planner downstream receive from it? Why can't a good
   planner make up for a missed detection?
9. In the AutoE2E work you evaluated someone else's trained
   model. Name two decisions you had to make in this rep
   that the AutoE2E authors had already made for you there —
   and one evaluator's question you now ask differently
   because you have trained a model yourself.
10. A camera-based stack and a LiDAR-based stack both feed
    a planner. Which parts of "seeing" does each one learn,
    and which parts does each one measure directly?
