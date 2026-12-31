# Lost Temple

A 3D treasure-hunt game made as a **3-member group project for CSE 423 (Computer Graphics)**, built in Python with PyOpenGL / GLUT on top of the Lab Assignment 03 template.

The player is an explorer inside an old temple. Find three hidden keys, open the trapped door, survive the traps and the ghost boss, and claim the treasure.

## Team

| Member | ID | Part |
|---|---|---|
| MD Mashrafi Mahmud Rafi | 23201460 | The explorer and the camera |
| Fatema Tuj Johora | 24201114 | Levels 1 and 2 |
| Mahadi Hasan | 24321277 | Levels 3 and 4 |

## Repository contents

| File | What it is |
|---|---|
| `normal_lost_temple.py` | The Lost Temple game (the project) |
| `3D_OpenGL_Intro.py` | The supplied Lab Assignment 03 template. Only functions used here are allowed in the project |
| `23201460_Mashrafi Mahmud.py` | Rafi's Lab Assignment 03 submission (separate from the project) |
| `Assignment 3.pdf` | Lab Assignment 03 brief |
| `Lost_Temple_Project_Specification.pdf` | Project specification: every feature, its keys, and the member split |
| `LOST TEMPLE.pdf` | Project document |

## Requirements

- Python 3
- PyOpenGL with GLUT (`pip install PyOpenGL PyOpenGL_accelerate`; on macOS GLUT ships with the system, on Linux install `freeglut3`)

## Run

```bash
python3 normal_lost_temple.py
```

The window is 1000 x 800.

## How to play

The game has 4 levels:

1. **Level 1** – find the 3 hidden golden keys. When all 3 are found, a stone arch rises and leads on.
2. **Level 2** – find the way through a maze (dead ends, loops, low beams to crouch under) and open the big door with the keys. It is a trap: the floor breaks and the explorer falls to Level 3.
3. **Level 3** – get past the blades, spikes, pit and rolling boulder, and beat the ghost boss with fireballs. The gate to Level 4 then opens.
4. **Level 4** – open the treasure chest to win.

The explorer has **5 lives**. Level, Lives, Keys and Score show at the top-left. A trap, pit, boulder or ghost hit costs 1 life and sends the explorer back to the last checkpoint. At 0 lives the game is over; press **R** to restart.

### Controls

| Input | Action |
|---|---|
| W / S | Walk forward / back |
| A / D | Turn left / right (90° per press) |
| Space | Jump |
| C | Crouch on / off |
| E | Use: break a pot, take a key, push a block, open the door, open the chest |
| Q | Key finder: light beams over hidden keys for 5 s (20 s recharge); in Level 2 it lights the path to the door instead |
| M | Show / hide the map |
| P | Pause / resume |
| V or right click | Switch first-person / third-person view |
| Arrow keys | Left / right orbit the camera; up / down raise or lower it |
| Left click | Throw a fireball (Level 3) |
| R | Restart |

### Scoring

| Event | Points |
|---|---|
| Each key collected | +100 |
| Fireball hits the ghost | +25 |
| Treasure found | +500 |

## Features

Each member builds 4 features and one shared job.

### Rafi – the explorer and the camera

1. **Walk and turn** (W S A D) – the explorer walks and turns smoothly; arms and legs swing while walking. Cannot pass through walls, pillars or blocks. Dressed as an explorer: brimmed hat, face, leather jacket over a khaki shirt, belt, trousers, boots, backpack with a bedroll, and a torch with a flickering flame. A soft shadow on the floor shrinks while jumping.
2. **Jump** (Space) – jump with gravity; land on stone blocks and moving platforms. Falling into a pit (a deep stone shaft with a stone rim) costs a life and restores the checkpoint. Checkpoint runes on the Level 3 floor show which one is active (it glows and pulses).
3. **Crouch and boulder run** (C) – the explorer gets shorter and fits under low beams and the Level 3 blades; cannot stand up under a beam. In Level 3 a big shaded stone ball with mossy rocks rolls and spins down the hall toward the explorer, kicking up dust, who must hide in a side gap. It returns every 6 seconds.
4. **Camera** (arrow keys, V, right click) – third-person follow camera that orbits and changes height, a first-person view, and camera shake when the explorer is hit.

