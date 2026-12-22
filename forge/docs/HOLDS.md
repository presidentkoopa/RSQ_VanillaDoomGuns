# Hands on things that are not guns

Asked for by the VRealms lane (Realms of the Haunting in VR), 2026-12-21. All five parts are here: the hold types (part 1), holds on finished models (part 2,
[further down](#a-model-that-is-already-made)), closing the hand live from wherever it grabs (part 3,
[further down](#closing-the-hand-live)), two hands with the hand-over (part 4) and the parts a finger works (part 5,
[further down](#parts-a-finger-works)). The
rest is listed at the bottom. Nothing in a weapon build goes through this code: the test pistol and the Vanilla+ hands
come out byte for byte as before.

```
python -m forge2.hold <out folder> examples/standins.py [--only lamp key:pinch ...]     the holds, about 6 minutes
python -m forge2.live <out folder> examples/standins.py [--grabs 200] [--seed 1]         the live solver, about 1 minute
python -m forge2.model <out folder> lamp.glb --size 0.33                                 hands on a finished model
python tests/run_holds.py   run_live.py   run_works.py   run_model.py
```

![the five holds on their stand-ins](pictures/holds.jpg)

## The five holds

A prop is a `contract.Weapon` of kind `prop` (no muzzle, no trigger, no grip) with `holds={name: Hold(...)}`.

| hold | for | what `at`, `axis`, `out` are | a good hold means, checked by code |
| --- | --- | --- | --- |
| **pinch** | key, match, page corner | between the pads; the thin way, thumb's side to index's; toward the wrist | both pads within 2 mm of the surface; where they touch is on opposite sides and under 6 mm apart sideways; the other three fingers more than 2 mm clear |
| **bail** | lamp handle, bucket | on the bar; along the bar; the way the object hangs | four fingers touch the bar and go at least 225 degrees round it (a straight finger lying across a bar makes 180); the thumb is within 3.5 mm of the fingers or the bar; the rest of the object is at least 1 cm from the palm and knuckles |
| **wrap** | candle, bottle, torch | middle of the handle; along it toward the thumb; the way the knuckles point | today's grip: thumb past the middle of the handle on the far side, 4 of 5 fingers touch |
| **palm** | orb, matchbox | middle of the object; from the palm through it; the way the fingers point | the skin of the palm's own face comes within 3 mm of it and the object's middle is over the palm; 3 of 4 fingers touch it at or past its middle |
| **edge** | book, letter, frame | on the edge, half way through; out of the thumb's face; from the edge into the slab | thumb pad within 2 mm of the near face; 3 of 4 finger pads within 3 mm of the far face; no finger bent more than 35 degrees from straight |

Every hold also keeps today's limit: no bone with more than 12% of its skin inside the object.

**A wrap too wide to get round is spanned.** `Hand.seat_on` can back the palm 5 cm off the middle of a handle and no
more. Over 9 cm across, the palm is laid on the side, the fingers go as far round as they reach and the thumb comes up
onto it. One hand like that holds nothing, and the check says so and refuses it. Two of them on opposite sides are a
hold: give each the other's name in `other`.

**A second hand keeps out of the first.** A hold with `other` set is solved with the first hand's cubes in the way,
and the pair is checked: no cube of one hand inside the other. **The hand-over** is checked on the same pair: the hand
solved first opens, in 11 stages, while the second holds, and no cube of one may be inside the other at any stage. It is
one way only. The first hand was solved alone and made no room for the second, so the second letting go is not claimed
(on the book it brushes). To hand a thing back, list the holds the other way round as a second pair.

**A refused hold is not written.** In the `.vrhold` it is a comment with its failed checks, never a `hold` line.

## What had to be added to the hand

`hold.HoldHand` is `hand.Hand` with these, used by holds only (`tests/run_holds.py` checks it is the same hand at
every whole step):

- **A finger stops between two steps.** The last step is cut into eighths. A whole step moves a fingertip about 3 mm,
  too coarse for "within 2 mm".
- **Thin things are felt with every cube of a finger.** `Hand.close` counts skin cubes inside the object and lets 3.5%
  of them sink. A 3 mm wire never gets that many: the finger passes through it. Pinch, bail and edge use all of a
  finger's cubes and stop at the first one.
- **A finger can start straighter than the open hand.** The open hand's fingers curl about 30 degrees. `flat` is the
  pose that lays them out straight, for the far face of a book.
- **The thumb comes down onto things.** Its fist closes it sideways across the palm, which is no use for pressing on
  a book cover. `thumb_press` holds its swing and bend and closes its opening instead (or raises it from beside the
  palm, onto something big lying on the palm).
- **The thumb turns about its own first bone**, a third move at its base beside `Hand`'s two. Without it this thumb
  can lay its pad on the side of the index finger and nothing else.

## What the pinch really is

With this skeleton the thumb's pad cannot be brought flat against the index finger's pad: the best is about 110
degrees between the two, and then both fingertips dip into whatever is between them. What it can do well is the pinch
a real hand makes on something small: **the thumb's tip against the index finger's pad**. That is what is solved, and
"pad" in the checks means the skin of the palm side of the last bone, from a third of the way along it round to the
tip. The point pinched has to be near an edge of the object, as it is on a key's bow, a match or a page corner.

## The file VRealms reads: `<name>.vrhold`

```
vrhold 1
object   lamp
size     0.1203 0.1203 0.3317
grid     lamp.vrgrid                             (what the live solver closes on; below)
hold     bail  type bail  hand R  score 31.6
with     <the other hand's hold>                 (two-handed holds only)
seat     <16 numbers>
finger   thumb  <x y z w>  <x y z w>  <x y z w>  touch 1
finger   index  ...                              (then middle, ring, pinky)
check    ok    bail (bail): four fingers hooked under the bar: ...
pair     ok    edge with spine: 0 cubes of one hand inside the other    (two hands at once, and the hand-over)
// hold body_alone: REFUSED                      (and why)
```

- **Metres.** `size` is the object's own box.
- **The object's space** is the model's own: for a stand-in, Forge 2's (x, y, z up), a right-handed space. No engine
  swap is applied; VRealms' loader does its own (as `ModelSeat` does for the IQM's x, z, y).
- **`seat`** takes a point of the object into VRealms' hand frame, column-major, the layout of `VSMatrix` and of
  `VRHandPose_SetActorSeat`. The hand frame is `vr_handpose_math.h HandFrameFromJoints` exactly: origin at the grip
  socket, X wrist to middle knuckle, Y out of the back of the hand, Z = X x Y (away from the thumb on a right hand,
  toward it on a left). `tests/run_holds.py` works the frame out a second way, from the joints with VRealms' own
  formula, for both hands.
- **`finger`** is three quaternions (x, y, z, w), joints BASE, MID, TOP: each joint's turn from the drawn open hand
  in its own canonical bone frame, which is what `VRHandPose::SideState::Q` holds and `TurnJoint` applies
  (`D = F R(q) F^T`). The frame is the one `MeasureFingerFrames` measures (X along the bone, Z = X x palm, Y = Z x X).
  Frame 0 and frame 1 of `hand/hand_fbx_A.iqm` are both its bind pose, so "open" here and "drawn" there are one pose.
- **`hand L`** is the right hand solved on the object in a mirror, then mirrored back: its seat is in the left hand's
  own frame and its quaternions have x and y negated, as `.vrhandpose` does.
- **`touch`** is 1 when that finger is within 2 mm of the object.
- **`check`** lines are what the code measured. They are for people; a loader can skip them.

**Changed from the layout in the handoff, and why:** `score` is kept but means little between hold types (each type
scores its own way); `with` is new, for two hands; `check` and refused holds are new; `grid` moved to the top because
it belongs to the object, not to one hold.

**One thing for VRealms to know about the thumb.** A pinch turns the thumb's first joint about three axes. The
quaternion carries all of it, so nothing is needed on VRealms' side; it only means the thumb's first joint is not a
hinge.

**A bail hold has a free turn.** The lamp hangs on the bar and can swing about it. The seat here is the hand palm down
over the bar with the lamp straight below. VRealms may turn the object about the bar's own line (`at` and `axis` of the
hold, which VRealms has in its own item data) without changing the fingers.

## Pass marks

Machine: Intel Xeon at 2.10 GHz, one core used, no GPU; `cc -O2`.

| | | |
| --- | --- | --- |
| 0 | nothing lost | `tests/run_forge2.py` passes. Test pistol: all its built files identical to `examples/built/test_pistol`. Vanilla+ hands: identical until the `fit.py` scale-sign fix the handoff asked for, which changes them on purpose (below) |
| 1 | every hold type on its stand-in | all five pass; the numbers are below |
| 2 | pinch within 2 mm | thumb 0.1 mm, index 0.2 mm |
| 3 | grab anywhere, 200 places round each of 5 stand-ins, seed 1 | 345 held, 655 an honest no (250 the hand is inside it, 92 nothing touches, 313 touches but neither squeezed nor cradled). **None wrong**: posed on the cube hand, the worst bone of any answer has 3.1% of its skin inside (the solver's own allowance is 3.5%, the limit 12%), none moved over 2 cm or 15 degrees |
| 4 | speed, the same 1,000 | **0.7 to 0.8 ms middle, 2.0 to 2.4 ms at 99 in 100, 3.3 to 3.7 ms worst** over three runs. The 2 ms target is met at the middle and missed at the worst. One seat alone: 0.40 ms middle, 1.5 ms worst |
| 5 | two hands and the hand-over | lamp body and book: 0 cubes of one hand inside the other. Hand-over on the book: the right hand (fore-edge) lets go while the left (spine) holds, 0 cubes inside at any of 11 stages of opening, nearest 1.6 mm. **Only that way round**: with the left opening instead, 15 cubes brush the right hand's fingers. The lamp has no one-hand hold but the wire, so nothing to hand it over to; its two body hands pass the same check 49 mm apart |
| 6 | moving parts | wick wheel: the pinching fingers stay within 0.3 mm of it through 60 degrees. Book covers: all five fingers of each hand within 1.0 mm through 70 degrees. Matchbox tray: the thumb within 2.5 mm for the 12 mm it pushes, then the other hand's pinch within 0.3 mm for the remaining 18 mm. No cube of a hand inside anything at any of 13 stages |
| 7 | test vectors | `examples/built/standins/<name>.grabs.txt`, 200 each, 1,000 in all, with `hand.vrhand` and the five `.vrgrid` files they were made on. `tests/run_live.py` re-answers all 1,000: the furthest joint is 0.04 degrees off the kept text |

What the code measured on each stand-in (`examples/built/standins/`, each with its `_check.png`):

| stand-in | hold | deepest bone inside | the good-hold line |
| --- | --- | --- | --- |
| lamp | bail | 0% | fingers 272, 258, 271 and 260 degrees round the wire; thumb 1.5 mm from the fingers; lamp 2.1 cm clear of the hand |
| lamp | two hands on the body | 9% (ball of the thumb) | each palm's face touches; palms square to each other; hands 5.0 cm apart |
| lamp | one hand on the body | | refused: thumb and fingers 5 degrees apart round it, 120 needed |
| book | edge, right hand | 0% | thumb pad 1.6 mm from the near face; four pads 0.1 to 1.2 mm from the far face; most bent finger 19 degrees |
| book | edge, left hand at the spine, with the right | 0% | thumb 1.8 mm; three pads 0.1 to 1.2 mm (the little finger's is 8 mm off); 15 degrees; 0 cubes of one hand in the other, 2 mm apart |
| key | pinch | 0% | thumb 0.1 mm, index 0.2 mm; touching points 3.6 mm apart sideways; other fingers 16 mm clear |
| matchbox | palm | 9% (ball of the thumb) | the palm's face touches; 4 of 4 fingers round it; 5 of 5 touch |
| orb | palm | 6% | the palm's face touches; 4 of 4 round it; 5 of 5 touch |
| candle (an extra) | wrap | 3% | thumb 16 mm past the middle on the far side; 5 of 5 touch |

**Look at the pictures, not only this table.** While this was being made the bail hold passed every check with three
fingers merely lying across the wire: the test counted how far round the bar a finger went and asked for 135 degrees,
and a straight finger lying across a bar already makes 180. It asks for 225 now, and the fingers are closed with each
bone's own cubes so they fold over the wire. The weakest picture left is the key: it measures as a pinch and looks more
like a fist with a key in it. The left hand on the book sits 6 cm down the spine to keep out of the right hand's fingers.

Times on this machine, roughly: lamp 105 s, book 165 s (the second hand hunts along the spine), key 18 s, matchbox 20 s, orb 15 s,
candle 30 s.

## A model that is already made

```
python -m forge2.model <out folder> <model.glb | .obj | .iqm | .md3> (--size METRES | --unit METRES) [--name n]
```

Forge 2 does not make the object. It reads a finished model, fills it with cubes true to size, and gives it the same
holds, checks, `.vrhold`, `.vrgrid` and check picture as a stand-in. `--size` is how long its longest side really is;
`--unit` is how many metres one unit of the file is. Everything stays in the file's own axes: nothing is turned to make
z up, and the `.vrhold` gets a `scale` line (metres to one unit of the file).

**A model marks its own holds** with a node that has no mesh (GLB: an empty), a joint (IQM), or a small triangle object
(OBJ, which has no empties), named `hold_<name>_<type>[.L]`: `hold_main_bail`, `hold_support_edge.L`. The mark's place is
the hold's `at`, its own Z is the hold's `axis`, its own X is the hold's `out` (the table at the top says what those mean
for each type). For an OBJ triangle: its middle, its normal, its first edge. An MD3 has nowhere to name a mark.

**With no marks, up to three holds are proposed from the shape**, the likeliest first, and each is solved and checked
like any other; one that fails its checks is dropped, not written:

| the shape | what is tried |
| --- | --- |
| a part that is a thin bar (under 12 mm) standing off the rest | bail, at the point of it furthest from the middle of the thing |
| thin and flat (under 8 mm) | pinch, at the wider end |
| a slab (3 to 55 mm thick, 8 cm or more wide) | edge, one hand on each long edge |
| a handle (under 55 mm across, 7 cm or more long) | wrap |
| nothing longer than 95 mm | palm |

Tried on the stand-ins written out as model files (`tests/run_model.py` does two of these every time):

| model | marks | what came out |
| --- | --- | --- |
| lamp, GLB, y up, metres | `hold_main_bail` | the bail hold, at the mark |
| candle, OBJ, centimetres | `hold_main_wrap` (a triangle) | the wrap, at the mark |
| lamp, OBJ | none | bail on the wire handle proposed, holds |
| book, OBJ | none | edge proposed on both long edges; both hold, no cube of one hand in the other, and the first lets go cleanly |
| key, OBJ | none | pinch proposed, holds: thumb 0.2 mm, index 0.0 mm |
| candle, GLB | none | wrap proposed, holds |
| matchbox, OBJ | none | palm proposed, holds |
| orb, GLB | none | palm proposed, holds |

**True to size took two goes.** `grid.from_md3` makes a cube of every cell a model's skin passes through, which left the
book 4.3 cm thick where it is 4.1, and that was the difference between a thumb that reaches its cover and one that does
not. A model is now filled at twice the fineness and a cube kept when more than half of it is inside: the stand-in book,
out to OBJ and back, is the same 267,264 cubes.

**Not done here:** no real item model has been through it (the handoff says none exist yet); an IQM's joints are read as
marks but no IQM with a `hold_` joint was to hand to try; a moving part cannot be marked in a model yet (`works` are still
written in a design file).

### `fit.py` and the sign of the MODELDEF scale

The engine shows a held model in a mirror unless its MODELDEF `Scale` starts with a negative number. The Vanilla+ guns use
a positive scale, so the hands `forge2.fit` made for them as right hands would have shown as left ones. `fit.py` now reads
the sign: for a mirrored model each grip is made as the other hand, its directions' y turned round and its measured places
left where they are, and the check picture is drawn as the game shows it. **This changes the Vanilla+ hand files**, which is
the point of it; pass mark 0 holds for the test pistol and no longer for those three. It has not been seen in the game.

## Parts a finger works

![the wick wheel, the book's covers and the matchbox tray at the start, middle and end of their travel](pictures/works.jpg)

A prop's moving parts are `moves`, as a gun's: `Slide`, `Hinge`, and new here `Dial` (turns on an axis, stops at clicks).
`works={name: Work(part, hold, fingers, ride, share)}` says which hand works which part (`forge2/work.py`). There are two
ways a finger stays on a part:

- **The hand rides the part.** Its hold is on the part itself, and the part's own move carries the whole hand. Proved at
  13 stages: the working fingers within 3 mm of the part, and no cube of the hand inside the rest of the object or
  another hand.
- **A finger follows the part.** The hand holds something else and holds still; one finger (the thumb, so far) is solved
  again at every stage to stay on the part. A hand like that is solved on the object with the part everywhere it will be,
  so its other fingers leave the part room.

`share` is the stretch of the travel a work covers, so two hands can take a part in turn.

| stand-in | part | how it is worked | measured |
| --- | --- | --- | --- |
| `lamp_wick` | wick wheel, 18 mm, 12 clicks a turn | pinched by thumb and index; the hand turns with it, 60 degrees (two clicks) a reach | fingers within 0.3 mm; nothing in the way |
| `book_open` | two covers on one hinge line | a hand rides each fore-edge, thumb on the pages, from open flat to open 40 degrees | fingers within 1.0 mm; hands never in each other or the other cover |
| `matchbox_tray` | tray, 30 mm | the thumb of the hand holding the sleeve pushes its end 12 mm; the other hand pinches the end that came out and draws it the other 18 | thumb within 2.5 mm; pinch within 0.3 mm |

**What is true of the real things, found by doing it:**

- **A thumb cannot push a matchbox tray all the way.** It goes 12 mm into the sleeve and stops against it. Past that the
  tray has to be drawn from the other end, so the tray is two works.
- **A shut book has no room for thumbs between its pages.** The riding hold covers open flat down to open 40 degrees.
  Shut, the book is held as the plain `book` is.
- **Two rigid covers hinged at the spine's outside cannot close**: they run into each other at the pages. The hinge line
  is where the pages meet.
- **This thumb's fist barely bends it** (17 and 18 degrees at its last two joints). To press on a tray's end beside the
  fist, the thumb's last two joints are let bend as far as a thumb does, about 55 and 60 degrees.

In the `.vrhold`:

```
work     push  part tray  slide  axis -1 0 0  metres 0.0300  share 0.000 0.400
by       hold fist  fingers thumb  follows
stage    0.0000  thumb  <x y z w> <x y z w> <x y z w>  near 0.0018      (13 of them: the share, in equal steps)
work     pull  part tray  slide  axis -1 0 0  metres 0.0300  share 0.400 1.000
by       hold pull  fingers thumb index  rides
work     wick  part wheel  dial  axis 1 0 0  pivot 0.0926 0 0.2250  degrees 60.0  stops 12  share 0.000 1.000
```

- `follows`: the hold's seat and other fingers stay as they are; the named finger takes the `stage` quaternions, the stage
  number being the share of the part's whole travel. `near` is how far its pad is from the part, metres.
- `rides`: the hold's seat is for the part where the share starts. From there the hand's seat is the part's own move
  (a slide along `axis`, or a turn about `axis` through `pivot`) applied to the object's side of the seat.
- A dial's `degrees` is one reach of the wrist, not the whole wheel: turn it, let go, take it again.

## Closing the hand live

![a few of the 1,000 answers](pictures/grabs.jpg)

`forge2/live/vrgrab.c` and `vrgrab.h`: one file of plain C99, no library but libm, nothing allocated while it solves, and
it compiles as C++ as it stands (`g++ -x c++` is part of how it was checked). **VRealms can compile it instead of porting
it.** Metres and VRealms' hand frame throughout.

```c
void *hand = vrgrab_hand_load("hand.vrhand");          /* once */
void *grid = vrgrab_grid_load("lamp.vrgrid");          /* once for each object */
VRGrab g;
if (vrgrab_solve(grid, hand, seat, left, &g))          /* seat: object -> hand frame, as in .vrhold, the hand as tracked */
    /* g.seat: the seat to draw (the hand moved at most 2 cm and 15 degrees); g.q[finger][joint]: the same quaternions as
       a .vrhold `finger` line; g.touch[finger], g.palm; g.kind: squeezed or cradled */
else
    /* g.why: the hand is inside it / nothing touches / it touches but would not be held. Nothing is faked. */
```

**How it closes**, in the order the code runs:

1. The palm (and the ball of the thumb) is pushed out of the object if it is in it.
2. Each finger closes by `Hand.close`'s rule: its joints turn together until a bone touches; the joints at and above the
   touch stop, the rest carry on. A finger that starts inside is laid out straight first. A finger that closes on nothing
   tries again leading with its knuckle, then with its middle joint, which is how a fingertip finds a key.
3. The thumb tries five stances and from each comes down onto the object (or up from beside the palm) until it touches
   the object or a finger. The stance whose touch best faces the fingers' touches wins.
4. **It is a hold only if** two of the things touching press toward each other through the object, each within 40
   degrees of the line between them (*squeezed*), or it lies in the palm, no thicker there than 8 cm, with three fingers
   touching it at or past its middle (*cradled*: the palm hold above).
5. No hold: the hand is brought nearer, then nearer and turned 15 degrees, and 2 to 4 run again. `vrgrab_solve` tries 3
   seats; `vrgrab_solve_tries` takes the number, 1 to 6.

| seats tried | of 1,000 held | middle | 99 in 100 | worst |
| --- | --- | --- | --- | --- |
| 1 (the hand as given) | 147 | 0.40 ms | 1.1 ms | 1.5 ms |
| 3 (what `vrgrab_solve` does) | 345 | 0.83 ms | 2.4 ms | 3.7 ms |
| 6 | 396 | 0.84 ms | 3.7 ms | 5.4 ms |

(One run, the slowest of three; the middle of the 3-seat row was 0.71 ms in another.) Only a grab that finds no hold tries every seat, so the worst times are the refusals.

**Nothing jumps.** A bone moves no further than its nearest sphere's clearance allows, so the last move ends on the
surface however the arithmetic rounded on the way. That is why a port, or another compiler, lands within a small fraction
of a degree.

**The two solvers agree.** Started from the seat of every hold `forge2.hold` made, the live solver holds at the first
seat; started from one hand on the 12 cm lamp body, it refuses, as `forge2.hold` does (`tests/run_live.py`).

**What the proof is.** Every answer is posed on Forge 2's cube hand, which shares nothing with the solver but the
skeleton, and its skin cubes are counted inside the object. The solver feels with spheres set inside the skin
(`hand.vrhand`, 346 of them), held 0.9 mm proud.

### The two files it reads

`hand.vrhand`, text, written once from `hand/hand_fbx_A.iqm`: a right hand in VRealms' hand frame.

```
vrhand 1
steps 45                                       a joint closes in 45 steps, as in Forge 2
palm x y z                                     the middle of the palm's face
thumbbase <swing axis> <open axis> <roll axis> the thumb's three moves at its base
joint f j  <where>  <axis>  <radians a step>  <its bone frame, 9 numbers, row-major: columns X Y Z>
tip f x y z        flat f s1 s2 s3             the fingertip; the steps that lay the finger out straight
sphere <bone> x y z r                          bone 0 is the palm, then 1 + finger * 3 + joint
```

`<name>.vrgrid`, a few lines of text then bytes: the distance from the object's surface at every point of a box round it.

```
vrgrid 1
cell 0.001718750                               metres between samples
origin x y z                                   where sample (0, 0, 0) is, the object's own space
size nx ny nz
value 0.000500 -0.010000                       metres = byte * 0.0005 - 0.010 (inside is below 0)
pad 0.015469                                   nothing of the object is nearer the box's faces than this
data
<nx * ny * nz bytes: x fastest, then y, then z>
```

A real model gets its grid the same way once part 2 can read it; until then a grid comes from a cube model.

### The test vectors

`<name>.grabs.txt`: for each of 200 hand places, the hand (R or L), the seat given, whether it held and why not, the seat
answered and the 15 quaternions. **A port passes when `hold` agrees and every joint is within 0.5 degrees**, two unit
quaternions a and b being `2 * acos(|a . b|)` apart. The places are made by `live.places` from a seed: four in five face
the palm at the surface within 50 degrees, 3 to 35 mm off; one in five point any way at all; half bring the palm to the
surface and half the place between thumb tip and index pad; left and right hands by turns.

### Where it falls short of what was asked

- **Speed at the worst.** 3.3 to 3.7 ms against a target of 2. It is a refusal that costs that, a hold is found sooner; if 2 ms
  is a hard line, ask for 1 or 2 seats.
- **The lamp gets 6 holds in 200.** One hand cannot hold a 12 cm cylinder and the solver says so; the wire handle is a
  small target for random places. From the bail hold's own seat it holds.
- **Most of the book's refusals are "inside"**: a random place 3 cm from a book this size often has the hand in it by
  more than the 2 cm it may be moved.
- **"Cradled" is a judgement.** It is the palm hold's rule made live. Without it an orb lying in the palm with the fingers
  round its middle is refused, because nothing squeezes it.
- The distance grid is from cubes of 1.7 mm. A thing thinner than about 3 mm is felt, but not finely.

## Still to do

Nothing of the five parts. What would make it better is in `docs/HANDOFF.md`.

**The hand's own author and licence are still unrecorded** (`hand/README.md`). The owner does not know where it came
from and is content with that (2026-12-21). Every hold here is made of it.
