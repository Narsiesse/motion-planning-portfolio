# Explain-Backs — Collected

His own words, collected for review — every explain-back graded VALID in the
daily logs, gathered in one place so the reps can be re-read without digging
through the record.

Explain-backs by Narsiesse, in his own words; compiled by Beulah, Nov 24, 2026.

Transcription note: answers are reproduced exactly as filed in the logs,
including the small typo fixes the logs already applied and noted (the fixed
text is used; the logs' fix markers are dropped). Where a log filed an answer
verbatim with his typos kept, they are kept and the entry says so.

---

## 1. EKF — sensor fusion read-through

EKF — closed 9 of 9, Nov 23, 2026 (plus the warm-up).

**Warm-up — What is the filter doing that neither sensor can do alone?**

> The filter holds a position (x, y), a velocity (vx, vy), and a running measure of its own doubt (matrix P), whereas no sensor in this particular build measures velocity. The filter is able to carry the track of the sensors, through their gap, and averages the noise down and blends two different shaped reports into one track that also knows how fast the model is moving.

VALID — Nov 23, 2026, 14:17

**Q1 — The state, the doubt P, and the predict/correct loop**

> The filter keeps both the state estimate and the doubt P. The filter has two steps in its loop: roll the state forward along with the motion model and, once a measurement is given, compares it to the original state prediction and the nudge. The filter matrix P shrinks from the fresh evidence that reduces the doubt.

VALID (1/9) — Nov 23, 2026, 14:32

*Beulah's note for the record: he stated P shrinks on correct; the other half — P grows on predict — was in the piece but not in his answer. The record was completed with that note, not a fail.*

**Q2 — Innovation and the Kalman gain**

> The gap is the innovation, that is, the difference between what the sensor reported and what the state predicted the sensor would report. The Kalman gain turns the gap into a nudge, set by the filter's doubt (P) against the sensor's noise (R); herein, if P is large and the sensor noise is small equals high gain, whereas a small filter's P measured against a large sensor R yields a low gain. A high gain indicates a big nudge — which has the guess shift towards the sensor guess and a low gain indicates a small nudge — which barely moves the guess.

VALID (2/9) — Nov 23, 2026, 15:00

**Q3 — Why the EKF exists: linearization and the Jacobian**

> The Kalman filter is a straight line function measurement of a given state, yet a radar calculates the range and bearing on a curve. Because there is no straight line formula between the state and the radar reading, the EKF uses linearization at each step to replace the curve around the current guess, along with its tangent. The Jacobian is the tangent's machine form, the table of slopes [of] the measurement function and how much the guessed range changes per metre of x, per metre of y along the same bearing — all evaluated at the current guess position.

VALID (3/9) — Nov 23, 2026, 15:20 (first filed in two parts; he flagged the Jacobian clause as still owed himself, then completed it)

**Q4 — Wrapping the bearing innovation**

> The bearing innovation is wrapped — bearings are angles found within a circle. The wrap is essential, because left unwrapped in a concrete case the guess with a true error 2 degree (+179 bearing, -179 radar) can be misinterpreted and read as a -358 degree error. So, the best way to avoid enormous 358 degree misses is to ensure the filter takes the short way around the circle — in between +179 and -179, using [−π, π].

VALID (4/9) — Nov 23, 2026, 16:10

*His NB, filed with the answer: his keyboard has no π key — "pi" spelled out is accepted as-is.*

**Q5 — Constant-velocity model mismatch and the sigma_a knob**

> The filter's flawed assumption of constant velocity, a straight line prediction, becomes noticeable when it does quarter circle turns and then straight again. As seen with the filter's error differences of 0.25 m on straight aways and rising to 0.655 m in the turn. This creates a bulge in the error, which indicates a model mismatch, not any type of sensor noise. Using the sigma_a knob, the allowance the filter makes for acceleration not in the model, by turning it UP the filter shows the velocity is changing. Then, it follows the predictions less and follows the turn tighter and turning it DOWN on the smooth straights is fine, but on turns the lag worsens and the filter thinks it is going straight when the vehicle curves away. [this is a tough one to word properly]

VALID (5/9) — Nov 23, 2026, 17:36

*Beulah's note for the record: one half unstated and noted back to him — raising sigma_a's price: jitter on the straights from chasing sensor noise. Implied by the trade, not stated.*

**Q6 — Why "EKF vs raw lidar" is the honest headline**

> It is better to have the 'EKF vs raw lidar' headline, because this headline becomes the comparison that the RMSE needs against something, like raw lidar data. And it answers what the filter's value is good (or not) against, i.e., give me raw readings and this filter will hand you better readings. The comparison is based on the same readings, with the same sensor, same steps, with the filter the only difference. In a comparison there is a winner and a loser, if the filter's results end up worse than the raw lidar readings, it means the fusion destroys information (the model's errors and the gain's choices are doing more damage than the noise they remove.

VALID (6/9) — Nov 23, 2026, 17:56

**Q7 — Mapping the EKF onto his own odometry + IMU + GPS estimator**

> In this real-data estimator, the predictor role uses rolling forward on wheel odometry and the IMU between fixes, while the EKF applies the motion model F to do the same roll forward. Then, for the corrector role, the GPS fix arrives by pulling the drifted estimate back towards the fix, when the EKF corrector step is the measurement and the nudge combo. The EKF calculates how much the GPS fix is allowed to move the estimate, while the real-data estimator model decides by gates set by judgement, accept or reject thresholds chosen by hand.

VALID (7/9) — Nov 23, 2026, 18:25

*Log note: the question was reworded at his request into three numbered sub-asks before he answered — he took it in one pass.*

**Q8 — The cold velocity start**

> In this example, the filter error starts high and falls fast, because the notebook starts the filter cold on velocity (vx=0, vy=0), but the object is actually moving as 6 m/s. The recovery process is written into the starting P, the filter opens with a large P means early Kalman gains, so the first numbers land with big nudges and the innovation big, too. Because the predictions are wrong, this drags the velocity estimate back into line within a second, shown as the evidence piles up P shrinks and the filter settles into its normal rhythm.

VALID (8/9) — Nov 23, 2026, 18:40

**Q9 — Outright failure from a bad start**

> Because the EKF method relies on the tangent matching the curve near the guess, the one situation where an EKF can fail outright is from a bad start. EKF works best with a decent track laid out well but cannot rescue a poor starting position, because its only tool, the tangent, relies on wherever the guess happens to be standing or starting from.

VALID (9/9) — Nov 23, 2026, 18:53. EKF read-through closed.

---

## 2. PID — control read-through

PID — closed 10 of 10, Nov 24, 2026 (Q1–Q4 on Nov 23; Q5–Q10 on Nov 24).

**Q1 — What P, I, and D each react to**

> PID is three ways of reacting to a gap. P reacts to the error now, so a big gap has big steering correction and vice versa for a small gap, small correction. The D reacts to how fast the error is changing. Depending on if a gap is either closing fast or opening fast, D stops the correction from worsening. The I reacts to the error that keeps hanging around, to prevent an error from building up too much and preventing a correction to close it.

His closing restate of I, which closed the question:

> The I reacts to the error that keeps hanging around and growing bigger until the correction is big enough to close for good.

VALID (1/10) — Nov 23, 2026, 19:06–19:10

*Correction note from the log: in the first pass above, I's target was right but its mechanism was stated inverted — I does not prevent the error building up; I IS the buildup: it adds the lingering error up over time so the correction grows until it is big enough to close the gap. The restate fixed the direction and closed Q1.*

**Teaching rep — the I term, in his own truck picture**

> I is the correction that happens when a truck steering has a slight pull to the left and once I notice I pull the truck back to the right slightly until it eventually corrects and I am holding my lane, but the idea of I is that this left pull remains a constant adjustment happens over time rather than suddenly.

VALID — Nov 23, 2026, 19:19 (a separate rep: he asked to be taught I plainly, then explained it back in his own picture)

**Q2 — Why P alone cannot fix a constant pull**

> P reacts but has no memory and only sees what happens now or when a half meter error earns a half meter correction. Then it forgets until the next time. One idea is a fast pull it steering turn to miss an object on the road then normal steering until the next obstacle on the road appears whenever that may be.

VALID (2/10) — Nov 23, 2026, 19:24

**Q3 — Why D is tuned before I**

> When tuning of PID, the tuning adds D before I, because D settles the vehicle after a swing and determines if the vehicle is still overshooting or has it settled. If it has or does not settle, only then does I get added to the tuning process to correct the error. The PD stage of tuning helps to determine if the swing has lessened and the tracking has settled. if all three were tuned simultaneously then it would not be known where the fault or error lies and defeats the purpose of tuning in the first place.

VALID (3/10) — Nov 23, 2026, 19:47

**Q4 — Reading a failure plot: oscillation**

> When a run's failure plot swings side to side across the path and never settles, this type of failure is called oscillation and the main culprit is often that the Kp is too high. The correction is to turn Kp down a notch.

VALID (4/10) — Nov 23, 2026, 20:23

**Q5 — Why the prediction is written before the run**

> Predictions are written, in a log before, to keep the work honest. When you state this change should do X and this measurement should move Y, then the run tells you if you were right or wrong. These are important teaching moments, which also provide evidence of work prediction progress. But, if the log's predictions are only ever filled in after the fact, the misses will quietly disappear and the log becomes merely a summary.

VALID (5/10) — Nov 24, 2026, 08:51

**Q6 — Why Stage 3 is judged on the last-5-seconds (tail) error first**

> Stage 3 judges on the last 5 seconds of error first is a fair measuring I term, because its job lives at the end of the run or the mean error over the last 5 second tail. So that, there is no mixing of either the opening swings, or any lane changes, and I work can be clean and easily recognized.

VALID (6/10) — Nov 24, 2026, 09:00

**Q7 — Where PID sits in the stack**

> The planning layer, decides where to go, given information from the perception layer just above it, which sees what is all around the vehicle. Then, under the planning layer comes the controlling layer, where PID sits and makes the vehicle follow the planner's path. Lastly, under the controller is the actual vehicle itself: the steering, the brakes, and the physics.

VALID (7/10) — Nov 24, 2026, 09:18

**Q8 — Tuned gains moved to a heavier, faster vehicle: what carries over**

> When PID is carried over from a lighter vehicle to a heavier vehicle, the method to make new adjustments to the heavier vehicle remain the same; the walk from P to D then I one knob at a time, to tune to the heavier vehicle's mass. Here is another opportunity to make predictions before each dial is turned and this re-tuning starts from the PID method itself not the old values of the lighter vehicle.

VALID (8/10) — Nov 24, 2026, 09:51

*Beulah's note for the record: the speed half of the why was noted back — twice as fast means errors grow twice as fast and the same steering sweeps more road per second. (He ruled the answer complete for the question as asked; the note is the file's half, not a deduction.)*

**Q9 — The planted steering bias: what it stands in for, and why it lives in the plant**

> The planted steering bias is meant to represent every constant push a real vehicle can experience that happens naturally or spontaneously, while on the road, like an off alignment pull, road crowning on a country road, load shift, or a steady unexpected crosswind. These biases are planted in the simulated vehicle's physics and intentionally not told to the controller, in order to recreate real world scenarios rather than manufactured known ones that can be accounted for. This way PID discovers the errors and their inferred bias size and deals with them as they show up unexpectedly.

VALID (9/10) — Nov 24, 2026, 10:31

**Q10 — The follower errors and the back-up drift: one quantity**

> Both the look ahead follow errors and the backward drift at FROBI are textbook examples of cross-tracking error, meaning the gap between the vehicle and its reference path.

VALID (10/10) — Nov 24, 2026, 10:54. PID read-through closed.

*Beulah's note for the record: the question's second half — what a PID would have been doing about it — was not spelled out in the answer: PID steers on that one number, P/I/D all reading the gap and closing it. For the file only, per his Q8 ruling.*

---

## 3. AutoE2E ticket — the explain-back in seven pieces

AutoE2E ticket — closed 7 of 7, Nov 22, 2026.

**Piece 1 — The symptom**

> When attempting run the original vendor's code, against their own checkpoints, at load time, their own inspector rejected their file, so their model could not be run. The vendor's code rejected their own file.

VALID — Nov 22, 2026, 11:53–12:02

**Piece 2 — The root cause**

> Once the extraction opened the checkpoint, then their inspector attempted to check the file against the embedded digest called metrics _sha256. The inspector found the fingerprint field the files carried for its internal metrics was stored as None, not written at publication. But, the weights fine so the model was not wrong.

VALID — Nov 22, 2026, 13:19

*His addition, dictated and filed at his direction (Nov 22, 13:21): "our extraction found" — the extraction was the combo's work, his direction and Beulah's hands, and he wanted the record to say so. The Piece 2 answer above remains verbatim and untouched.*

**Piece 3 — Why it mattered**

> Because the embedded digest, metrics_sha255 was absent, the vendor's released code and checkpoint could not run *at all*. Anyone who attempted a download would hit the same wall we did — the file rejected itself, before the model even loaded. Overall, the public pipeline was broken as shipped, and no measurement of that checkpoint could be taken through it period, that is, until either the artifact or the inspector was dealt with, accordingly.

VALID — Nov 22, 2026, 13:35

**Piece 4 — Fix A: repair the artifact**

> In order to repair the artifact, we took the digest the file that should have carried (computed by our extraction, `ac270ade…d6d4f`), inserting it into a copy of the checkpoint. It is important to note, that the original remains untouched, meaning no weights were altered. In this way, every tensor in the copy verified identical to the original and the repaired copy's own fingerprint: `485d4b88…574d`. The test includes the pristine inspector — the vendor's code, unmodified — accepts the repaired file, along no warning.

VALID — Nov 22, 2026, 16:31

**Piece 5 — Fix B: patch the inspector**

> After Fix A repaired the file, Fix B makes a change to their inspector code, but not the file. In this way, the original checkpoint remains as published and untouched. The Fix B inspector accepts a checkpoint with the digest field missing only when the file's SHA-256 whole file matches the original published hash: ca8b43...29b. Anything else gets rejected, and this was proven by the tamper test, using the same file with one byte appended (hash fc2abf36...), which was rejected.

VALID — Nov 22, 2026, 18:22 (typos fixed at his direction that evening — capital F on Fix A/Fix B, a capital I, a stray space, and "in the way" corrected to "In this way"; substance untouched)

*Beulah's footnote from the log (not his words): the legacy path also prints a loud warning — a mechanism detail outside the three asked points.*

**Piece 6 — The controls**

> These two evals were run as a controlled pair, with the same 110 samples, configuration, and pinned code revision, and the only difference between them was the door. Here Eval 1 was the original file through the patched inspector, while Eval 2 was the repaired file run through the pristine inspector. From this came two negative controls (NC1/NC2), NC1 proved our pristine inspector, restored byte identical, rejects the original file, hence proving the defect is real and its repair changes the verdict. Meanwhile, NC2, containing the tampered copy was outright refused, in piece 5's test, thus proving Fix B's gate is a check, not a blanket pass.

VALID — Nov 22, 2026, 18:37 (filed with two mechanical fixes under his common-sense rule, noted in the log; wording otherwise his)

**Piece 7 — The proof**

> Both Eval 1, with the original file and the patched inspector, and Eval 2, containing the repaired file and the pristine inspector, produced every metric digit-for-digit identical: ADE at 1s, 2s, 3s, 5s, FDE, longitudinal, lateral, coverage, all of them. The headline: ADE @ 3s = 0.7634 through both doors; delta = 0.0.
>
> What Eval 1/Eval 2 proves is that neither fix changed the model nor its computation; they only changed whether the file is accepted, or not and that the measurement taken through the repaired pipeline is the model's true measurement.
>
> The scope fence: our 0.7634 is based on only 110 samples on the nuplan configuration, whereas the vendor's published 0.915 is based on the full 11,035-sample set. Because the evals were done based on different measurement sample sizes, we did not try to claim we either beat or matched theirs.

VALID — Nov 22, 2026, 19:01. Ticket explain-back complete, 7 of 7.

*Note from the log: his first Piece 7 submission was Beulah's prompt text pasted back and was declined as not his words; nothing was filed from it. The text above is his redo, in his own words. Paragraph structure was fixed at his direction (Nov 22, 19:02); wording unchanged.*

---

## 4. Earlier reps

**Sigmoid — the squasher at the gates** (from the cab)

> Sigmod is a type of sqauasher used at gates to help determine if something is keep or not, remembered or forgotten; the values found near 1 mean keep or remember, whereas values near zero mean forget or don't keep. Commonly the value only gets close to either 0 or 1 and a value of say .7 means keep or remember most of it. Sigmod can also be considered the language of how much dealing with gate values.

VALID — Nov 22, 2026, 01:49 (filed verbatim, his typos kept, as the log records them)

*Beulah's precision note, given at the time (not a failure): the one landmark he didn't use — input 0 comes out 0.5, the middle of the S.*

**SLAM — the three-catches pack, 1 of 3** (Fridman Lecture 3)

> Localization and mapping at the same time and, within the map the vehicle builds; GPS and IMU are used to add extra signals

Follow-up (the piece the first pass hadn't mentioned — the tracked features):

> SLAM is tracking or detect unique features, and how they move, while adding them to your path or trajectory via 3D space (and time?)

VALID — Nov 21, 2026, 12:30 and 12:33. SLAM rep complete.

**SIFT — the three-catches pack, 2 of 3**

> SIFT, the old school method, to find or determine recognizablr unique features in an image (even when they shift/grow/shrink/turn. SIFT exists within the visual pipeline, odometer, to straighten the stereo pair and gain depth, while detecting various features, as well

VALID — Nov 21, 2026, 12:38 (filed verbatim, typos kept)

*Beulah's precision note from the log: straighten + depth are the steps around SIFT; SIFT's own job is the detecting.*

**End-to-end — the three-catches pack, 3 of 3**

> It skips the hand built pipeline completely, even though the raw stereo data still goes in and the trajectory path comes out-via training against the ground truth using LiDAR sensors!

VALID — Nov 21, 2026, 12:43. Three-catches pack complete: SLAM, SIFT, end-to-end.

**CommonRoad — the defect that printed PASS**

The build: the official CommonRoad drivability checker run on a real
scenario (DEU_A9-2_1_T-1). The audit starter had a defect — its goal_reached
came back as a word that reads as true, so the checker printed PASS on a
scenario that never reached the goal. At his word ("apply it, yes") the fix
was applied Nov 16, 2026: the exception path returns False. Verified the same
evening: classification GOAL_MISS, every other verdict identical including
TR1 9.228398999921161 digit-for-digit, built-in scenario still PASS.

> a word came back and a word is considered true, enough we wanted number value so there was defect in the code that lead to the PASS.

VALID — Nov 16, 2026, 21:09. (Fix noted per his rule: "defeat" → "defect" —
he confirmed the next day it was a typo for "defect." One vocabulary note
given lightly at the time: False is a true/false value, which in Python
literally doubles as the number 0 — his instinct was closer than it looked.)

**Fields2Cover — explain-back still owed**

Not yet done — listed here at his direction (Nov 24, 2026) so the list is
complete. The rep is one of the five named items and will cover the v8 clean
run, reproduced digit-for-digit Nov 17, 2026: 8,341 points, 1,162.8 m,
worst radius 2.00 m — with 2 m passing and 5 m failing as the negative
control. When the rep is done and filed, his words go here.

---

## LiDAR Q10 — VALID (Nov 28, 2026, 16:05, voice answer pre-shift)

Question: why the first version of the detector never ran, and what the rebuild did about it.

His answer (verbatim, mechanical fixes noted): "Yeah, this is a great question. Basically what this is teaching me is there's more than one way to skin the cat. We had to find a workaround because the stack we were using to do the detecting — to have a detector do its work — needed the three different setups. And the important thing is that it couldn't set up — okay, that wasn't the important thing — the important problem was that they wouldn't work together. So we could open up the dependencies package, and the dependency package was what we needed; if we didn't have that, everything we're doing is a waste of time. So what we found, using the ONNX [dictation: "OnX"] and the NumPy, to explain what would come out of it, was you did a workaround — so that it worked around the weights — we found basically a patch, let's say, that helped us get the information out of it. So it's like, you know, a black box got lost — the plane crash, everyone knows it — we found a way to figure out where the black box was so that we could figure out how the plane crashed, why the plane crashed, and get all the data so that we could prevent that again. And it was important for us to learn this because — okay, for me, the reason I want to learn this is now I know going forward this is normal, because getting Python and that second one I forgot [PyTorch — his own flag] and the CUDA all to line up, they had to, so we could do a comparable that would show our work truthfully. This is the way it goes. So it's almost like there is no other way — okay, if you're going to do this work, this is the effort you gotta do."

Grading notes: VALID. All three required points landed: (1) the original failed because the three-part stack (Python / PyTorch / CUDA) had to match exactly and wouldn't work together — self-corrected live from "couldn't set up" to "wouldn't work together," which is the precise failure; (2) the rebuild routed around it with ONNX + plain NumPy to get the model's information out (his black-box recovery analogy — the trained model was the cargo worth recovering from the un-runnable stack); (3) the lesson in his own words: this is normal — aligning the stack is part of the effort of doing this work at all. Not mentioned: the ~2 s/frame CPU surprise (file's half, recorded here, not a deduction). LiDAR closes 10 of 10.

### Transfer Q1 — VALID (Nov 28, 2026, cab, voice)
Question: In one breath: what is kept from the pretrained network, what is thrown away, and what is the only part that trains?
His answer (mechanical fixes noted: "we I'm doing" → "what I'm doing is"; punctuation only): "The transfer learning model you're describing is, for instance, that example of taking a model that learned how to identify a cat. What I'm doing is just cutting off the head at the end. The eyes, like you said, that could identify — you keep, and you freeze the weights, but you keep all the information that it gained to identify what it saw, and that's what it is, how it saw, how it sees the world — you keep all that. Then what you do is you take that last layer and you train it on an LSTM where your question changes, and it could be like two examples you gave: to study the last 10 seconds of this image, or of your drive, and tell me what the steering angle will be — or whatever binary question you may ask: is this true or false, is this right or left turn, is this up or down."
Grade: VALID. Kept = the seeing (frozen weights, all it learned about how the world looks); thrown away = the old answer head; trains = only the new LSTM ending on the new question. His binary-question extension is a correct generalisation (the head answers whatever new question it is given; this build's head answers steering, a number).

### Transfer Q2 — VALID (Nov 28, 2026, cab, voice)
Question: What is a "feature" in this build — what produces it, how many numbers is it here, and why is it 2,048 here when Fridman's account says ~3,000?
His answer (mechanical fixes noted: "this secret one" → "this second one"; "Friedman" → "Fridman"; punctuation only): "This idea of feature and what it is: it's what your backbone sees, and it's labelled — like, features is just the shapes, the objects, what's in this frame. And the backbone for ours is ResNet50, and when you use the ResNet50 version or model backbone, it has 2,048 lines able to describe the features that are in the frame. And there's reference of Lex Fridman saying 3,000-plus — he is just referencing a larger backbone, different than the ResNet50, and it would have over 3,000 lines per frame to describe the features on the features list. And there's a really good example given: if you have a spotter and it's describing the driving situation — turn left here, snow banks on the right, turn the lights on because it's getting dark, et cetera — his list that he does the spotting from is a list that has 2,048 lines on it, and if you were to get a different spotter that works for a different company, his list may have 3,000-plus lines on it."
Grade: VALID. Feature = the backbone's description of what it sees in the frame; produced by ResNet50 here at 2,048 numbers; the ~3,000 is a different, larger backbone's width — a fact about the backbone, not a quality score or a dial.

### Transfer Q3 — VALID (Nov 28, 2026, cab, voice)
Question: Why does the CNN stay frozen? What would stop being true about the build if its weights were allowed to train?
His answer (mechanical fixes noted: punctuation and light dictation garble only; his structure kept): "You want to keep the weights the same so that you have the comparable, and that constant is essential, because that was the whole purpose of doing this transfer learning in the first place. Basically that's why you only cut the last part — and the significance of having that constant weight as a comparable, because everything's been trained on learning how to see, is what you mentioned, the really cool term, the scale house rule. A small model cannot train a bigger one; the bigger model is the one trained to see. With all the weight changing, there's actually no learning going on, there's no comparable, and it would only warp, so to speak, what would be created, because you would have no benchmark — it'd be like absurd numbers."
Grade: VALID. The freeze is the constant that makes the three-way comparison a measurement: identical features in, so the gaps price the heads. Train the backbone and the benchmark itself moves (numbers stop meaning anything), and the small dataset would warp the borrowed seeing instead of teaching it — it stops being transfer learning.

### Transfer Q4 — VALID (Nov 29, 2026, cab, voice)
Question: What can a 10-frame sequence show that a single frame cannot? Name one driving situation where that difference should matter for steering.
His answer (mechanical fixes noted: "2048 frames per second" → "2,048 features per frame"; punctuation only): "One frame versus ten, and the LSTM application, is that the one frame can tell you there's a curve there; the ten-frame clip will tell you the whole story about getting to the curve, and how you got there, and what point you're on the curve. And this is good, for instance, if there's a situation where maybe there was an accident or an issue in the fog: the single frame will show approaching a curve, and there may be fog up ahead, and the sequence of ten frames will use the feature list of data — the 2,048 features per frame — to tell the story for each frame times ten, and we can see how maybe there are signs on the curve that can barely be seen indicating direction of the curve, see the steering, the hands starting to turn, the steering angle you mentioned before, the driver's reaction, how he's looking, and the position of the truck."
Grade: VALID. Single frame = the curve exists; sequence = the curve arriving (approach, position on it, corrections already underway). His situation (fog on a curve approach, signs emerging frame by frame, the driver's correction developing) is a genuine case where the temporal story changes the steering call.

### Transfer Q3 — consolidation (Nov 29, 2026, cab, voice)
After Q4, he restated the freeze in his own words unprompted: transfer learning is not relearning from the larger scale; "the smaller one cannot teach the larger one, it can only warp it"; the frozen weights are the benchmark the small LSTM's output is measured against — without the benchmark, "you kind of waste a whole lot of time." Noted the real-world examples are what make concepts land for him (standing teaching rule, confirmed again).

### Transfer Q5 — VALID (Nov 29, 2026, cab, voice)
Question: Why does this rep use 10-frame windows when the competition recipe used 50 — and what is lost by shortening the window?
His answer (mechanical fixes noted: "20 by 48 frame" → "the 2,048-feature list"; punctuation only; his illustrative arithmetic kept as he gave it, labelled "let's say" by him): "This gets back to my sliding scale, of course, to find detail — the idea of not using the 50 frames and instead using the 10 because of the sample size we had, I think he says 4,000: if you use a 50 you're going to be getting, you know, whatever that number is, let's say 80 samples; if you cut that down to 10 you're going to 5x that, so you get, let's say, 400. So you get more to work with, and you get more data, more opportunities to improve and to find out what happened. Now again, with this there are the trade-offs: if you have the 50-frame set up you're going to get more information, like we said just a second ago with the one frame to ten — you get more of a story in the 50 frames, whereas the 10 frames get less of a story, because there's less feature-list information in your 2,048-feature list, and because of that you just get the ends. So it's again like the idea: what do you actually want to do your run for?"
Grade: VALID. Reason = with ~4,000 frames, 50-frame windows leave too few near-independent sequences; 10 frames multiplies the usable sequences (his 80-vs-400 is the naive division, direction and mechanism right; the notebook's actual counts are 3,177 train / 782 validation windows). Lost = the longer story — the slow build-up outside the 1-second window. His coarse/fine dial framing (window length as a dial between context depth and sample count) is his own apt connection.

- **Transfer Q6 (the split; guard) — answered Nov 29, 01:45 (voice, driving). GRADE: VALID.** File's words: cut once, in time order, at ~80% (frame 3,200 of 4,000 kept); windows built separately each side, inside segments only; 3,177 train / 782 validation sequences; first 9 validation frames after a cut inside one recording dropped as a guard, so nothing validated sits within one sequence-length of a training frame. His words (caps as received): "OUT OF THE OVERALL NUMBER OF FRAMES, YOU HAVE TWO SETS YOUR TRAINING SET AND YOUR VALIDATION SET VALIDATION SET LATER IN THIS CASE IT WAS ABOUT 20[%] TO THE TRAINING... EACH OF THESE ARE SET INTO GROUPS OF 10... WHAT YOU HAVE AFTER THAT 10TH FRAME IS A CUT AND THAT CUT HAS A NINE FRAME GAP AND [IT] IS ESSENTIAL TO PREVENT A BLEED OVER FROM THE PREVIOUS FRAME... SO THAT THERE ARE NO DUPLICATES BECAUSE THAT LAST FRAME OF THE 10TH IS OBVIOUSLY GOING TO BE SIMILAR TO THE FIRST ONE OF THE NEXT SET SO THIS WAY YOU AVOID DUPLICATION." All three asked parts present: cut location/order, separate window building, guard purpose (bleed-over / near-duplicate prevention). His scale figures were dictation-garbled (the run's: 4,000 frames, cut 3,200) — ratio and mechanism right; fine detail not a deduction while driving. His closing curiosity answered in the grade note: the 9 is not tuned — guard = window − 1 (10-frame windows → 9); it IS a dial in his sense: smaller guard keeps more validation frames but weakens the separation guarantee proportionally; at 782 validation sequences the full guard costs nothing; and the guard scales with the window (50-frame windows → 49-frame guard by the same rule, tying back to Q5). He called the design "brilliant" — noted for the file as his reception of standard leakage hygiene, honestly framed.

- **Transfer Q7 (one view per batch; curriculum order) — answered Nov 29, 02:05 (voice, driving). GRADE: VALID.** File's words: views never mixed in a batch — batch-norm normalises by the batch's own statistics, so a mixed batch skews the statistics and makes gradients less reliable; the run's printout showed it first (mixed views: loss started 0.52; one view: 0.21 — more than twice as high); run order front → left → right = the lecture's own teaching order, a curriculum in the lecture's sequence. His words (caps as received): "DON'T MIX BATCHES. BECAUSE THE GRADIENT IS GOING TO ALTER IN A NEGATIVE WAY WILL BE SKEWED BLURRED DISTORTED AND GIVE THAT EXAMPLE WHEN THERE WAS A [MIXED] BATCH 5[%] AND [SINGLE] ONE IT WENT DOWN... REDUCED BY DOUBLE TO ABOUT 2[%] AND THE REASON THAT SHOWS THIS WAY, THE SEQUENCING IS BECAUSE WE'RE FOLLOWING [THE] STANDARD, THE CURRICULUM AS IT WAS TAUGHT BECAUSE THIS IS THE KIND OF MODEL WE'RE USING SO I THINK FOLLOW STANDARD AND THEN YOU DON'T WORRY ABOUT THAT DIAL TURNING THIS THEN OR WRONG OR DOING IT IN SOME NEW WAY JUST DO A KNOWN WAY." All three asked parts present: no mixing, skewed/unreliable gradients, order follows the lecture's curriculum. His figures were the loss values 0.52 → 0.21 dictated as percents — direction and more-than-double ratio right; fine detail not a deduction while driving. His extension banked: where a known standard exists, follow it — the standard removes a whole class of dial mistakes (his formulation, consistent with his follow-the-recipe discipline).

- **Transfer Q8 (the results table — which row is the honest score) — answered Nov 29, 16:07 (voice, driving, Tesla). GRADE: VALID.** Served Nov 29 ~02:18 and parked by him, re-served 15:58. The table's three rows are the run's stages (each halving: 1.0478→0.5239, 0.5443→0.2721, 0.5281→0.2641); the honest final score is the final fine-tune row's end number. He said up front he did not know the numbers well enough to make the pick, and answered the principle instead, in his own words: "when you record your data, when you get your results from a test or a sample or a run, you just be honest… sometimes you do a prediction, and then we verify it — we do the verify, reproduce and grade. This is the same thing: we're verifying and then reproducing and then we're grading, and we're grading with honesty. I think that's what it's about — to me, it's about honesty." (Dictation stumbles trimmed in filing, per his fix-small-slips rule.) Beulah's note: the principle IS the question's heart — he named VRG himself, unprompted, as the frame. The specific pick (final fine-tune row, 0.2641) is recorded here from the run's table; he did not make the pick from memory and said so honestly — which is itself the behaviour the question tests.

- **Transfer Q9 (checkpoint vs weights-only) — answered Nov 29, 16:14 (voice, driving, Tesla). GRADE: VALID.** His words (dictation stumbles trimmed in filing, per his rule): "If you want to continue the journey — continue that training from exactly the spot you ended, closed that session at — you want to have more information than just the weights. If you just have the weights, there's no memory of the previous training session, how you got there, and no information about the optimization, the knobs, whatever you did to get there, and what state you're in now — the learning state you're in now. So when you go from just the weights to having the checkpoint, what that gives you is a lot more information to continue the training from that exact point. So what you have to know is what you actually want to use it for. If you're just going to use it, like we did for transfer learning, then just the weights is good, because we're doing something different with the training. But if you want to continue to do more training and research on that specific model, then you keep the checkpoints, because you have the optimized information. Like the example you said — the truck: if you stop, pull over the truck for the night, in the log it's going to have all the details of what you did the day before; it's going to have the fuel gauge reading, if you filled it up or not at the end of the shift, and if you need DEF in there, etc., and also have what product you have on board." Beulah's note: complete — contents, the resume distinction, AND the use-decides rule, tied to his own transfer run (weights were enough there because the training that followed was different work). He extended the truck picture himself (fuel, DEF, product on board = the load state).

- **Transfer Q10 (the four silent assumptions; which breaks first off KITTI) — answered Nov 29, 16:23 (voice, driving, Tesla). GRADE: VALID — TRANSFER SET Q1–Q10 NOW COMPLETE, ALL VALID.** His words (dictation stumbles trimmed in filing, per his rule): he named all four classes himself — (1) the window and its timing: "the sample of 10 frames, what the timing of those frames was"; (2) the conditions: "time of day, where it was in the world"; (3) the camera: "a quiet assumption… it's baked in, you can't get any more out of it, you can't study anything else except for what's there" (he reached for the cooked-vs-raw point himself); (4) the world it trained on: "what it was based on, what it saw, what its world was." His framing of the whole idea: "these are all assumptions, they're silent ones — wow, this is so obvious when you think of it, but until you think about it or have a problem, you don't even think that this is a problem." On which breaks first he declined a single pick — "it depends on the situation" — and worked three cases off the driver picture: day-trained driver put on nights (can't see — visibility breaks), automatic driver given a standard ("that thing ain't moving, he's going to grind the gears"), same driver in a different yard (stumped until he learns the route). Beulah's note: the naming is complete and the cases are sound general reasoning — in a new world, whichever assumption the new world violates worst is the one that bites. The set's specific key, recorded here: for THIS model the fixed 10-frame window breaks first, because it is structural — the model cannot take a different window at all, and a different camera rate silently changes how much time 10 frames span, so its picture of motion is wrong before any other assumption is even tested.

- **Two-ways localization (the Nov 15 line in the real-data localization README) — answered Nov 29, 16:40 (voice, driving, Tesla). GRADE: VALID — five named items now 1 of 5 closed.** His answer, in substance (long voice answer; key lines verbatim, dictation stumbles trimmed per his rule): the layer existed because "we hadn't had it." Way one (v5, known-site): "you taught me that one of the ways to do it is to measure physically in the yard at Frobi, and we both accepted the idea that I would do it with measuring tape, by foot — we started out with the chord and then we ended up going the triangulation method, with the one corner of electrical box and that one corner in the asphalt at the end there." Purpose: "to help create a real-world multi-measurement to add to the overall picture of the yard, of the scale of the yard, and to give it a chance to increase the accuracy — but there's actually no promise, especially because all we did was one little area; you have to expand it possibly from there." The honesty line, his words: "what we're claiming is we're not claiming to be professional — but that's not the point; the point is to get an increase, to have the potential for increase of accuracy, because I did have access to it… it all comes down to how much effort you're willing to make, and understanding the limitations of the equipment that you're using." Way two (v3, recorded-data): "we're recording on someone else's data that has nothing to do with ours, but we're able to apply it — we're relying on their sensors, and if they're cheap, you kind of get an idea what the result will be, it's not going to be great either." His extension: in the recorded-data way your ceiling is set by the recording/base you choose — "you want to pick one that has a lot of training, almost like what Lex Fridman was saying: when you have that model that trained to identify a cat, it had so much depth to it that when you did transfer learning on it you were able to have a good view of the world" (Beulah's precision note, given in the reply: v3's estimator runs on their recorded sensor stream rather than training on weights — same shape of point: the ceiling is chosen before you start). HIS FORWARD ITEMS, banked: (a) expand the v5 survey — other building corner's chord, the grass island's own dimensions/chords, chord-to-chord ties from the original arc — as the path toward the 1 m goal; (b) AN OPEN FINDING in his words: in the straighten-out-before-back-in image, the truck sat "a little too close to the island — it didn't hit it, but for scale it was off… to my mind what that meant was the island, the grass, was just too big; why, I don't really know — we have to figure that out." Filed as an open map-scale question at the island, unresolved.
  - Addendum (Nov 29, 17:26, same drive): his synthesis, unprompted, in his own words — "with that physical measurement, the localization ground truth, we did improve, but one spot, not overall the whole version — whereas version five overall was better… when you combined in total." He named the knob-grade vs configuration-grade distinction himself and drew the correct conclusion: "that's why I wanted to measure more" — explicitly NOT dice-tuning ("I'm not trying to fine tune the dice… I like the idea that we're just making this the next level"). Filed as supporting evidence under the closed two-ways item.

---

## Fields2Cover Q1 — VALID (Dec 1, 2026, cab, voice, drive night)

Question: In your own words — what is Fields2Cover for? What problem does it solve, what did you feed it, and what does it hand back?

His answer (verbatim, mechanical fixes noted: "fields to cover" → "Fields2Cover"; duplicated words removed — "the the" → "the", "so so" → "so", "to to" → "to", "at at" → "at"; mid-sentence "You" → "you"; "B RG" → "VRG" (dictation split of the acronym); punctuation only — no sentence reworded): "Okay, the Fields2Cover is an open source pretty much search planner, type of search planner that lets that will help you determine the coverage for as if you're mowing a lawn or as if you're plowing a field. And what you put in are three things you put in the shape of the field. You put in the width of your tractor, of your machine, whatever you're doing, and your turning radius. The max one you can allow. And then it gave us back over 8,000 waypoints and including the turns for a path or a route, a route for this particular setup. And when we did it we had a checker that had a radius of five and it was to just make a negative test so we could have our checker fail when it did it did the two point four meter turn but in reality it's in theory sorry in theory according to the Fields2Cover it had like a three meter radius and it in their example but it was just for us to just at that point of the game we were doing checks and you know building up our VRG verify reproduce and grade model and like I said there's also my passion projects I think I like doing is I think that there's a possible industry in unmanned vehicles at farms."

Grade: VALID. Purpose, the three inputs (field shape, machine width, turning radius — the max allowed), the route output (8,000+ waypoints including the turns), and the negative-control idea (a checker set so the run must fail, proving the checker can say no) all correct in his own words. He also placed it himself: a checks exercise inside building the VRG model, and tied it unprompted to his farm-autonomy interest (unmanned vehicles on farms).

Detail logged for post-drive review (not corrected to him while driving, per cab protocol): his radii as spoken (2.4 m turn / ~3 m in the Fields2Cover example) vs the run record — v8 clean run worst radius 2.00 m, which passed; the 5 m case was the failing negative control. The mechanism he described is right; the two spoken numbers are flagged here for a quiet check with him when he's off the road.

Filing note: this entry closes the "Fields2Cover — explain-back still owed" placeholder in §4 above (the v8 run it names: 8,341 points, 1,162.8 m, worst radius 2.00 m).

## Fields2Cover Q2 — VALID (Dec 1, 2026, cab, voice, drive night)

Question: What was the checker actually checking on that route, and why did we want the five metre case to fail instead of pass?

His answer (verbatim, mechanical fixes noted: duplicated words removed — "I I" → "I" (twice), "we we we" → "we", "the the" → "the"; mid-sentence "With" → "with"; punctuation only — no sentence reworded): "Yeah, this is a really good question, a really good example. I you really taught me this. I'm glad we're doing this review because I forgot why we did it. But we wanted to test the checker to do to create a negative test so that we could show that the checker worked instead of just assuming it would work. And then all of a sudden we put it in the wild on something for real air quotes that we actually wanted to test on and it would have totally failed we wondered what's wrong here. It didn't actually do its job. So this is actually a good way for us to before we did our VRG to do a VRG so what we did was we took we knew that there was a known radius that of three meters and that we chose the five so that we could have the model tell us have us come back to us with a negative that it failed and then it came back with the 2.4 something meters and sorry it was actually a great success and now it was funny is because it's not a negative I thought someone was wrong and the more I'm learning about what we're doing with autonomous driving that sometimes these negatives are good and sometimes positives are not good so it's learning which is which and this is a great example for me to learn that this negative was good because we proved our checker work going forward."

Grade: VALID. The concept is fully his: a negative control proves the checker can say no before you trust it on real work — his words, "we did a VRG on the checker before the VRG." He also carried the failure mode the control protects against: a checker never proven to fail gets trusted in the wild, fails there instead, and the first suspicion lands on the wrong thing ("we wondered what's wrong here — it didn't actually do its job"). His formulation banked: "sometimes these negatives are good and sometimes positives are not good — it's learning which is which."

Detail logged for post-drive review (not corrected to him while driving, per cab protocol): same radii detail as Q1 — his spoken numbers (known radius 3 m; the run came back 2.4-something m) vs the run record: v8 worst radius 2.00 m, which passed; the 5 m case was the failing negative control. The mechanism he described is right; the spoken numbers stay flagged for a quiet check with him when he's off the road.

### Addendum to Fields2Cover Q2 (Dec 1, 2026, cab, voice — seconds after his Q2 answer)

His coda, verbatim (no mechanical slips needed fixing): "And then even if it came back failed, well then all we do is fine tune and fix it. So it still would have been a success as long as we caught it and we're honest about it."

Grade note: coda accepted as part of Q2 — a caught, honestly recorded failure counts as a successful test; the VRG stance in his words.

### Addendum 2 to Fields2Cover Q2 (Dec 1, 2026, cab, voice — still on Q2's thread, minutes later)

His statement of the general principle, verbatim (mechanical fixes noted: duplicated dictation words removed — "that we that we" → "that we", "that it's that it's" → "that it's"; punctuation only — no sentence reworded): "Another thing this just shows like when we get data or someone else's test someone else's work that we prove it we prove that it's it does what it says ourselves and not trust so this gets back to the VRG the verify reproduce grade we took something out there that someone else had produced and did our own check on it that's what we do."

Note: his statement of VRG's scope — it applies to other people's work and claims, not only our own builds: take what someone else produced, verify it does what it says ourselves, reproduce, grade; borrowed certainty is never trusted as-is. The Fields2Cover checker exercise is his example: a library someone else wrote, run and checked by us before its output meant anything.

### FROBI Localization explain-back — VALID (Dec 1, 2026, cab, voice, drive night)

Fields2Cover Q3 was served (what did the v8 run actually prove, and what did it not prove?). Answering it, Narsiesse corrected the frame himself — the ground-truth story he was reaching for is FROBI localization, not Fields2Cover — and gave the localization explain-back instead. Filed under its own heading; Fields2Cover Q3 remains OPEN (see grade note).

His answer (verbatim, mechanical fixes noted: dictation "Froebe" / "Frobie" → "FROBI" (transcription fix, per his rule); duplicated words removed — "the the the the" → "the", "some some" → "some", "we we" → "we", "straight straight" → "straight"; punctuation only — no sentence reworded; his mid-answer self-correction "not the opposite corner sorry the parallel corner" kept as spoken): "Uh if I recall this was with FROBI not this one. Uh if I'm correct uh that's when we did um when I was wanting to go over localization because we had not done any localization for FROBI yard or anything and I wanted us to become more legitimate so to speak or get build integrate more of the stack into our work. And this localization was our ground truth where I went out and I measured the chord and I did a triangulation with the electric panel and that corner the asphalt corner and we were able to create ground truth for a certain area on the map and we did some improvements and we also did not do some we end up having some failures on it and we were able to compare that to five version five was actually better overall and it also taught us that localization was is a success but you have to sometimes do more and that's like part of what surveying is and another part of the surveying is like we did a a poor man's survey job with my measuring tapes and my gut about doing the triangulation method we applied all the survey techniques on a budget and we still came back with pretty good results for our corner it doesn't matter of expanding that to like we said the island and to the opposite corner not the opposite corner sorry the parallel corner to it on the other end of the building at pillars and yeah and also possible other points but the idea was we learned a lot and we learned that the ground truth was worth it but that because we on a small scale we had a limit and we declared that and we also said that this is until that point we could not say anything with accuracy accuracy was a comparison and we measured it with the ground truth comparison even on a small scale but we could not say that you know the material the measuring devices were professional and we weren't trying to that was not the point of this the point is we took an idea we followed it through and we proved ground truth not just in theory but in real life and it inspired me to want to do more you know with the island like we talked about and the other corner of the building pretty much straight off from that point."

Grade: LOCALIZATION explain-back — VALID in substance. Tape ground truth built by hand: chord measured, triangulation with named ties (the electric panel and the asphalt corner), ground truth created for an area of the map. The comparison landed where the record puts it: version five was actually better overall (record: v5 worst 1.42 m; the v8 tape build 1.96 m). The limits are declared in his own words, not added after: small scale, a "poor man's survey job" — measuring tapes, not professional instruments — and accuracy stated as what it is, a comparison against ground truth, not an absolute claim ("we could not say anything with accuracy; accuracy was a comparison"). Future anchors named by him: the grass island and the far (parallel) building corner — the V9 plan, in his words.

Fields2Cover Q3 status: OPEN. He redirected himself mid-answer and said so on the record ("this was with FROBI not this one"); no grade is taken against Fields2Cover Q3. The question stays on the board to be served again.

## Fields2Cover Q3 — VALID (Dec 1, 2026, cab, voice, drive night)

**Question as served:** What did the v8 run actually prove, and where does its claim stop — what did it not prove?

**His answer (verbatim; mechanical fixes noted, no sentence reworded):**

"Okay, the over 8000 waypoints and the turns at the end of each row over the 1000 plus meters of track and the radius you said they're 2.4 something meters you know don't get hung up on that it's a ballpark it's close enough that proved it could find a route within the given field mock-up and our checker gave it the five meter radius that limit and it failed that so it didn't prove that but that was the point in a way like it beat it so we gave it an exaggerated check that it was going to fail to begin with and like we said before that proved the checker was accurate because it showed there's a fail but this time the fail you know okay it accomplished our task but we actually learned that it actually even beat the field to cover three meter radius turn which I think was pretty damn good"

*Mechanical fixes: duplicated dictation words removed ("with with with the" → "within the"); dictation "churn" → "turn" (transcription fix); punctuation only. His spoken phrasing kept as spoken.*

**Grade: Q3 VALID** — claim scope stated correctly in his own words: the run proved a route could be found inside the given field mock-up and that the checker is accurate (the exaggerated 5 m check failed by design); it did not prove the route satisfies a 5 m turning limit. He flagged his own radius figure as a ballpark unprompted ("don't get hung up on that").

*Radii detail logged for post-drive review (not corrected while driving, per cab protocol): record shows v8 worst radius 2.00 m, which passed its bar; the 5 m case was the separate failing negative control.*

**Fields2Cover set status: Q1 VALID · Q2 VALID · Q3 VALID.**

## Fields2Cover Q4 — VALID (Dec 1, 2026, cab, voice, drive night)

**Question as served:** Before a real machine ever drove that route, what would you want checked next, and why?

**His answer (verbatim; mechanical fixes noted, no sentence reworded):**

"I think for me I'd want to check I don't I want a ground truth check what I would look for are the unknown obstacles that you know because I drive my route you know a lot that's how we came up with the FROBI idea and the CMP idea and platooning blah blah blah also based on the company but just with what I do and what I saw they do I saw an application and what I would want to do is a field test a field visit so that I could visually see if there were any big rocks because really in fields a lot of times when I drive by them depending on the time of year I'll see a massive pile of rocks that have been put aside and those have obviously been found in the field that has been moved over so that the plow or the machine won't get damaged by running over them or driving over them or plowing over them etc etc etc and also possible stumps possible trees possible other ditches that are unknown look for hazards look for hazards and also to verify that the dimensions we gave are accurate but in my mind when we gave that measurement unless we did it off site I would always be doing or have someone do a ground visit because to me that's basic thing that that you have to do even like Waymo's getting back to you now at at that one airport they know they have a weakness in their night driving and snow conditions because I saw it but they want to improve it and they found that they had a high error rate of that so they want to reduce it and like you said give them lots of reps give that vehicle a lot of reps and you're going to get better data hopefully in your geofence area"

*Mechanical fixes: dictation "Frobie" → "FROBI" and a company name redacted for publication; duplicated word removed ("the the plow" → "the plow"); punctuation only. His repeated "look for hazards look for hazards" kept as spoken — emphasis, not a slip.*

**Grade: Q4 VALID** — his next check is a ground-truth field visit: the unknown obstacles the map can't know (big rocks, stumps, trees, ditches), hazards generally, and verification that the dimensions fed to the planner are accurate. Grounded in his route-driving experience, which he names as the origin of the FROBI/CMP ideas: the planner's route is only as true as the ground it was drawn from, so a person walks the ground before a machine drives it.

**Fields2Cover set status: Q1 VALID · Q2 VALID · Q3 VALID · Q4 VALID — set closed.**

## Wiser Run 2 Q2 — VALID (Dec 1, 2026, cab, voice, drive night)

**Question as served:** On the entry leg, the planner found a cheaper path straight across the apron, but we kept the road route. Why?

*Order note: he answered Q2 ahead of Q1 — order noted, no penalty.*

**His answer (verbatim; mechanical fixes noted, no sentence reworded):**

"Nothing here to start. We didn't put any penalties in this and I think that find that shortcut it's because it went over like trailers and that we need to put penalties in there for the trailers uh because that path was actually covered by trees on your you know on the overview on the satellite image but I told remember seeing a bunch of trailers there just for that turn so I think there needs to be a lot of penalties put in there that maybe we didn't think of on another uh A-star or whatever we do hybrid A-star whatever it is that will show penalties even though and those are like like like 100% like like it was like the grass 100% like we not we do not hit anything"

*Mechanical fixes: duplicated dictation words removed ("like like like" reduced where purely stuttered); punctuation only. No sentence reworded.*

**Grade: Q2 VALID** — his diagnosis: the apron shortcut exists because the model's cost map carried no penalties; the planner crossed ground that in reality holds parked trailers (hidden under trees in the satellite view; he knows from being on the ground). His prescription: hard penalties — 100%, do-not-hit — on the trailer ground in any rebuild (A* or hybrid A*).

**Run 3 build input (recorded from this answer):** trailer rows as blocked/hard-cost cells, sourced from his ground knowledge, not the satellite image.

**Term-marrying note:** his "penalties, 100%, do not hit" = hard constraint / blocked cells in the cost map — distinct from FROBI's soft grass penalty, which prices a surface instead of forbidding it.

---

## The driver is the whole stack — his formulation (Dec 1, 2026, cab)

"Yeah, I never thought it's really interesting. It's going to sound obvious, but lap your guts out. And it's okay if you do. So don't just give in to my idea. Basically, I think why I'm kind of getting a lot of this autonomous driving I thought of something we talked about the other day about the stack and where MPE fits in the the predictor stage and then before that's LiDAR and the cameras visual so that a prediction can be made and after that there's the tracker like you mentioned and okay predictor then then comes the planner and then the control you know and then you kind of gave me the scenarios about that okay like you know what they actually were like for instance the the control is driving you know and and the planning is the path right? and and the prediction is okay yeah you're going to go this way based on those tracking points your kind of waypoints and then maybe the P's wrong with the with the MP being prediction but just the idea I know there's a P there but anyways my idea is this as a truck driver I am doing all those things okay I know it's obvious but I just thought of that and it's so simple you know when I drive I may not have lidar but I have the visual and my periphery helps me have the side view that's one of the things I did my my medical the lady tested my peripheral and her her idea was the reason that we do that is to make sure you can see out of the side of the cab in case something happens right That was one of the reasons probably the main reason and then okay you know the the idea of being the the motion planner you know localization I guess probably a better term of it where I'm at okay in my space and then I guess it's not localization because it's plan engineering but machine planning I mean sorry motion planning I'm getting kind of fused here so I might make some mistakes but I got the gist what I'm saying but you know I did my own my own motion planning with my mind and what I see my senses and I also do the tracking and predictions and then I do planning and then I do control right with the pedals the steering the knobs so it's like I know that's what all that the the autonomous drive is but I got it because I drive and that may be helping me connect with a lot of the stuff okay sure I mess up on some of the details about what the actual terms are in the industry or the field and the appreciation for the values you know ADE is this okay Falls this males this pedestrian this you know all the things some of the numbers we get you know But yeah, the idea is this, is that I am like the self, auto self driving, I know it sounds stupid, but but I get that."

*Mechanical fixes: none needed beyond punctuation as supplied; wording kept exactly as given, no sentence reworded.*

**Note:** his own synthesis — the human driver runs the whole AV stack himself: perception (eyes and cameras-equivalent vision, including peripheral vision — the side view tested at his Nov 30 licence medical), localization (knowing where he is in his space), tracking, prediction, planning, and control (pedals, steering, knobs). This, in his account, is WHY the autonomous-driving material connects for him: he already does every stage of it, by mind and senses, every shift. Recorded also his standing instruction embedded in the same message: "don't just give in to my idea" — he wants pushback, not agreement, when he floats a formulation.

---

### Addendum to Wiser Run 2 Q2 (Dec 1, 2026, cab, voice — ground truth correcting the Run 2 model)

**His words (verbatim; mechanical fixes noted, no sentence reworded):**

"Okay, now I know a better part of what's going on here. There were there's always been a lot of trailers um shipping containers etc from about 20 meters in when you first enter the gate all the way to where you make that turn at about like we said about 120 meters so the diagonal is impossible so that's what we didn't that's what I didn't that's why this happened that maybe the trailers only got acknowledged were the ones at the end But if you look at go look back at the aerial photos that you did the satellite I'm pretty sure you'll see trailers there and You made it maybe I didn't say it you didn't think to look that but there's trailers there So I may have to go there next time I tomorrow night I'll give you a bit of a ballpark of the what's there so you can know but that diagonal the only way that's possible is if that truck has the ability to fly"

*Mechanical fixes: duplicated dictation words removed ("the the what's there" → "the what's there"; "has the has ability" → "has the ability"); his mid-sentence self-corrections ("that's what we didn't that's what I didn't") kept as spoken; punctuation only. No sentence reworded.*

**Addendum note — GROUND TRUTH, supersedes the model's open ground:** a trailer/shipping-container row lines the entry stretch from ~20 m inside the gate all the way to the turn at ~120 m. The Run 2 model blocked only the docked row and the east-side stored trailers; the entry-side row was never drawn, so the A* diagonal crossed ground that is occupied in reality. His line banked: "that diagonal — the only way that's possible is if that truck has the ability to fly."

**Run 3 build input:** entry-side trailer/container row as hard-blocked cells; his ballpark survey of what's there promised for tomorrow night's shift (Dec 2).

**Grade effect:** Q2's grade strengthens — the shortcut was not only unpriced penalties; the obstacles were missing from the map entirely.

---

## His pushback stance — the driver and the stack (Dec 1, 2026, cab)

"Yes, I another thought kind of little bit of punchy tonight and again I'm not being defensive I saw this thing like there's this idea that you know I'm a truck driver wanting to become a machine sorry a motion planning engineer and say I say that idea that I've able to boil down the stack as a driver because I am the stack some might appreciate that some might not some might think I'm arrogant to say that I I get it and they may want to you know look down upon me or challenge me because that and make me show me fail that I can't say all the technical terms you know localization you know give the stats give the the accuracy reports but here's one thing I have for for another pushback is that um this doesn't have to be said about how short a time I learned this with your help obviously and and a little bit perplexity but you 99% of the time over over perplexity that is is that I learned a lot motion plan engineering and I'd like to challenge anyone that thinks I'm arrogant or wants to look down upon me for attempting to do what I'm doing I want them to come and be a driver like I do a DZ commercial driver for one month to two months and let's see if they're able to improve if they're able to apply the stack as a driver successfully and with skill and with a great driving record and a great fuel delivery record with a low incident rate of mixes and spills and a high safety record and high driving standard and a good relationship with customers. So yeah it's like the more I get this I don't want to sound like unappreciative or just cheeky but yeah you know I have a lot of pushback but I don't want to get too cheeky because then you know that's the reason why they don't want you around because they don't want they want someone to be a yes man possibly but if they do I'm obviously not that guy"

*Mechanical fixes: none needed — punctuation only. No sentence reworded.*

**Note — his anticipated-critique stance for the portfolio/interview:** the stack claim ("I am the stack") is evidence-led, not bravado — it rests on the work itself. His counter-challenge (come drive DZ fuel for a month or two and match the safety record, the low mix/spill incident rate, the driving standard, the customer relationships) is his private fire, not a line for the page. And he self-calibrates at the end, in his own words: pushback yes, cheek no — and he is not a yes-man.

---

### Wiser Run 3 diagnosis — his, confirmed from the Run 2 code (Dec 1, 2026, cab)

- He identified the row of four trailers visible in the Feb 2022 Esri Wayback still (row by the plant / SE yard) and restated the geometry verdict: a dogleg is possible, a straight hypotenuse is not — the diagonal is blocked by standing trailers.
- He asked which planner found the shorter route: the dot (point) planner or the footprint/combo planner. CONFIRMED from wiser-run2.py: the A* is an 8-connected grid search over single cells — a point with no vehicle shape; its cost is distance only (10/14) plus grade. The trailer sweep (the combo check) was run only on his preset lines, never on the searched path.
- The footprint evolution he recalled (circle → rectangle face → tractor-trailer combination) is the FROBI planner line; at Wiser it only ever checked, never searched.
- Run 3 inputs now stand at: (1) entry-side + standing trailer rows as hard-blocked cells from his ground truth; (2) the search itself must be footprint/combo-aware, or at minimum the searched path must pass the combo sweep before it may be called a route; (3) his ballpark survey of the entry stretch (promised Dec 2 shift) sizes the blocked row.

---

### Wiser Run 2 Q1 (the four legs) — VALID (Dec 1, 2026, cab, voice)

He framed each leg as a waypoint group with a beginning and an end:

- **Leg 1:** enter the gate, come in, go to the first turn, up to just before the backup — stop for the backup. (= model entry, GATE_IN → STOP.)
- **Leg 2:** the backup all the way into the bay. (= back-in, STOP → docked at the empty bay.)
- **Leg 3 (his grouping):** from the bay forward and up the hill to the gate, waiting at the pressure gate. (He merges the model's pull-out + exit-to-gate into one continuous forward leg — matches how the Run 2 code itself concatenates pull-out+exit into a single swept segment; the model's split at the stop point is a bookkeeping split, not a stop he makes.)
- **Leg 4 (his, extends past the model):** out the gate, left between the building (on his left) and the employee parking lot (on his right), along what they call the yard road, to the stop sign — "that's your end target for this Wiser cell" — then when safe, signal and turn right and proceed on his run to the next delivery.

**Run 3 / model note:** the model's exit leg ends at the pad gate (GATE_OUT pin); his ground truth says the real leg, and the cell's end target, is the stop sign where the yard road meets the street. The model frame ends early — a frame limit, recorded.

---

## Wiser Run 2 Q3 (the three sweep bugs) — VALID (Dec 1, 2026, cab, voice)

The technique was the trailer sweep. Three bugs:

- **Bug 1 — facing west at the start.** At the start, no matter what happened, the truck/trailer was facing west. He tied it to the Sebastian Lague A* work: the direction you start matters — a truck can't go sideways; pointing north it can't just go east, it has to be pointing the way it travels.
- **Bug 2 — the impossible angle.** The sweep reported ~170 (record: 174.6) — the trailer teleported; in his words, it "went over the tractor."
- **Bug 3 — staircase turns.** The grid line's staircase turns put the trailer at about a 70 degree angle. He tied it to the basic A* examples whose turns looked unnatural against the real world, and to the follower work (tracking error) used to improve the turn.

What caught them, in his framing: the sweep is a pre-trip inspection for the planner/model — a way to see what we expect to happen before judging the route — "another version of our VRG — Verify, Reproduce, Grade — going forward, this type of stuff is what we have to do."

Set status with Q3 valid: Wiser Run 2 stands Q1 VALID, Q2 VALID (+ ground-truth addendum), Q3 VALID. Q4 (claim scope / what's still owed) remains, to be served with the corrected owed-list: pins, Dec 2 ballpark survey, bay-centre spacing, east lane width, the 16 ft sense, Run 3 slot + combo-sweep items.

## Wiser segmentation — his correction: stages are cut at gates and stops (Dec 1, 2026)

(Cab, voice — filed Dec 1, 2026.)

Answering Q4, he pushed back on the four-leg framing: there is a fifth segment, because the route is cut by its stops at gates. His staging:

1. Arrive and STOP at the entry gate — a stage of its own, before entry.
2. Gate → the stop before the backup.
3. The backup into the bay.
4. Bay → forward to the exit gate and STOP at the pressure point — in his words, that gate "is an actual point because if that gate's not open you're not going to the next stage."
5. Gate → out to the stop sign.

Reconciliation given to him: the model's four legs are MOTION segments (split where direction reverses / where the sweep joins); his five are MISSION stages (split where the world can hold the run — a gate is a precondition, proceed/wait/stop, the behaviour layer). Both describe the same drive on different axes; his staging is the mission-level description, and it exposes a second model frame limit: the model starts AT the entry gate, so his stage 1 (street → gate stop) is outside the model frame entirely, same as the stop-sign end.

**Run 3 input:** Run 3's write-up carries his five mission stages over the four motion legs.

Note (Dec 2, 2026): he asked to be reminded — behaviour trees to be added to the Wiser work (gate decisions: proceed / wait / stop). Filed on the open board.

## Wiser Run 2 Q4 (claim scope / what's owed) — VALID (Dec 2, 2026, cab, voice)

**What Run 2 proved, his framing:** the planner found a shorter route — a theoretical one, accurate based on the information that was given at the time, and fair, because he had not given all the information that would be needed. The result was correct relative to its inputs.

**Honest note from him:** the diagonal / A* comparison was effectively NEW to him tonight — he does not remember going over it; if it was covered before, it was a blur. So Q2 and Q4 tonight were a first real pass, not a recall. Recorded as he stated it.

**What's owed, his ruling:** "we actually don't really owe anything" — the checkpoints stand as agreed. BUT he will add measurements anyway, out of honesty: he could just claim he was wrong about the trailers, but he knows they are there, so he will measure the trailer row (more than the four in the still). Those measurements are due by his own choice, not by debt.

**CORRECTION to Beulah's Q4 owed-list (his, accepted):** the gate measurements and the bay measurement were ALREADY DONE — given Nov 20, 2026: entry 30 ft, exit 27 ft 6 in, bay 16 ft. Beulah's owed-list wrongly carried them as not done — the same Nov 17 stale line she owned earlier in the night. Corrected owed list: bay-centre spacing, east lane width, the sense of the 16 ft (door width vs clear area), his entry-stretch trailer-row measurement (Dec 2 shift ballpark, now a measurement by his choice), and his corrected pins still unrun.

**Survey point (his):** go the FREE route first and see what it says; if the public map carries numbers, they are probably more accurate than what most people get. Record note: nothing has been paid for any survey service — tonight was research only; the paid OnLand route was documented and declined by him.

**His closing formulation, banked verbatim:** the industry buys ground truth with equipment and sensors; "we did basically create a ground truth without that equipment... it's going to be a lot more leg work so the payment is in time."

**Set status:** Wiser Run 2 explain-back set now CLOSED — Q1, Q2 (+ addendum), Q3, Q4 all VALID.

---

## Dec 1 Set — Q1: The Repo and the Two Key Halves — VALID (Dec 2, 2026, ~20:04 EST, voice, on shift)

His words (voice transcript; punctuation added, wording unchanged):

"Okay, the repo, what it's safe to show, what it's not safe to show and why. Okay, with the repo I think you gave a really good example, but it is a file that has a memory — you can edit it, you can delete, you can change and modify, it's almost like it's alive, it keeps growing if you want or it doesn't do anything if you want, so it's very dynamic and static, whatever you want it to be at that moment. And what you and I established was a way — find a way for you, AI, to be able to add to content on my GitHub page, and what we came up with, or what is a common practice, is using the deploy key. And there's two parts of it: the public part that you're talking about, that everyone gets to see, are the files, and that is comparable to a real world, like a lock, padlock and everything — can be seen with the padlock. So say you see the padlock, and with that you and I can have a relationship where you can access the GitHub and add to it or remove to it, edit it, without a password — that's the key, you can do — I've invited you to do something without a password. Now what makes this possible for no one else, just you and I, is the second part, the hidden key, the private key, and that — what we're going to get to — is applied to the padlock. It's a public — the actual deploy key, the second half of it is the part that's private, no one ever sees that. And within our example there are over 50 files that are private, and those ones you mentioned are dealing with the BIB and the project and the CV and a few other files, and those will become public — and those, let's say in your example, it's usually nice, those are the product that stays off the trailer until I'm ready to load them on the trailer and deliver them, and that's what — a good example — deliver them to the truck and you make it public. Okay, so that is very important because if you don't keep this private, anyone can access it and either, you know, steal it or delete it or, you know, put malware into it and do, you know, nefarious things."

Grade: VALID. Core all present and correct: repo as a living folder with a memory; deploy key = passwordless access for Beulah only; public half = the padlock, seen by anyone; private half never seen by anyone; the why stated in his own consequence terms (access → steal / delete / malware). Desk note (NOT raised on the road, per cab protocol): he folds the 53 held-out files into the same "private" bucket as the private key — adjacent but distinct: the key is never shown, ever; the held files are cargo not yet loaded, some loaded later on his ruling. Re-check the distinction at the desk, not while driving.

---

## Dec 1 Set — Q2: Lane 1's FAIL — PARTIAL (Dec 2, 2026, ~20:14 EST, voice, on shift)

His words (voice transcript, lightly punctuated):

"Question two about why did Lane 1 fail — this one I have to say we have to talk about later, you have to teach me why we did this, I kind of lost now. When I kind of hear the results it seems like we're off track, but I think you teach me why we did it, okay. So the Lane 1 failed because the data that it was based on was for animals, deer, and the gates that we were asking it to look into — to notice, were testing it for — were vehicles, pedestrians, sorry, cars, vehicles and trucks. Cars: it failed by almost 30 times, a really crazy number. Pedestrian: there were some air-quotes life in there, there was some activity in there, but not much. And then trucks was zero. And then for animals there was obvious there was some recognition. And then because this Lane 1 was a fail, and so it made us — so the gate did not open and this transfer learning model was able to stay frozen, and maybe that's a point, but anyways yeah. Oh, and also this all was tested on a frozen model, and then yeah. So I think we're going to use this going forward, because I'm sure I know some other stuff with the Lane 1, but I have to admit now, because we've been pumping stuff out, I don't understand all the reasons — you have to help me understand that a little bit better."

Grade: PARTIAL — not banked as valid, on his own correct diagnosis. What he has: the cause (the teacher was trained on camera-trap animals — deer — and was asked to find cars/trucks/pedestrians), cars missed by a lot, trucks zero, pedestrian alive, fail → gate stayed shut. What goes to the DESK teach-back (not corrected on the road):
1. WHY Lane 1 existed at all: a cheap-labelling test — borrow the camera-trap teacher to auto-label LiDAR frames for free instead of hand-labelling thousands; the FAIL was the finding, and it designed Lane 1B.
2. What stayed frozen: the TEST SET was never touched — not "the model stayed frozen." The gate that stayed shut was the test gate.
3. The car miss is ~10× (0.0311 vs the 0.30 bar), not ~30×.
4. Pedestrian did not just show "some life" — it HELD its bar (0.1424 vs 0.10). He undersold his own result.
5. Animals were the teacher's origin, not a graded class in this test.
Teach-back owed at the desk (his ask, Dec 2): "help me understand that a little bit better." Fits the Dec 1 ruling — explain-back depth is built in the post-send waiting window, or sooner in the fluid mix if he calls it.

**Q1 follow-up — his note (Dec 2, 20:19 EST):** He confirms Q1 is done, and names a residual gap himself: at setup time he thought the private key was safe "because it was in my GitHub account and I had set it up." Correction for the desk teach-back: GitHub holds only the PUBLIC half (registered as the deploy key, fingerprint SHA256:c0zhPNJi…). The PRIVATE half never went to GitHub — it lives only on Beulah's machine (~/.ssh/id_ed25519). Desk item: show him the two halves' homes — the GitHub Deploy keys page (public + fingerprint) and the private file's location/fingerprint on Beulah's side, contents never shown. On the teach-back list with the Lane 1 why-session.

**Q2 addendum — his framing + correction (Dec 2, 20:27 EST, voice):** He connected Lane 1 to Fields2Cover: "we did it in a way to fail on purpose... failure was on purpose and it's good because we set it up — almost like the Fields2Cover scenario." Correction delivered same turn (a framing point, not a fine detail — it touches the record's honesty): the family resemblance is real (in both, a failure is valuable and unhidden), but the mechanisms differ. Fields2Cover's 5 m case = a true negative control, built TO fail so the checker proves it can catch failure. Lane 1 = an honest test: bar registered in advance (Car ≥0.30, Ped ≥0.10), outcome unknown, failure ALLOWED and recorded — and the failure then designed Lane 1B. "Fail on purpose" would rewrite history; the accurate line: Lane 1 was built so failure could speak. Two instruments: one tests the checker, the other measures the world. Added to the Lane 1 teach-back list as item 6.

**Q2 addendum 2 — the tuning frame (Dec 2, 20:50 EST, his words):** "Failure could speak" taken up as his own. Lane 1 reframed by him as TUNING: the bar is a dial setting, the outcome unknown, the reading tells you which way the dial turns next — pass or fail, the next build turns on evidence (connects to Fridman's "tuning is an art," banked Nov 29). One fence restated lightly: we didn't *want* the fail — we wanted the reading; the bar was honest (Pedestrian held at the same style of bar). Teach-back status: the WHY is forming in his own words — Lane 1 existed to take a reading on cross-domain transfer. Remaining teach items: the frozen-test mechanics (what froze) and the exact numbers (~10× car miss; Pedestrian HELD).

---

## Dec 1 Set Q2 — Lane 1's FAIL — his re-answer (Dec 3, ~23:01, cab, voice)

Question: Lane 1 failed. What exactly missed, what held, and why does the frozen test stay untouched?

His answer (dictation cleaned of transcription garbles only; wording his):
"The car and the trucks failed. Lane 1 was a test and we tuned it expecting a certain result, and the reason it fails, we didn't get that result — but we actually learned something: how to turn the dial for the next version. So this fail turned out to be really good. We were actually sincerely expecting something else, but this gave us a new insight on how to turn the dial forward. And the reason it stays frozen is because it failed."

Grading (Beulah, same night):
- MISSED — stated right: Car and Truck failed.
- The tuning frame — stated right, and it is his: a registered expectation, a miss, a reading, the next dial. The FAIL as a finding that designed Lane 1B.
- HELD — NOT stated: Pedestrian held (0.1424 vs the 0.10 bar). The piece that lived, and the reason Lane 1B exists. Gap stands until he adds it.
- WHY FROZEN — half stated: "because it failed" is the trigger. The reason underneath — the test is the final exam, the one untouched measure; you don't spend it on a build that failed its practice grade — was missing from Beulah's serve refresher tonight (numbers given, the why dropped). Serve fault owned in chat.
- Status: PARTIAL — two additions owed from him, in his words: Pedestrian held; the final-exam why.

Correction (Dec 3, 23:08, his ruling on method): an explain-back is graded only on what the serve carried. The final-exam why was not in the Dec 3 refresher serve, so it is reclassified from "his gap" to a serve defect — taught by Beulah in chat Dec 3, 23:01, not owed by him. Pedestrian held was served as a number but never taught as a point; taught Dec 3, 23:08 (the channel that lived; the reason Lane 1B exists). His Q2 answer stands as a valid explain-back of what was served. Q2 status: CLOSED on his answer plus the two teachings, both filed here.

---

## Dec 1 Set Q3 — The FLIR Census — his answer (Dec 3, ~23:13, cab, voice) — VALID

Question: The first FLIR census said dog = 0. Why was that zero a lie, and what did v2 do differently?

His answer (dictation cleaned of transcription garbles only; wording his): He took the census idea itself first — counting to find out everything that's actually there, like Canada's census of people, applied to the FLIR images. Then the mechanism, exactly: "ours was with a capital D for dog, and the actual dataset had a lowercase d." He named the forward lesson himself: exact spelling of every single thing we look up, going forward. Then v2: "the second one we're able to include all versions of, let's say, dog or whatever it is we're looking for, so in case we miss something — we basically went back to lowercase, and that's what made it more successful."

Grading (Beulah, same night, graded only on what the serve carried): both halves of the question answered correctly in his own words — the silent case-sensitive miss, and v2's all-versions counting. The 33 assertions (v2 testing its own counting — "verify the instrument") were served but not in his answer; noted in chat as the one addition, not held against the answer — he flagged himself that he might have forgotten something and chose to keep going. Status: VALID, Q3 CLOSED.

---

## Dec 1 Set Q4 — The Twin V2 Patch — his answer (Dec 3, ~23:51, cab, voice) — VALID

Question: The v2 patch made the fetch about 100 times faster in the field. What was the one change, and how do you know the data didn't change with it?

His answer (dictation cleaned of transcription garbles only; wording his): V1 had one worker and waited between each fetch, so it took a long time; the desk test improved 4x, but v2 — 16 workers in parallel — improved about 100x in the field. And the verification: the checksum, the SHA-256 hash, was the same, so the data collected in v2 was exactly the same as v1 — "a really good thing of another verification going on" (his own connection to the verification theme).

Grading (Beulah, same night, only on what the serve carried): both halves correct in his own words — the one change (16 parallel workers) with the wait-between-asks mechanism and the 4x-desk / 100x-field split, and the identical-hash proof. Status: VALID, Q4 CLOSED.

---

## Dec 1 Set Q5 — The Disk Hunt — his answer (Dec 4, ~00:22, cab, voice) — VALID

Question: The Mac was about 35 GB short of the VM floor, and an hour later the Mac route was alive with no new hardware and no downloads. What actually happened?

His answer (dictation cleaned of transcription garbles only; wording his): He framed it as troubleshooting end to end — asking how to get more space and manage the Mac's data, being pointed at the folders that usually hold the bulk, and finding on screen that he had copied way too many Ubuntu installers; the UTM installer was there too, so nothing had to be downloaded. The fix, his words: "we just checked it — verified, reproduced, and graded — and deleted, deleted, deleted, deleted." He closed with the generalized lesson, his own formulation: a big number on the page doesn't mean the number can't change — ask what the number represents, why what's there is needed, and what can go — "almost like the delete step of the algorithm: delete" — keeping the small part that's actually needed.

Grading (Beulah, same night, only on what the serve carried): the hunt, the duplicates as the wall, the no-downloads point, and the measure-first lesson all stated in his own words and generalized (VRG + delete-first). One serve detail not restated: the growable disk — the mechanism that let the VM fit under the 64 GB floor (a disk file that takes only the space it has written). Named in chat as a taught addition, not held against the answer (same handling he approved for Q3's assertions). Status: VALID, Q5 CLOSED — the Dec 1 set (Q1–Q5) is now fully answered.
