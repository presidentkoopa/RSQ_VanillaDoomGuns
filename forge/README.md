# Forge²

**VR weapons and hands for Doom.** Give it a picture, a sprite or a gun you already have. It gives you parts that move, and hands
that hold it properly.

![A UAC rifle held in both gloved hands, from four sides](docs/pictures/rifle_hands.jpg)

![The rifle's receiver up close: selector, charging handle, magazine](docs/pictures/rifle_close.jpg)

*That rifle started as one small sprite.* Its bolt, charging handle, magazine, trigger and selector all move, and it reloads by
hand in QuestZDoom.

## Hands that find the grip

![A detailed hand holding a pistol, finger on the trigger, thumb round the back](docs/pictures/hand_pistol.jpg)

*Nobody posed that hand.* Forge² found the grip and closed the fingers until each one touched.

## One grip, any hand

| Cube | Detailed |
|:---:|:---:|
| ![the cube hand on the pistol](docs/pictures/cube_pistol.jpg) | ![the detailed hand from the player's view](docs/pictures/hand_pistol_eye.jpg) |

![The hand in a studded leather bracer](docs/pictures/hand_bracer.jpg)

| | |
|:---:|:---:|
| ![palm](docs/pictures/hand_palm.jpg) | ![close up](docs/pictures/hand_close.jpg) |

## Sprites in, weapons out

![Six Castlevania weapons](docs/pictures/castlevania.jpg)

That axe started as a drawing 31 pixels tall. Get them in [RS_Castlevania](https://github.com/presidentkoopa/RS_Castlevania).

## Hands on guns you already have

![Hands on two Vanilla+ guns](docs/pictures/vanillaplus_hands.png)

## Picture in, weapon out

```
python -m forge2.gun examples/uac_rifle.py -o out
```

One command builds the gun, closes the hands on it, writes its scripts, packs the pk3 and plays it in QuestZDoom to check it.
Point an agent at a picture and at [the recipe](docs/RECIPE.md).

## The cube tools

```
pip install numpy scipy pillow
python -m forge2.make out examples/test_pistol.py      # build a cube weapon
python -m forge2.fit out examples/vanillaplus_guns.py  # put hands on guns you have
```

The second one needs `VPLUS` set to an unpacked [Vanilla+](https://github.com/presidentkoopa/RSQ_VanillaVRPlus_Reloaded) pk3.

| Folder | What is in it |
|---|---|
| `forge2/` | the forge: modelling, hands, painting, and the robot that tries a gun in the real QuestZDoom |
| `examples/` | whole weapons to copy from |
| `hand/` | the hand itself |
| `docs/` | [how it works](docs/HOW_IT_WORKS.md) and [where it stands](docs/HANDOFF.md) |
| `cubekit/` | [the older cube tool and Blender add-on](cubekit/README.md) this grew out of |

What changed since the start is in the [changelog](CHANGELOG.md). Nothing here has been in the headset yet.

## Credits

Directed by presidentkoopa, coded by Claude (Anthropic). Built on [Voxel CubeKit](https://github.com/TefMeister/blender-cubekit)
by Tefa. *Castlevania: Simon's Destiny* is by Andrea Gori (Batandy); *Castlevania* belongs to Konami. MIT, see [LICENSE](LICENSE).
