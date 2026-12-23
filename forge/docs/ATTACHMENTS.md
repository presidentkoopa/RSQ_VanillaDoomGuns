# Attachments

Built 2026-12-22. A gun says where it can take something; an attachment is a small piece of its own; the kit does the rest. In the test robot's game all of this works. **None of it has been
in a headset yet.**

## On a gun

```python
Gun(..., mounts=dict(muzzle=Mount((41, 0, 0)), top=Mount((6, 0, 3.1)), under=Mount((30, 0, -5)), side=Mount((28, 2.1, 0)),
                     stock=Mount((-31, 0, -6)), magazine=Mount((9, 0, -14), on='mag'), charm=Mount((-3, 2.4, 6))))
```

`size=` is the biggest thing that goes there: 1 a pistol's, 2 a long gun's (the default), 3 only a big gun's. `on=` is what it rides on: `body`, `charge` (a slide, or barrels that break open),
`mag`.

## The attachment

```python
Attachment('Scope', 'Side Scope', 'side', build, does=dict(spread=.5), size=2, scope=dict(at=(-5.7, 2.9, 2.5), half=1.26, power=3))
```

Made as a gun is (`build(shop)`, or `forged=folder`), standing on its own (0, 0, 0): x ahead, y left, z up. `forge2/mounts.py` says which way each place stands and everything `does` may say:
`quiet spread kick hurt more long light laser blade fires ammo use wait sight`. And:

- `glass=dict(at=, half=, tall=, colour=)`: a lit sight whose mark floats out at the target and stays on it however the head moves (`kit/reflex.fp`).
- `scope=dict(at=, half=, power=3)`: a glass that is looked through, with a cross. Leave the tube open behind it. Alt fire **with the eye at the glass** goes 1x, 2x, 3x (`kit/scope.zs`).
  Off in a netgame, as it follows the headset.
- `alive='pulse' | 'flow' | 'crawl'`: its glow moves. Guns have it too.
- `sounds=dict(on=, off=, quiet=, launch=, stab=, dry=)`: its own; without them, RS CombatFX's.

`examples/uac_parts.py` has nine, for the UAC rifle. Each mod's kit has its own under `ATTACH`.

## A pack of attachments

`Set(guns=[], attachments=[...])` makes a pk3 with nothing but attachments. They go on every gun of every set Forge² has made since, from any mod. Limit: they are only drawn while the other
hand is empty or on the gun.

## What the player does

| Handling | |
|---|---|
| **Simple** (default) | Free hand at the place, squeeze the trigger: the next thing you have goes on, and after the last one the place is empty |
| **Full** | Squeeze and pull it off, carry it, push it on. Let go anywhere else and it is put away. Squeeze at an empty place and the next one is in your hand |

A second barrel is fired with **alt fire**; while one is on, alt fire does not turn the selector. A blade stabs when the gun is thrust.

## Trying one

`python -m forge2.gun design.py -o out` says for every attachment on every gun whether it stands on it, is sunk in it, or is in a hand's way, and draws `parts_<gun>.png`. Then
`tests/run_parts.py`, `tests/try_dot.py`, `tests/try_scope.py`: the last two make pictures, and somebody has to look at them.
