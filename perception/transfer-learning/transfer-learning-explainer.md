# Explainer — transfer learning + LSTM, in plain words

Study material for the transfer-learning rep
(`transfer-learning-lstm-rep.ipynb` in this folder).
Written to be read *before* running the notebook, and
again after. The explain-back questions at the end are
questions only — the answers are yours to give, in your
own words, when you get there.

## The core idea, first

**Borrow the eyes. Train only the small new ending.**

Training a big image network from zero takes a mountain
of labelled data. Transfer learning skips the mountain:
a network that somebody else already trained on ImageNet
— millions of labelled photos — had to learn how to *see*
on the way: edges, shapes, textures, objects. That seeing
is reusable. So the recipe is:

1. Take the pretrained network and **chop off its final
   layer** — the part that answered "which of 1,000
   ImageNet categories is this?"
2. Run each driving frame through what is left. What comes
   out is a list of numbers called **features**: the
   network's description of what it sees in that frame.
3. **Freeze** the chopped network. Its weights never
   change. It is a fixed measuring instrument, not a
   student.
4. Feed **sequences** of those feature lists to a small
   new model with memory — an **LSTM** — and train only
   that small part to answer the new question: *what is
   the steering angle?*

Only the ending learns. That is what makes it transfer
learning rather than ordinary training: the knowledge
moves from one task (naming photos) to another (steering)
without being re-earned.

## The recipe this rep mirrors

In Lecture 4 of MIT 6.S094, Lex Fridman describes the
Udacity steering competition: given sequences of driving
images, predict the steering angle. The third-place
finisher used exactly the move above — a large CNN
pretrained on ImageNet, its final layer chopped, its
features fed to an LSTM that read them in time order.

The rep rebuilds that recipe honestly at small scale:

| | Competition (Fridman's account) | This rep |
|---|---|---|
| Backbone | a giant ImageNet CNN | ResNet50, ImageNet weights |
| Features per frame | ~3,000 | 2,048 |
| Sequence length | 50 frames | 10 frames |
| Training data | the full competition set | first 4,000 of 8,036 frames |
| What trains | the LSTM head | the LSTM head (CNN stays frozen) |

The **2,048** deserves a plain word. A feature count is
not a quality score and not a dial somebody set — it is
whatever width the chosen backbone happens to output at
the layer where it was chopped. ResNet50 outputs 2,048
numbers per frame. Fridman's ~3,000 belonged to a
different, larger backbone. The recipe is the same; the
backbone, and therefore the count, is not — and the
notebook prints and asserts the 2,048 it actually
produced rather than borrowing the bigger number.

## Why a sequence — what the LSTM adds

A single frame can show a curve. Only a sequence shows
the curve *arriving*: how fast the road is bending,
whether the car is drifting toward the edge, whether the
steering has been correcting for the last half-second.
An LSTM reads the feature lists in time order and carries
a running memory of them, so its prediction can use where
the road has been, not only where it is.

The rep's windows are **10 consecutive frames** — about
one second at the log's ~10 frames per second — and the
target for each window is the steering angle of its
**last** frame: read the recent past, call the present.
The competition used 50-frame windows; with only ~4,000
frames kept, 50-frame windows would leave too few
near-independent sequences to learn from, so the rep uses
10 and says so.

That is also why the notebook trains **three** models on
the same held-out stretch of road, not one:

- **Predict-the-mean** — always answer with the average
  training steering. No eyes, no memory. On a log that is
  ~55% near-straight frames, this lazy answer is a real
  hurdle, not a straw man.
- **A single-frame head** — a small linear model on the
  last frame's features only. This isolates what the
  borrowed eyes alone are worth, with no memory.
- **The LSTM** — the same features as a 10-frame sequence.
  The gap between this model and the single-frame head is
  the measured size of what the sequence adds, on this
  subset, at this scale.

## The split — one cut in time, and why shuffling would leak

The frames are cut **once, in time order, at ~80%** of the
frames used: earlier frames train, later frames are
validation. Windows are built separately on each side,
only inside recording segments — no window crosses a
recording gap, no window crosses the cut, and no frame
appears in both sets. Where the cut falls inside one long
recording, the first 9 validation frames after the cut
are dropped as a guard, so nothing validated sits within
one sequence-length of a training frame.

The alternative — shuffling all the frames and dealing
them out randomly — would quietly wreck the measurement.
Neighbouring frames are near-duplicates: at ~10 frames
per second, the frame a tenth of a second later shows
almost the same road at almost the same steering angle.
Shuffle, and the validation set fills with near-copies of
training frames. The model would then score well by
recognising frames it has effectively already seen, and
the validation number would be a lie about how it handles
road it has never seen — that is the leak. The time cut
is slower to reward and harder to game, and it matches
the real question: *judge the model on later road it has
never seen.*

(Shuffling the already-split *training windows* during
training is a different thing, and is fine — by then the
split has already happened.)

## The notebook's run, in one paragraph

Udacity's recorded driving log: 8,036 frames, center
camera only, first 4,000 kept in time order. Frozen
ResNet50 turns each kept frame into 2,048 features,
extracted once and cached to disk, so retraining never
re-runs the CNN. The time cut at frame 3,200 leaves 3,177
training sequences and 782 validation sequences of 10
frames each. All three models are judged by RMSE on the
same 782 validation windows; the honest floor is the
predict-the-mean RMSE of 0.1587, computed from the true
validation steering values. Every number the run produces
is a small-subset number — the point of the rep is the
three-way comparison, never a score comparable to the
competition's.

## Explain-back questions

Answer these in your own words when you study this — no
answers are written here, on purpose.

1. In one breath: what is kept from the pretrained
   network, what is thrown away, and what is the only
   part that trains?
2. What is a "feature" in this build — what produces it,
   how many numbers is it here, and why is it 2,048 here
   when Fridman's account says ~3,000?
3. Why does the CNN stay frozen? What would stop being
   true about the build if its weights were allowed to
   train?
4. What can a 10-frame sequence show that a single frame
   cannot? Name one driving situation where that
   difference should matter for steering.
5. Why does this rep use 10-frame windows when the
   competition recipe used 50 — and what is lost by
   shortening the window?
6. Walk the split: where is the cut, what is built
   separately on each side, and what does the 9-frame
   guard after the cut protect against?
7. Explain the leak in your own words: if the frames had
   been shuffled before splitting, what would end up in
   the validation set, and why would the resulting score
   flatter the model?
8. Why is predict-the-mean a real hurdle on this
   particular log rather than a straw man — and what
   would it mean if neither trained model could beat it?
9. What does the gap between the single-frame head and
   the LSTM measure, exactly? If that gap came out at
   zero, what are the honest suspects?
10. Which numbers from this rep may never be compared to
    the competition's results, and why not?