**Shared job:** template setup and the rooms (floors, walls, pillars, low beams) for all 4 levels: grouted stone tiles, masonry walls with a gold frieze, wall torches whose light flickers on the stone, carved pillars, and a cave backdrop. The light is faked per vertex (cool ambient + wall torches + the explorer's torch), and only box faces turned to the camera are drawn, because the template has no lighting and no depth test.

### Fatema – Levels 1 and 2

5. **Find the 3 keys** (E) – one key is in a pot (pieces fly out when broken), one behind a secret wall, one on a high block reached by jumping. Keys spin and float.
6. **Push-block puzzle** (E) – push 2 stone blocks onto 2 floor buttons; the buttons sink and the secret wall slides away to reveal a key.
7. **The big door** (E, needs all 3 keys) – keys fly into the keyholes and glow, the door halves swing open onto a wall, the floor tiles fall one by one and the explorer drops to Level 3.
8. **Key finder** (Q) – golden light beams rise from every hidden key for 5 seconds, then a 20 second recharge.

**Shared job:** on-screen Level / Lives / Keys / Score text, the map overlay (M) and pause (P).

### Mahadi – Levels 3 and 4

9. **Traps** – 3 ceiling blades swing on different timings; floor spikes rise and fall, with the floor flashing red just before. A hit costs a life and pushes the explorer back.
10. **The ghost boss** – floats, bobs and chases the explorer through walls. 10 health. At low health it speeds up, turns red-purple and dashes. Built from spheres and a cone tail.
11. **Fireballs** (left click) – thrown from the torch in the facing direction. A hit takes 1 health and knocks the ghost back; a health bar floats above it. At 0 health the ghost vanishes and the gate to Level 4 opens.
12. **Treasure and win** (E at the chest) – the lid opens, gold coins jump out, spin and fall, the camera circles the chest, the explorer raises both arms, and "YOU FOUND THE TREASURE" shows with the final score.

**Shared job:** game over and restart (R).

## Course rules the code follows

- The game is fully 3D.
- Only functions from the template (`3D_OpenGL_Intro.py`) are used: no `glutTimerFunc`, no extra OpenGL calls, no `math` or `random`.
- Shapes are built only from cubes, spheres, cylinders (a cylinder with top radius 0 is a cone) and `GL_QUADS`.
- All movement and animation runs in `idle()`. Keyboard and mouse callbacks only queue requests that `idle()` applies.

## Class diagram

The code is procedural (no Python classes). Each box below is one group of globals and the functions that own it in `normal_lost_temple.py`.

```mermaid
classDiagram
    direction LR

    class Main {
        main()
        showScreen()
        idle() game loop
    }
    class Game {
        game_level 1-4
        lives = 5
        score
        keys_found[3]
        paused, game_over, game_won
        map_visible
        status_message
    }
    class Input {
        move/turn/jump/crouch/use_request
        fire/camera/pause/map/restart_request
        keyboardListener()
        specialKeyListener()
        mouseListener()
    }
    class Explorer {
        player_x, player_y, player_z
        player_angle, player_crouched
        player_jumping, jump_velocity
        standing_surface, walk_phase
        checkpoint_x, checkpoint_y
        draw_explorer()
    }
    class Camera {
        camera_orbit, camera_height
        first_person
        camera_shake_frames
        setupCamera()
    }
    class Layout {
        LEVEL_SOLIDS
        LEVEL_COLLIDERS
        active_solids()
        level_surfaces()
        body_hits()
        move_blocked()
    }
    class Level1 {
        pot, secret wall
        push blocks A/B, high block
        moving platform
        key_finder_frames
    }
    class Level2 {
        door_opening, door_angle
        trap_tiles
        falling_to_next_level
    }
    class Level3 {
        boulder_y, boulder_active
        blade1-3_angle, spike_cycle
        ghost_x, ghost_y, ghost_health = 10
        fireballs[]
    }
    class Level4 {
        chest_opening, chest_lid_angle
        coins_frames, win_camera_tick
        arms_raise
    }
    class Renderer {
        draw_shapes()
        draw_text() HUD
    }

    Main --> Input : registers callbacks
    Input ..> Main : requests applied in idle()
    Main --> Game
    Main --> Explorer : moves
    Main --> Camera
    Main --> Renderer : each frame
    Explorer --> Layout : collides / stands on
    Camera --> Explorer : follows
    Game *-- Level1
    Game *-- Level2
    Game *-- Level3
    Game *-- Level4
    Renderer ..> Layout
    Renderer ..> Explorer
    Level3 ..> Explorer : hits cost a life
```

## Code layout (`normal_lost_temple.py`)

| Part | What it does |
|---|---|
| Globals at the top | Game, player, camera and per-level state |
| `LEVEL_SOLIDS`, `LEVEL_COLLIDERS`, `PILLAR_SOLIDS`, `LEVEL_FLOORS` | Room layout per level; one list drives both drawing and collision. A solid with bottom z > 0 is a low beam |
| `LEVEL_BLOCKERS` | Pillars + solids + colliders per level, built once for fast collision |
| `active_solids()`, `level_surfaces()`, `body_hits()`, `move_blocked()` | Collision and standing surfaces |
| `light()`, `shade_box()`, `stone_face()`, `mortar_quad()` | Faked torchlight (cached per frame) and shaded boxes (only faces turned to the camera are drawn) |
| `draw_rooms()`, `draw_floor()`, `draw_backdrop()`, `draw_sconces()`, `draw_pit_shaft()`, `draw_checkpoints()` | Room drawing |
| `draw_boulder()`, `draw_shapes()`, `draw_explorer()`, `draw_backpack()`, `draw_arm()` | All other 3D drawing, far to near |
| `draw_text()` | 2D HUD text |
| `keyboardListener()`, `specialKeyListener()`, `mouseListener()` | Input, queued as requests |
| `setupCamera()` | Third-person, first-person and treasure-orbit camera, with shake |
| `update_explorer()`, `update_camera()`, `update_boulder_run()`, `hit_explorer()` | Rafi's per-frame updates: walk/jump/crouch, camera and shake, boulder, losing a life |
| `idle()` | The game loop: calls the updates above, then traps, boss, levels, scoring |
| `showScreen()` | Draws the scene and HUD each frame |
| `main()` | GLUT window and callback setup |
