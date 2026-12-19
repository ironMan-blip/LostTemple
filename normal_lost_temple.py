from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *

# Camera-related variables from the supplied 3D OpenGL intro template.
camera_pos = (0, 500, 500)
# Current window size in pixels. GLUT reports a new size whenever the window is resized or made full
# screen (reshapeListener), and the picture is then drawn over the whole window at the right shape.
window_width = 1000
window_height = 800
fovY = 85

# All geometry uses the primitives already present in the starter template.
quadric = gluNewQuadric()

# Shared game state.
game_level = 1
level_floor = 0
lives = 5
score = 0
keys_found = [False, False, False]
player_x = -300
player_y = -430
player_z = 0
player_angle = 0
player_crouched = False
player_jumping = False
jump_velocity = 0
standing_surface = 0
walk_phase = 0
walk_direction = 1

# Inputs are queued here and applied from idle().
move_request = 0
move_frames = 0
turn_request = 0
turn_visual = 0  # degrees the drawn body still lags behind player_angle during a turn
jump_request = False
crouch_request = False
use_request = False
fire_request = False
camera_toggle_request = False
camera_turn_request = 0
camera_height_request = 0
pause_request = False
map_request = False
key_finder_request = False
restart_request = False
status_message = "Find the three golden keys."
status_frames = 240

# Camera and survival state.
camera_orbit = 0
camera_visual = 0  # degrees the third-person camera still has to swing to reach its sector
last_sector = 0
camera_height = 210
first_person = False
camera_shake_frames = 0
damage_cooldown = 0
checkpoint_x = -300
checkpoint_y = -430
falling_to_next_level = False
paused = False
game_over = False
game_won = False
map_visible = False
frame_count = 0

# Level 1: pot, secret wall, push blocks, and the high block with its stairs.
pot_x = -250
pot_y = 90
pot_broken = False
pot_piece_frames = 0
key1_visible = False
secret_wall_open = False
secret_wall_slide = 0
block_a_x = -100
block_a_y = 0
block_b_x = 100
block_b_y = 0
high_block_x = 320
high_block_y = -150
arch_rise = 0  # the exit arch grows out of the floor once all 3 keys are found
ARCH_UP = 160
ARCH_Y = -605  # the exit arch stands against the south wall of the bigger Level 1 room
hint_wait = 120  # frames until the next automatic Level 1 hint
hint_index = 0  # which key the next hint is about

# Level 2: door and falling floor.
# door_angle is the door's clock: 0..30 the keys fly into the keyholes, 30..50 they glow,
# 50..142 the halves swing open (angle - 50), then the floor tiles fall.
door_opening = False
door_angle = 0
trap_tiles = 0
trap_tick = 0

# Level 3: an obstacle course from south to north, then the ghost arena.
#   boulder hall (land here) -> spike strip -> chasm bridge -> blade gates -> ghost arena + gate.
# Every stretch is walled from side to side, so the ghost can only be reached by crossing all traps,
# and the ghost sleeps (cannot be hurt, does not move) until the explorer steps into its arena.
L3_LANDING = (0, -630)  # where the Level 2 trap floor drops the explorer
SPIKE_Y = -180  # centre of the spike strip (100 deep, wall to wall)
CHASM_Y0 = 0  # the chasm runs wall to wall from y 0 to y 200 ...
CHASM_Y1 = 200
BRIDGE_HALF = 35  # ... with one narrow stone bridge across it (x -35..35)
BLADE_Y = 330  # the blade wall; each of its three gates has a swinging blade
BLADE_XS = (-300, 0, 300)
ARENA_Y = 360  # past this line the ghost wakes up
GATE_Y = 660  # gate to Level 4 in the arena's north wall
# The boulder rolls south down the hall (x = 0) toward the landing spot.
# Roll time + wait time = 360 frames, so it comes back every 6 seconds at 60 fps.
BOULDER_START_Y = -364  # just south of the low beam over the hall exit
BOULDER_END_Y = -640
BOULDER_SPEED = 6
BOULDER_WAIT = 360 - (BOULDER_START_Y - BOULDER_END_Y) // BOULDER_SPEED
boulder_y = BOULDER_START_Y
boulder_active = False
boulder_wait = 360
blade1_angle = -45
blade2_angle = 25
blade3_angle = -10
blade1_direction = 1
blade2_direction = -1
blade3_direction = 1
spike_cycle = 0
ghost_x = 0
ghost_y = 540
ghost_health = 10
ghost_awake = False  # the ghost sleeps until the explorer has crossed every trap
ghost_bob = 0
ghost_step_tick = 0
ghost_dash_frames = 0
fireballs = []

# Sword (F): sword_frames counts down through one slash; the blade connects halfway.
SWORD_SWING = 18
sword_request = False
sword_frames = 0

# Timed key finder and Level 4 treasure animation.
key_finder_frames = 0
key_finder_cooldown = 0
chest_opening = False
chest_lid_angle = 0
coins_frames = 0
win_camera_tick = 0
arms_raise = 0


# ---------------------------------------------------------------------------
# Room layout (shared job). One list per level drives both drawing and walking.
# Entry: (centre x, centre y, size x, size y, bottom z, top z), z above the floor.
# A solid with bottom z = 0 is a wall. A solid with bottom z > 0 is a low beam:
# it only stops an explorer whose head reaches that height (standing, not crouched).
# ---------------------------------------------------------------------------
PLAYER_R = 18
ROOM_HALF = (500, 600, 700, 700, 700)  # half size of each level's room: Levels 3 and 4 are bigger now too
MAZE_CELL = 140  # Level 2 maze cell size (it was 100): wider corridors, easier to reach the door
DOOR_Y = ROOM_HALF[2] - 60  # the Level 2 double door
L2_START = (-70, -210)  # centre of a maze cell
HEAD_STAND = 140
HEAD_CROUCH = 106
DIRS = [(0, 1), (1, 0), (0, -1), (-1, 0)]  # facing 0/90/180/270 -> walking direction
# Volcanic temple: walls of dark basalt, a little warmer or cooler per level; Level 3 is black obsidian.
WALL_COLORS = [(0, 0, 0), (0.31, 0.25, 0.23), (0.28, 0.25, 0.25), (0.20, 0.19, 0.24), (0.33, 0.26, 0.21)]

MAZE_BASE = [(-400, -250, 24, 124, 0, 150),
     (-450, 0, 124, 24, 0, 150),
     (-400, -50, 24, 124, 0, 150),
     (-400, 250, 24, 124, 0, 150),
     (-300, -350, 24, 124, 0, 150),
     (-350, -200, 124, 24, 0, 150),
     (-300, -250, 24, 124, 0, 150),
     (-300, -150, 24, 124, 0, 150),
     (-300, -50, 24, 124, 0, 150),
     (-350, 100, 124, 24, 0, 150),
     (-300, 50, 24, 124, 0, 150),
     (-300, 450, 24, 124, 0, 150),
     (-250, -400, 124, 24, 0, 150),
     (-250, -300, 124, 24, 0, 150),
     (-200, -150, 24, 124, 0, 150),
     (-200, -50, 24, 124, 0, 150),
     (-250, 100, 124, 24, 0, 150),
     (-200, 250, 24, 124, 0, 150),
     (-200, 350, 24, 124, 0, 150),
     (-100, -450, 24, 124, 0, 150),
     (-150, -300, 124, 24, 0, 150),
     (-150, -200, 124, 24, 0, 150),
     (-100, -50, 24, 124, 0, 150),
     (-100, 50, 24, 124, 0, 150),
     (-100, 150, 24, 124, 0, 150),
     (-100, 250, 24, 124, 0, 150),
     (-100, 350, 24, 124, 0, 150),
     (-100, 450, 24, 124, 0, 150),
     (-50, -400, 124, 24, 0, 150),
     (-50, -300, 124, 24, 0, 150),
     (-50, -200, 124, 24, 0, 150),
     (0, -150, 24, 124, 0, 150),
     (-50, 0, 124, 24, 0, 150),
     (0, 50, 24, 124, 0, 150),
     (50, -400, 124, 24, 0, 150),
     (50, -300, 124, 24, 0, 150),
     (100, -250, 24, 124, 0, 150),
     (100, -150, 24, 124, 0, 150),
     (50, 0, 124, 24, 0, 150),
     (100, -50, 24, 124, 0, 150),
     (50, 200, 124, 24, 0, 150),
     (100, 150, 24, 124, 0, 150),
     (50, 300, 124, 24, 0, 150),
     (100, 250, 24, 124, 0, 150),
     (100, 350, 24, 124, 0, 150),
     (100, 450, 24, 124, 0, 150),
     (150, -400, 124, 24, 0, 150),
     (150, -300, 124, 24, 0, 150),
     (200, -250, 24, 124, 0, 150),
     (200, -150, 24, 124, 0, 150),
     (200, -50, 24, 124, 0, 150),
     (200, 50, 24, 124, 0, 150),
     (150, 200, 124, 24, 0, 150),
     (200, 350, 24, 124, 0, 150),
     (250, -300, 124, 24, 0, 150),
     (300, -350, 24, 124, 0, 150),
     (300, -150, 24, 124, 0, 150),
     (300, -50, 24, 124, 0, 150),
     (250, 100, 124, 24, 0, 150),
     (300, 150, 24, 124, 0, 150),
     (400, -350, 24, 124, 0, 150),
     (350, -200, 124, 24, 0, 150),
     (400, -250, 24, 124, 0, 150),
     (350, 0, 124, 24, 0, 150),
     (350, 100, 124, 24, 0, 150),
     (350, 300, 124, 24, 0, 150),
     (450, 200, 124, 24, 0, 150),
     (-400, -450, 24, 124, 0, 150),
     (-450, -400, 124, 24, 0, 150),
     (400, -450, 24, 124, 0, 150),
     (450, -400, 124, 24, 0, 150),
     (-400, 450, 24, 124, 0, 150),
     (-450, 400, 124, 24, 0, 150),
     (400, 450, 24, 124, 0, 150),
     (450, 400, 124, 24, 0, 150),
     (350, -400, 100, 24, 112, 142),
     (-350, -100, 100, 24, 112, 142),
     (100, 50, 24, 100, 112, 142),
     (350, 200, 100, 24, 112, 142),
     (-50, -100, 100, 24, 112, 142),
     (-200, -350, 24, 100, 112, 142),
     (-200, -250, 24, 100, 112, 142),
     (400, 350, 24, 100, 112, 142),
     (-250, 400, 100, 24, 112, 142)]


def scale_maze(base):
    # The old 100 unit maze, spread out: wall positions grow, walls keep their 24 unit thickness
    # and every wall/beam is as long as one cell (plus the thickness for walls).
    out = []
    scale = MAZE_CELL / 100.0
    for s in base:
        size = []
        for v in (s[2], s[3]):
            if v == 124:
                v = MAZE_CELL + 24
            elif v == 100:
                v = MAZE_CELL
            size.append(v)
        out.append((int(round(s[0] * scale)), int(round(s[1] * scale)), size[0], size[1], s[4], s[5]))
    return out


LEVEL_SOLIDS = [
    [],
    # Level 1: two low dividers split the entry hall into zones.
    [(-230, -170, 220, 24, 0, 110),
     (430, 40, 24, 200, 0, 110)],
    # Level 2: the same 10 x 10 maze, drawn with wider 140 unit cells (see scale_maze).
    scale_maze(MAZE_BASE),
    # Level 3, south to north: the boulder hall (x -90..90, y -700..-300) with a hiding alcove on
    # each side, a wall across the room with a low beam over the hall exit, then (open floor) the
    # spike strip and the chasm, then the blade wall with three gates, then the ghost arena.
    [(-102, -640, 24, 120, 0, 150), (-102, -390, 24, 180, 0, 150),
     (102, -570, 24, 260, 0, 150), (102, -320, 24, 40, 0, 150),
     (-165, -586, 102, 12, 0, 150), (-165, -474, 102, 12, 0, 150), (-216, -530, 12, 124, 0, 150),
     (165, -446, 102, 12, 0, 150), (165, -334, 102, 12, 0, 150), (216, -390, 12, 124, 0, 150),
     (-395, -300, 610, 24, 0, 150), (395, -300, 610, 24, 0, 150),
     (0, -300, 180, 24, 112, 142),
     (-540, BLADE_Y, 320, 24, 0, 150), (-150, BLADE_Y, 140, 24, 0, 150),
     (150, BLADE_Y, 140, 24, 0, 150), (540, BLADE_Y, 320, 24, 0, 150),
     (-300, BLADE_Y, 160, 24, 150, 182), (0, BLADE_Y, 160, 24, 150, 182), (300, BLADE_Y, 160, 24, 150, 182)],
    # Level 4: a treasure chamber with an entrance in the south wall.
    [(-250, 175, 24, 550, 0, 150), (330, 175, 24, 550, 0, 150), (40, 430, 604, 24, 0, 150),
     (-161, -100, 202, 24, 0, 150), (261, -100, 162, 24, 0, 150)],
]

# Things that stop the explorer but are drawn elsewhere (arch, door, gate, chest).
LEVEL_COLLIDERS = [
    [],
    [(-80, ARCH_Y, 32, 42, 0, 190), (80, ARCH_Y, 32, 42, 0, 190)],
    [(0, DOOR_Y, 190, 34, 0, 185)],
    [(-80, GATE_Y, 28, 35, 0, 190), (80, GATE_Y, 28, 35, 0, 190)],
    [(120, 130, 110, 84, 0, 100)],
]


def level_pillars(level):
    # Corner pillars, 80 units in from each corner of the level's room.
    p = ROOM_HALF[level] - 80
    return ((-p, -p), (-p, p), (p, -p), (p, p))


LEVEL_FLOORS = (0, 0, -220, -440, -660)
# Size 96 - 2 * PLAYER_R gives the pillars a 48 unit hit reach from their centre.
PILLAR_SOLIDS = [[(p[0], p[1], 96 - 2 * PLAYER_R, 96 - 2 * PLAYER_R, 0, 161) for p in level_pillars(i)] for i in range(5)]
# Everything that never moves, joined once instead of on every collision test.
LEVEL_BLOCKERS = [PILLAR_SOLIDS[i] + LEVEL_SOLIDS[i] + LEVEL_COLLIDERS[i] for i in range(5)]


def active_solids():
    solids = LEVEL_BLOCKERS[game_level]
    if game_level == 1:
        if not pot_broken:
            solids = solids + [(pot_x, pot_y, 76, 76, 0, 63)]
        if not secret_wall_open:
            solids = solids + [(0, 285, 185, 26, 0, 150)]
    if game_level == 3 and ghost_health > 0:
        solids = solids + [(0, GATE_Y, 132, 16, 0, 190)]  # the gate stays shut until the ghost is beaten
    return solids


def block_push_free(x, y, other_x, other_y):
    # Can a push block (72 wide) move to (x, y)? Stays on the room's tile grid, clear of walls,
    # the other block, the high block with its stairs and the explorer.
    if abs(x) > 400 or abs(y) > 400:
        return False
    for s in active_solids():
        if abs(x - s[0]) < s[2] / 2 + 36 and abs(y - s[1]) < s[3] / 2 + 36:
            return False
    for rect in ((other_x, other_y, 36), (high_block_x, high_block_y, 55), (player_x, player_y, PLAYER_R)):
        if abs(x - rect[0]) < rect[2] + 36 and abs(y - rect[1]) < rect[2] + 36:
            return False
    return not (abs(x - 185) < 80 + 36 and abs(y + 150) < 55 + 36)  # the stairs to the high block


def pushes(block_x, block_y):
    # E moves a block only from the floor, standing behind it in its lane and facing it.
    push = DIRS[player_angle // 90]
    ahead = (block_x - player_x) * push[0] + (block_y - player_y) * push[1]
    side = (block_x - player_x) * push[1] - (block_y - player_y) * push[0]
    return player_z == level_floor and 36 < ahead < 82 and abs(side) < 36 + PLAYER_R


# Stone stairs up to the high block: (id, centre x, centre y, half x, half y, top z). Each step is 16 higher.
STAIRS = [(5, 125, -150, 20, 55, 16), (6, 165, -150, 20, 55, 32), (7, 205, -150, 20, 55, 48), (8, 245, -150, 20, 55, 64)]


def level_surfaces():
    # Things the explorer can stand on: (id, centre x, centre y, half x, half y, top z).
    # The ids match standing_surface: 1 high block, 3/4 push blocks, 5 to 8 the stairs.
    if game_level != 1:
        return []
    return [(1, high_block_x, high_block_y, 55, 55, 80),
            (3, block_a_x, block_a_y, 36, 36, 84),
            (4, block_b_x, block_b_y, 36, 36, 84)] + STAIRS


def body_hits(x, y, head):
    # How deep an explorer with this head height at (x, y) overlaps pillars, walls, beams and blocks.
    # 0 means free; any overlap is > 0, so it also works as True/False.
    feet = player_z - level_floor
    depth = 0
    for s in active_solids():
        if s[4] < feet + head and abs(x - s[0]) < s[2] / 2 + PLAYER_R and abs(y - s[1]) < s[3] / 2 + PLAYER_R:
            depth += min(s[2] / 2 + PLAYER_R - abs(x - s[0]), s[3] / 2 + PLAYER_R - abs(y - s[1]))
    for s in level_surfaces():
        if feet < s[5] - 6 and abs(x - s[1]) < s[3] + PLAYER_R and abs(y - s[2]) < s[4] + PLAYER_R:
            depth += min(s[3] + PLAYER_R - abs(x - s[1]), s[4] + PLAYER_R - abs(y - s[2]))
    return depth


def move_blocked(x, y):
    if abs(x) > ROOM_HALF[game_level] or abs(y) > ROOM_HALF[game_level]:
        return 10000  # deeper than any overlap: never walk out of the room
    return body_hits(x, y, HEAD_CROUCH if player_crouched else HEAD_STAND)


def step_up(x, y):
    # Stairs: a surface at most 20 units above the explorer's feet is walked onto instead of blocking.
    # Returns (surface id, top z) of the highest such step at (x, y), or None.
    feet = player_z - level_floor
    best = None
    for s in level_surfaces():
        if 0 < s[5] - feet <= 20 and abs(x - s[1]) < s[3] + PLAYER_R and abs(y - s[2]) < s[4] + PLAYER_R:
            if best is None or s[5] > best[1]:
                best = (s[0], s[5])
    return best


def maze_path(x, y):
    # Level 2 Q cheat: cell centres of the shortest way from (x, y) to the door, found by a
    # breadth-first search over the maze cells. Beams do not block: the explorer crouches.
    def cell(i, j):
        return (-ROOM_HALF[2] + MAZE_CELL // 2 + MAZE_CELL * i, -ROOM_HALF[2] + MAZE_CELL // 2 + MAZE_CELL * j)

    def open_between(a, b):
        mid_x = (a[0] + b[0]) / 2
        mid_y = (a[1] + b[1]) / 2
        for s in LEVEL_SOLIDS[2]:
            if s[4] == 0 and abs(mid_x - s[0]) < s[2] / 2 and abs(mid_y - s[1]) < s[3] / 2:
                return False
        return True

    start = (min(9, max(0, int((x + ROOM_HALF[2]) // MAZE_CELL))), min(9, max(0, int((y + ROOM_HALF[2]) // MAZE_CELL))))
    came_from = {start: None}
    queue = [start]
    for here in queue:  # the list grows while it is walked: a plain FIFO queue
        if here[0] in (4, 5) and here[1] >= 8:  # the two cells in front of the door
            path = []
            while here is not None:
                path.append(cell(*here))
                here = came_from[here]
            return path[::-1]
        for d in DIRS:
            there = (here[0] + d[0], here[1] + d[1])
            if 0 <= there[0] < 10 and 0 <= there[1] < 10 and there not in came_from \
                    and open_between(cell(*here), cell(*there)):
                came_from[there] = here
                queue.append(there)
    return []


# Checkpoint runes on the floor of every level: walking over one makes it the place R (and a hit) returns to.
# Level 2's runes sit on the shortest maze route, a third and two thirds of the way to the door.
MAZE_ROUTE = maze_path(L2_START[0], L2_START[1])
LEVEL_CHECKPOINTS = [
    [],
    [(-300, -430), (0, 110), (230, -320)],
    [L2_START, MAZE_ROUTE[len(MAZE_ROUTE) // 3], MAZE_ROUTE[len(MAZE_ROUTE) * 2 // 3]],
    [(-160, -530), (-300, -262), (0, -70), (0, 262), (0, 420)],  # alcove, before spikes, chasm, blades, arena
    [(-300, -430), (40, 20)],
]


def toward_zero(value, step):
    # One easing step: value moves step closer to 0, never past it.
    if value > 0:
        return max(0, value - step)
    return min(0, value + step)


def blend_direction(facing, visual):
    # Walking direction of facing (0..3), eased from the previous facing while visual != 0.
    # visual may cover several quick turns (up to 270); blend inside the 90 degree step it is in.
    if visual == 0:
        return DIRS[facing % 4]
    sign = 1 if visual > 0 else -1
    steps = abs(visual) // 90
    now = DIRS[(facing - sign * steps) % 4]
    before = DIRS[(facing - sign * (steps + 1)) % 4]
    t = (abs(visual) % 90) / 90.0
    return (now[0] * (1 - t) + before[0] * t, now[1] * (1 - t) + before[1] * t)


# ---------------------------------------------------------------------------
# Look of the rooms, pit, checkpoints, boulder and explorer (Rafi).
# The template has no lighting and no depth test, so the light is faked:
# every vertex gets a colour from a cool ambient light, the wall sconces and the
# explorer's torch, and only box faces turned to the camera are drawn.
# ---------------------------------------------------------------------------
def make_sconces(level):
    # Wall torches: 8 as before, plus one in the middle of the east and west walls in the bigger rooms.
    h = ROOM_HALF[level]
    s = int(h * 0.52)
    e = h + 22
    points = [(-s, -e), (s, -e), (-s, e), (s, e), (-e, -s), (-e, s), (e, -s), (e, s)]
    if h > 500:
        points += [(-e, 0), (e, 0)]
    return points


SCONCES_BY_LEVEL = [make_sconces(i) for i in range(5)]
FLICKER = [0, 1.5, 0.6, 2.2, 0.9, 1.8]
TORCH_LIT = (1.12, 1.0, 0.86)  # the explorer is always lit by the torch in their hand
sconce_glow = {}  # sconce light at a point never changes, so it is worked out once per point
frame_light = {}  # light() results of this frame: faces, columns and mortar rows share most points


def sin_deg(angle):
    # Bhaskara I's sine approximation (error < 0.002): the template has no math module.
    angle = angle % 360
    sign = 1
    if angle > 180:
        angle -= 180
        sign = -1
    return sign * 4 * angle * (180 - angle) / (40500 - angle * (180 - angle))


assert abs(sin_deg(30) - 0.5) < 0.01 and abs(sin_deg(90) - 1) < 0.01 and abs(sin_deg(270) + 1) < 0.01


def light(x, y):
    # Colour multiplier at (x, y): cool ambient + flickering wall sconces + the explorer's torch.
    key = (x, y)
    if key in frame_light:
        return frame_light[key]
    glow_key = (x, y, game_level)
    if glow_key not in sconce_glow:
        glow = 0
        for sconce in SCONCES_BY_LEVEL[game_level]:
            d2 = (x - sconce[0]) ** 2 + (y - sconce[1]) ** 2
            if d2 < 52900:
                glow += 1 - d2 / 52900
        sconce_glow[glow_key] = glow
    glow = sconce_glow[glow_key] * (0.9 + FLICKER[(frame_count // 5) % 6] * 0.05)
    torch = 0
    d2 = (x - player_x) ** 2 + (y - player_y) ** 2
    if d2 < 78400:
        torch = (1 - d2 / 78400) ** 2 * (0.94 + FLICKER[(frame_count // 3) % 6] * 0.03)
    tint = (0.74 + 0.55 * glow + 0.72 * torch,  # warm ambient: the glow of lava all around
            0.56 + 0.38 * glow + 0.54 * torch,
            0.52 + 0.16 * glow + 0.28 * torch)
    frame_light[key] = tint
    return tint


def vertex(x, y, z, color, shade, lit):
    tint = TORCH_LIT
    if lit:
        tint = light(x, y)
    glColor3f(color[0] * shade * tint[0], color[1] * shade * tint[1], color[2] * shade * tint[2])
    glVertex3f(x, y, z)


def face_vertex(along_x, fixed, u, z, color, shade, lit):
    # A point on an upright face: along_x -> the plane y = fixed, u is x; else the plane x = fixed, u is y.
    if along_x:
        vertex(u, fixed, z, color, shade, lit)
    else:
        vertex(fixed, u, z, color, shade, lit)


def stone_face(along_x, fixed, u0, u1, z0, z1, color, shade, lit, courses):
    # One upright face, darker at its foot. Cut into ~100 unit columns so the torch can light part of a long wall.
    steps = int((u1 - u0) // 100) + 1
    for i in range(steps):
        a = u0 + (u1 - u0) * i / steps
        b = u0 + (u1 - u0) * (i + 1) / steps
        face_vertex(along_x, fixed, a, z0, color, shade * 0.7, lit)
        face_vertex(along_x, fixed, b, z0, color, shade * 0.7, lit)
        face_vertex(along_x, fixed, b, z1, color, shade, lit)
        face_vertex(along_x, fixed, a, z1, color, shade, lit)
    if not courses:
        return
    # Masonry: dark mortar lines between courses of stone, joints staggered like brickwork.
    row = 0
    z = z0
    while z < z1 - 8:
        top = min(z + 45, z1)
        dark = shade * (0.7 + 0.3 * (z - z0) / (z1 - z0)) * 0.55
        if z > z0:
            for i in range(steps):
                mortar_quad(along_x, fixed, u0 + (u1 - u0) * i / steps, u0 + (u1 - u0) * (i + 1) / steps,
                            z - 1.2, z + 1.2, color, dark, lit)
        joint = u0 + 55 + (row % 2) * 55
        while joint < u1 - 10:
            mortar_quad(along_x, fixed, joint - 1.2, joint + 1.2, z, top, color, dark, lit)
            joint += 110
        row += 1
        z += 45


def mortar_quad(along_x, fixed, a, b, z0, z1, color, shade, lit):
    # A thin flat-coloured strip on a face: one light sample is enough and keeps the frame rate up.
    tint = TORCH_LIT
    if lit:
        if along_x:
            tint = light(a, fixed)
        else:
            tint = light(fixed, a)
    glColor3f(color[0] * shade * tint[0], color[1] * shade * tint[1], color[2] * shade * tint[2])
    if along_x:
        glVertex3f(a, fixed, z0)
        glVertex3f(b, fixed, z0)
        glVertex3f(b, fixed, z1)
        glVertex3f(a, fixed, z1)
    else:
        glVertex3f(fixed, a, z0)
        glVertex3f(fixed, b, z0)
        glVertex3f(fixed, b, z1)
        glVertex3f(fixed, a, z1)


def shade_box(cx, cy, z0, sx, sy, sz, color, cam, lit=True, courses=False):
    # A box like glutSolidCube, but each face has its own light (top brightest) and only the faces
    # turned to cam are drawn: with no depth test a back face would paint over a front one.
    x0 = cx - sx / 2
    x1 = cx + sx / 2
    y0 = cy - sy / 2
    y1 = cy + sy / 2
    z1 = z0 + sz
    glBegin(GL_QUADS)
    if cam[1] < y0:
        stone_face(True, y0, x0, x1, z0, z1, color, 0.80, lit, courses)
    if cam[1] > y1:
        stone_face(True, y1, x0, x1, z0, z1, color, 0.92, lit, courses)
    if cam[0] < x0:
        stone_face(False, x0, y0, y1, z0, z1, color, 0.86, lit, courses)
    if cam[0] > x1:
        stone_face(False, x1, y0, y1, z0, z1, color, 0.72, lit, courses)
    if cam[2] > z1:
        steps_x = int(sx // 100) + 1
        steps_y = int(sy // 100) + 1
        for i in range(steps_x):
            a = x0 + sx * i / steps_x
            b = x0 + sx * (i + 1) / steps_x
            for j in range(steps_y):
                c = y0 + sy * j / steps_y
                d = y0 + sy * (j + 1) / steps_y
                vertex(a, c, z1, color, 1.08, lit)
                vertex(b, c, z1, color, 1.08, lit)
                vertex(b, d, z1, color, 1.08, lit)
                vertex(a, d, z1, color, 1.08, lit)
    if cam[2] < z0:
        vertex(x0, y0, z0, color, 0.45, lit)
        vertex(x1, y0, z0, color, 0.45, lit)
        vertex(x1, y1, z0, color, 0.45, lit)
        vertex(x0, y1, z0, color, 0.45, lit)
    glEnd()


VOLCANIC_FLOOR = ((0.21, 0.18, 0.17), (0.26, 0.22, 0.20))  # basalt slabs; magma glows in the joints
DIAMOND_FLOOR = ((0.55, 0.82, 1.0), (0.68, 0.92, 1.0))  # Level 3: cut diamond slabs
FLOOR_COLORS = [None, VOLCANIC_FLOOR, ((0.20, 0.18, 0.18), (0.24, 0.22, 0.21)), DIAMOND_FLOOR,
                ((0.24, 0.19, 0.16), (0.29, 0.23, 0.18))]  # (even tile, odd tile) per level
MAGMA = (1.0, 0.36, 0.06)


def floor_tile_missing(tile_x, tile_y):
    # The Level 3 pit, and the Level 2 tiles that disappear one by one after the door trap.
    if game_level == 3 and CHASM_Y0 // 100 <= tile_y < CHASM_Y1 // 100:
        return True  # the chasm (the bridge over it is drawn on its own)
    if game_level == 2 and trap_tiles > 0 and -1 <= tile_x <= 0 and 4 <= tile_y <= 6:
        tile_number = (tile_x + 1) * 3 + (tile_y - 4)
        if tile_number < trap_tiles:
            return True
    return False


def over_hole(x, y):
    # Is (x, y) over open air? The Level 3 chasm (not its bridge) or a fallen Level 2 trap tile.
    if game_level == 3:
        return CHASM_Y0 < y < CHASM_Y1 and abs(x) > BRIDGE_HALF
    return floor_tile_missing(int(x // 100), int(y // 100))


# ========================= REALISTIC FLOOR ==========================
# The tiles have bevelled edges, grout, contact shadows against walls and pillars, and (close to
# the explorer) speckle, cracks, moss, stains and loose pebbles.
DETAIL_R2 = 400 ** 2  # only tiles this close to the explorer get the fine detail
floor_ao = {}  # contact shadow at a grid point never changes, so it is worked out once per point
floor_pebbles = []  # loose stones found while drawing the tiles; drawn right after them


def floor_occlusion(x, y):
    # How open the floor is at (x, y): 1 in the open, about 0.5 tucked against a wall or pillar foot.
    key = (x, y, game_level)
    if key in floor_ao:
        return floor_ao[key]
    half = ROOM_HALF[game_level]
    occlusion = 1 - 0.5 * max(0, 1 - max(0, half - max(abs(x), abs(y))) / 100.0)
    boxes = [(s[0], s[1], s[2] / 2, s[3] / 2) for s in LEVEL_SOLIDS[game_level] if s[4] == 0]
    for pillar_x, pillar_y in level_pillars(game_level):
        boxes.append((pillar_x, pillar_y, 36, 36))
    if game_level == 1:
        boxes.append((high_block_x, high_block_y, 55, 55))
        for step in STAIRS:
            boxes.append((step[1], step[2], step[3], step[4]))
    for box in boxes:
        gap_x = max(0, abs(x - box[0]) - box[2])
        gap_y = max(0, abs(y - box[1]) - box[3])
        if gap_x > 70 or gap_y > 70:
            continue
        gap = (gap_x * gap_x + gap_y * gap_y) ** 0.5
        occlusion = min(occlusion, 1 - 0.45 * max(0, 1 - gap / 70.0))
    floor_ao[key] = occlusion
    return occlusion


def floor_rect(x0, y0, x1, y1, r, g, b):
    glColor3f(r, g, b)
    glVertex3f(x0, y0, level_floor)
    glVertex3f(x1, y0, level_floor)
    glVertex3f(x1, y1, level_floor)
    glVertex3f(x0, y1, level_floor)


def floor_crack(ax, ay, bx, by, width, r, g, b):
    # A thin dark strip from (ax, ay) to (bx, by).
    dx = bx - ax
    dy = by - ay
    length = (dx * dx + dy * dy) ** 0.5
    if length < 0.5:
        return
    nx = -dy / length * width
    ny = dx / length * width
    glColor3f(r, g, b)
    glVertex3f(ax + nx, ay + ny, level_floor)
    glVertex3f(bx + nx, by + ny, level_floor)
    glVertex3f(bx - nx, by - ny, level_floor)
    glVertex3f(ax - nx, ay - ny, level_floor)


def floor_tile_detail(tile_x, tile_y, base, tone):
    # Fine detail on one 100 x 100 slab. Called inside the floor's glBegin(GL_QUADS).
    x0 = tile_x * 100
    y0 = tile_y * 100
    tint = light(x0 + 50, y0 + 50)
    if game_level == 3:
        diamond_tile_detail(tile_x, tile_y, x0, y0)
        return
    corner_ao = (floor_occlusion(x0, y0), floor_occlusion(x0 + 100, y0),
                 floor_occlusion(x0, y0 + 100), floor_occlusion(x0 + 100, y0 + 100))
    dark = min(corner_ao)
    ao = sum(corner_ao) / 4.0
    r = base[0] * tone * tint[0] * ao
    g = base[1] * tone * tint[1] * ao
    b = base[2] * tone * tint[2] * ao

    # Bevelled edges: the north and west lips catch the light, the south and east lips are in shade.
    for strip in ((3, 93, 97, 97, 1.22), (3, 3, 97, 7, 0.74), (3, 7, 7, 93, 1.12), (93, 7, 97, 93, 0.84)):
        floor_rect(x0 + strip[0], y0 + strip[1], x0 + strip[2], y0 + strip[3], r * strip[4], g * strip[4], b * strip[4])

    # Speckle: tiny lighter and darker grains in the stone.
    for n in range(6):
        sx = x0 + 6 + hash01(tile_x, tile_y, 20 + n) * 86
        sy = y0 + 6 + hash01(tile_x, tile_y, 40 + n) * 86
        size = 1.2 + hash01(tile_x, tile_y, 90 + n) * 2.2
        k = 1.3
        if n % 2 == 0:
            k = 0.6
        floor_rect(sx, sy, sx + size, sy + size, r * k, g * k, b * k)

    # Stains: scorch marks.
    if hash01(tile_x, tile_y, 13) < 0.14:
        sx = x0 + 12 + hash01(tile_x, tile_y, 14) * 40
        sy = y0 + 12 + hash01(tile_x, tile_y, 15) * 40
        floor_rect(sx, sy, sx + 30, sy + 22, r * 0.72, g * 0.72, b * 0.72)
        floor_rect(sx + 10, sy + 14, sx + 42, sy + 34, r * 0.8, g * 0.8, b * 0.8)

    # Ash and sulphur: grey-yellow crust that collects where the floor is shaded, along walls and pillars.
    if hash01(tile_x, tile_y, 11) < 0.10 + (1 - dark) * 0.7:
        mx = x0 + 8 + hash01(tile_x, tile_y, 12) * 40
        my = y0 + 8 + hash01(tile_x, tile_y, 16) * 40
        for blob in range(3):
            bw = 12 + hash01(tile_x, tile_y, 30 + blob) * 22
            bh = 10 + hash01(tile_x, tile_y, 33 + blob) * 18
            bx = mx + blob * 9
            by = my + (blob % 2) * 8
            floor_rect(bx, by, min(x0 + 96, bx + bw), min(y0 + 96, by + bh),
                       r * 0.5 + 0.20 * tint[0], g * 0.5 + 0.17 * tint[1], b * 0.5 + 0.06 * tint[2])

    # Cracks: a jagged line across the slab with magma glowing in it.
    if hash01(tile_x, tile_y, 7) < 0.3:
        heat = 0.55 + FLICKER[(frame_count // 7 + tile_x + tile_y) % 6] * 0.12
        px = x0 + 12 + hash01(tile_x, tile_y, 8) * 76
        py = y0 + 5
        for seg in range(5):
            nx = max(x0 + 5, min(x0 + 95, px + (hash01(tile_x, tile_y, 60 + seg) - 0.5) * 40))
            ny = min(y0 + 95, py + 17 + hash01(tile_x, tile_y, 70 + seg) * 6)
            floor_crack(px, py, nx, ny, 1.8 - seg * 0.25, MAGMA[0] * heat, MAGMA[1] * heat, MAGMA[2] * heat)
            px = nx
            py = ny

    # Loose pebbles (3D, drawn after the quads).
    if hash01(tile_x, tile_y, 17) < 0.09:
        floor_pebbles.append((x0 + 15 + hash01(tile_x, tile_y, 18) * 70,
                              y0 + 15 + hash01(tile_x, tile_y, 19) * 70,
                              3.5 + hash01(tile_x, tile_y, 21) * 4))


def diamond_tile_detail(tile_x, tile_y, x0, y0):
    # Close to the explorer the diamond sparkles: tiny four-pointed stars flash on and off in the facets.
    for n in range(3):
        phase = int(hash01(tile_x, tile_y, 80 + n) * 40)
        if (frame_count // 3 + phase) % 40 > 4:
            continue
        sx = x0 + 15 + hash01(tile_x, tile_y, 83 + n) * 70
        sy = y0 + 15 + hash01(tile_x, tile_y, 86 + n) * 70
        size = 5 + hash01(tile_x, tile_y, 89 + n) * 6
        floor_rect(sx - size, sy - 0.8, sx + size, sy + 0.8, 1.0, 1.0, 1.0)
        floor_rect(sx - 0.8, sy - size, sx + 0.8, sy + size, 1.0, 1.0, 1.0)
        floor_rect(sx - 2, sy - 2, sx + 2, sy + 2, 0.85, 0.97, 1.0)


def draw_floor():
    # Basalt slabs with magma glowing in the joints (Level 3: faceted diamond slabs with crystal seams);
    # each slab a different shade, darker where it meets a wall.
    # Corner light comes from the frame cache in light(), shared by the four tiles that meet there.
    colors = FLOOR_COLORS[game_level]
    diamond = game_level == 3
    del floor_pebbles[:]
    glBegin(GL_QUADS)
    half_tiles = ROOM_HALF[game_level] // 100
    for tile_x in range(-half_tiles, half_tiles):
        for tile_y in range(-half_tiles, half_tiles):
            if floor_tile_missing(tile_x, tile_y):
                continue
            base = colors[(tile_x + tile_y) % 2]
            shade = 1 + ((tile_x * 37 + tile_y * 61) % 5 - 2) * 0.035
            shade *= 0.9 + 0.2 * hash01(tile_x // 3, tile_y // 3, 1)  # broad light and dark patches of stone
            warm = hash01(tile_x, tile_y, 2) - 0.5  # some slabs a little warmer, some a little cooler
            base = (base[0] * (1 + warm * 0.10), base[1], base[2] * (1 - warm * 0.10))
            # Corners: (grid x, grid y, inset x, inset y, shade); the tile is lit brighter toward one corner.
            corners = ((tile_x, tile_y, 3, 3, 0.92), (tile_x + 1, tile_y, -3, 3, 1),
                       (tile_x + 1, tile_y + 1, -3, -3, 1.08), (tile_x, tile_y + 1, 3, -3, 1))
            # The joint between slabs: glowing magma on volcanic floors, bright crystal seams on diamond.
            for corner in corners:
                x = corner[0] * 100
                y = corner[1] * 100
                if diamond:
                    tint = light(x, y)
                    glColor3f(0.80 * tint[0], 0.92 * tint[1], 1.0 * tint[2])
                else:
                    heat = 0.45 + 0.55 * hash01(corner[0], corner[1], 61)
                    heat *= 0.85 + FLICKER[(frame_count // 8 + corner[0] * 3 + corner[1]) % 6] * 0.07
                    glColor3f(MAGMA[0] * heat, MAGMA[1] * heat, MAGMA[2] * heat)
                glVertex3f(x, y, level_floor)
            # The slab itself, inset 3 units from its joints.
            points = []
            for corner in corners:
                x = corner[0] * 100
                y = corner[1] * 100
                tint = light(x, y)
                k = shade * corner[4] * floor_occlusion(x, y)
                points.append((x + corner[2], y + corner[3],
                               (base[0] * k * tint[0], base[1] * k * tint[1], base[2] * k * tint[2])))
            if diamond:
                # A cut gem: four facets slope to a raised centre, each catching the light differently.
                mid = (sum(pt[2][0] for pt in points) / 4.0, sum(pt[2][1] for pt in points) / 4.0,
                       sum(pt[2][2] for pt in points) / 4.0)
                cx = tile_x * 100 + 50
                cy = tile_y * 100 + 50
                for i, facet in enumerate((0.82, 1.12, 1.25, 0.95)):
                    a = points[i]
                    b = points[(i + 1) % 4]
                    glColor3f(a[2][0] * facet, a[2][1] * facet, a[2][2] * facet)
                    glVertex3f(a[0], a[1], level_floor)
                    glColor3f(b[2][0] * facet, b[2][1] * facet, b[2][2] * facet)
                    glVertex3f(b[0], b[1], level_floor)
                    glColor3f(mid[0] * 1.3, mid[1] * 1.3, mid[2] * 1.3)
                    glVertex3f(cx, cy, level_floor)
                    glVertex3f(cx, cy, level_floor)
                # The flat table of the cut, brightest of all.
                glColor3f(min(1, mid[0] * 1.45), min(1, mid[1] * 1.45), min(1, mid[2] * 1.45))
                glVertex3f(cx, cy - 13, level_floor)
                glVertex3f(cx + 13, cy, level_floor)
                glVertex3f(cx, cy + 13, level_floor)
                glVertex3f(cx - 13, cy, level_floor)
            else:
                for pt in points:
                    glColor3f(pt[2][0], pt[2][1], pt[2][2])
                    glVertex3f(pt[0], pt[1], level_floor)
            if (tile_x * 100 + 50 - player_x) ** 2 + (tile_y * 100 + 50 - player_y) ** 2 < DETAIL_R2:
                floor_tile_detail(tile_x, tile_y, base, shade)
    glEnd()
    for pebble in floor_pebbles:
        shade_box(pebble[0], pebble[1], level_floor, pebble[2] * 1.6, pebble[2], pebble[2] * 0.7,
                  (0.14, 0.12, 0.12), camera_pos)  # glassy black obsidian chips


TORCH_HEIGHT = 115  # height of the explorer's torch flame above the floor: the light that throws shadows
SHADOW_REACH = 540  # things farther from the torch than this throw no torch shadow


def shadow_point(x, y, from_y):
    # Keep a shadow point inside the room and off the open chasm (a shadow cannot lie on air).
    half = ROOM_HALF[game_level] + 22
    x = max(-half, min(half, x))
    y = max(-half, min(half, y))
    if game_level == 3 and CHASM_Y0 < y < CHASM_Y1:
        y = CHASM_Y0 if from_y < (CHASM_Y0 + CHASM_Y1) / 2.0 else CHASM_Y1
    return x, y


def draw_box_shadow(cx, cy, hx, hy, height):
    # Shadow of an upright box (centre, half sizes, height) thrown by the torch onto the floor.
    # Each foot corner is pushed away from the light by as far as the box top would project
    # (point-light shadow), then the swept area is filled. Called inside glBegin(GL_QUADS).
    if abs(player_x - cx) < hx + 4 and abs(player_y - cy) < hy + 4:
        return  # standing on or in it: the light is above, no long shadow
    corners = ((cx - hx, cy - hy), (cx + hx, cy - hy), (cx + hx, cy + hy), (cx - hx, cy + hy))
    gap_x = max(0, abs(player_x - cx) - hx)
    gap_y = max(0, abs(player_y - cy) - hy)
    near = (gap_x * gap_x + gap_y * gap_y) ** 0.5
    if near > SHADOW_REACH:
        return
    fade = 1 - near / SHADOW_REACH
    cap = 280 * (0.35 + 0.65 * fade)
    far = []
    for corner in corners:
        dx = corner[0] - player_x
        dy = corner[1] - player_y
        d = max(1.0, (dx * dx + dy * dy) ** 0.5)
        if height >= TORCH_HEIGHT - 4:
            length = cap
        else:
            length = min(cap, height * d / (TORCH_HEIGHT - height))
        far.append(shadow_point(corner[0] + dx / d * length, corner[1] + dy / d * length, corner[1]))
    # Closer to the torch the shadow is deeper; far away it melts into the ambient dark.
    glColor3f(0.135 - 0.075 * fade, 0.115 - 0.065 * fade, 0.105 - 0.060 * fade)
    for i in range(4):
        j = (i + 1) % 4
        glVertex3f(corners[i][0], corners[i][1], level_floor + 0.3)
        glVertex3f(corners[j][0], corners[j][1], level_floor + 0.3)
        glVertex3f(far[j][0], far[j][1], level_floor + 0.3)
        glVertex3f(far[i][0], far[i][1], level_floor + 0.3)
    for point in far:
        glVertex3f(point[0], point[1], level_floor + 0.3)


def draw_cast_shadows():
    # Torch shadows of everything that stands on the floor: pillars, walls, blocks, pots, posts, the chest.
    glBegin(GL_QUADS)
    for pillar_x, pillar_y in level_pillars(game_level):
        draw_box_shadow(pillar_x, pillar_y, 40, 40, 161)
    for solid in LEVEL_SOLIDS[game_level]:
        if solid[4] == 0:
            draw_box_shadow(solid[0], solid[1], solid[2] / 2, solid[3] / 2, solid[5])
    if game_level == 1:
        if not pot_broken:
            draw_box_shadow(pot_x, pot_y, 32, 32, 63)
        draw_box_shadow(block_a_x, block_a_y, 36, 36, 84)
        draw_box_shadow(block_b_x, block_b_y, 36, 36, 84)
        draw_box_shadow(high_block_x, high_block_y, 55, 55, 80)
        for step in STAIRS:
            draw_box_shadow(step[1], step[2], step[3], step[4], step[5])
        if secret_wall_slide < 150:
            draw_box_shadow(0, 285, 92, 13, 150 - secret_wall_slide)
        for side_x in (-80, 80):
            draw_box_shadow(side_x, ARCH_Y, 16, 21, 30 + arch_rise)
    if game_level == 3:
        for side_x in (-80, 80):
            draw_box_shadow(side_x, GATE_Y, 14, 17, 190)
    if game_level == 4:
        draw_box_shadow(120, 130, 55, 40, 90)
    glEnd()


def draw_object_shadows():
    # Soft contact shadows under things that float or move: keys, the ghost, blades and fireballs.
    if game_level == 1:
        if pot_broken and not keys_found[0]:
            draw_ground_shadow(pot_x, pot_y, 13)
        if secret_wall_open and not keys_found[1]:
            draw_ground_shadow(0, 355, 13)
    if game_level == 3:
        if ghost_health > 0:
            draw_ground_shadow(ghost_x, ghost_y, 46 - ghost_bob * 0.25)
            if not ghost_awake:
                draw_sleep_runes()
        glBegin(GL_QUADS)
        glColor3f(0.08, 0.065, 0.06)
        for blade_x, blade_angle in zip(BLADE_XS, (blade1_angle, blade2_angle, blade3_angle)):
            # The blade swings around a pivot 175 up; its shadow slides across the gate below it.
            offset = sin_deg(blade_angle) * 113
            glVertex3f(blade_x + offset - 9, BLADE_Y - 55, level_floor + 0.4)
            glVertex3f(blade_x + offset + 9, BLADE_Y - 55, level_floor + 0.4)
            glVertex3f(blade_x + offset + 9, BLADE_Y + 55, level_floor + 0.4)
            glVertex3f(blade_x + offset - 9, BLADE_Y + 55, level_floor + 0.4)
        glEnd()
    for ball in fireballs:
        if not over_hole(ball[0], ball[1]):
            draw_ground_shadow(ball[0], ball[1], 10)


def draw_sleep_runes():
    # A ring of violet runes under the sleeping ghost: it cannot be hurt while they glow.
    pulse = abs(frame_count % 80 - 40) / 40.0
    glBegin(GL_QUADS)
    glColor3f(0.30 + 0.25 * pulse, 0.10 + 0.08 * pulse, 0.45 + 0.30 * pulse)
    for k in range(10):
        angle = k * 36 + frame_count * 0.5
        x = ghost_x + sin_deg(angle) * 78
        y = ghost_y + sin_deg(angle + 90) * 78
        glVertex3f(x, y - 9, level_floor + 0.6)
        glVertex3f(x + 9, y, level_floor + 0.6)
        glVertex3f(x, y + 9, level_floor + 0.6)
        glVertex3f(x - 9, y, level_floor + 0.6)
    glEnd()


BANNER_COLORS = [None, (0.46, 0.07, 0.07), (0.10, 0.16, 0.40), (0.26, 0.08, 0.32), (0.08, 0.28, 0.14)]


def draw_banners():
    # Cloth banners with gold trim hang on every wall between the sconces.
    half = ROOM_HALF[game_level]
    cloth = BANNER_COLORS[game_level]
    gold = (0.86, 0.68, 0.26)
    spot = int(half * 0.26)
    face = half + 20
    hang = (FLICKER[(frame_count // 9) % 6] - 1) * 0.6  # a slow draught stirs the cloth
    glBegin(GL_QUADS)
    for along_x, fixed, centre in ((True, -face, -spot), (True, -face, spot), (True, face, -spot), (True, face, spot),
                                   (False, -face, -spot), (False, -face, spot), (False, face, -spot), (False, face, spot)):
        top = level_floor + 162
        low = level_floor + 72
        for a, b, color, shade in ((centre - 30, centre + 30, gold, 0.9), (centre - 27, centre + 27, cloth, 1.0)):
            face_vertex(along_x, fixed, a, low, color, shade * 0.75, True)
            face_vertex(along_x, fixed, b, low, color, shade * 0.75, True)
            face_vertex(along_x, fixed, b, top, color, shade, True)
            face_vertex(along_x, fixed, a, top, color, shade, True)
            # Swallow-tail point under the banner (a quad with two corners together).
            face_vertex(along_x, fixed, a, low, color, shade * 0.75, True)
            face_vertex(along_x, fixed, b, low, color, shade * 0.75, True)
            face_vertex(along_x, fixed, centre + hang, low - (32 if color is gold else 28), color, shade * 0.6, True)
            face_vertex(along_x, fixed, centre + hang, low - (32 if color is gold else 28), color, shade * 0.6, True)
        # Gold emblem: a diamond with a dark eye in it.
        for size, color in ((17, gold), (7, (0.10, 0.06, 0.04))):
            face_vertex(along_x, fixed, centre, level_floor + 122 - size, color, 1.0, True)
            face_vertex(along_x, fixed, centre + size, level_floor + 122, color, 1.0, True)
            face_vertex(along_x, fixed, centre, level_floor + 122 + size, color, 1.0, True)
            face_vertex(along_x, fixed, centre - size, level_floor + 122, color, 1.0, True)
    glEnd()


rubble_by_level = {}


def make_rubble(level):
    # Fallen stones heaped along the foot of the outer walls: (x, y, size x, size y, height, shade).
    half = ROOM_HALF[level]
    stones = []
    for heap in range(16):
        side = heap % 4
        along = (hash01(heap, level, 51) * 2 - 1) * (half - 150)
        if side == 0 and abs(along) < 160:
            continue  # keep the Level 1 arch and the Level 4 door clear
        out = half - 24
        for k in range(3):
            jitter = (hash01(heap, k, 52) - 0.5) * 50
            inward = hash01(heap, k, 53) * 26
            size = 9 + hash01(heap, k, 54) * 15
            if side == 0:
                x, y = along + jitter, -out + inward
            elif side == 1:
                x, y = out - inward, along + jitter
            elif side == 2:
                x, y = along + jitter, out - inward
            else:
                x, y = -out + inward, along + jitter
            stones.append((x, y, size * 1.4, size, size * 0.7, 0.85 + hash01(heap, k, 55) * 0.3))
    return stones


def draw_rubble():
    if game_level not in (1, 4):
        return  # the maze and the trap hall have walls right against their outer walls
    if game_level not in rubble_by_level:
        rubble_by_level[game_level] = make_rubble(game_level)
    for stone in rubble_by_level[game_level]:
        shade = stone[5]
        shade_box(stone[0], stone[1], level_floor, stone[2], stone[3], stone[4],
                  (0.24 * shade, 0.21 * shade, 0.20 * shade), camera_pos)


def draw_pit_shaft():
    # The Level 3 chasm: a deep obsidian trench from wall to wall with a river of lava at the bottom.
    # Drawn before the floor: the floor then hides all of it except what shows through the opening.
    half = ROOM_HALF[3]
    bottom = level_floor - 230
    glBegin(GL_QUADS)
    rows = (CHASM_Y0, CHASM_Y0 + 50, CHASM_Y0 + 100, CHASM_Y0 + 150, CHASM_Y1)
    for x in range(-half, half, 100):
        for r in range(4):
            for corner_x, corner_y in ((x, rows[r]), (x + 100, rows[r]), (x + 100, rows[r + 1]), (x, rows[r + 1])):
                # Molten lava: bright veins slide along the river (the pattern moves with the frame count).
                flow = hash01((corner_x + frame_count * 2) // 50, corner_y // 50, 9)
                heat = 0.55 + 0.45 * flow
                if corner_y in (CHASM_Y0, CHASM_Y1):
                    heat *= 0.55  # cooler crust against the walls
                glColor3f(min(1.0, 1.05 * heat + 0.1), 0.32 * heat + 0.12 * flow, 0.04 * heat)
                glVertex3f(corner_x, corner_y, bottom)
    stone = (0.20, 0.18, 0.21)
    for fixed, visible in ((CHASM_Y1, camera_pos[1] < CHASM_Y1), (CHASM_Y0, camera_pos[1] > CHASM_Y0)):
        if not visible:
            continue
        for x in range(-half, half, 100):
            # Upper wall in the dark, lower wall lit red-orange by the lava below.
            for top, low, top_color, low_color in ((0, -90, (0.18, 0.16, 0.18), (0.26, 0.11, 0.06)),
                                                   (-90, -230, (0.26, 0.11, 0.06), (0.85, 0.30, 0.06))):
                glColor3f(low_color[0], low_color[1], low_color[2])
                glVertex3f(x, fixed, level_floor + low)
                glVertex3f(x + 100, fixed, level_floor + low)
                glColor3f(top_color[0], top_color[1], top_color[2])
                glVertex3f(x + 100, fixed, level_floor + top)
                glVertex3f(x, fixed, level_floor + top)
    glEnd()


def draw_pit_rim():
    # A scorched lip along both edges of the chasm (on the floor, so drawn after it).
    rim = (0.30, 0.22, 0.20)
    half = ROOM_HALF[3]
    glBegin(GL_QUADS)
    for y0, y1 in ((CHASM_Y0 - 12, CHASM_Y0), (CHASM_Y1, CHASM_Y1 + 12)):
        for x in range(-half, half, 100):
            vertex(x, y0, level_floor, rim, 1, True)
            vertex(x + 100, y0, level_floor, rim, 1, True)
            vertex(x + 100, y1, level_floor, rim, 0.8, True)
            vertex(x, y1, level_floor, rim, 0.8, True)
    glEnd()


SPIKE_XS = list(range(-660, 661, 60))
SPIKE_ROWS = (SPIKE_Y - 25, SPIKE_Y + 25)


def draw_spike_grate():
    # The iron plate the spikes come up through, from wall to wall. It glows red just before they rise.
    half = ROOM_HALF[3]
    warn = 70 <= spike_cycle <= 90
    iron = (0.27, 0.27, 0.30)
    if warn:
        iron = (0.70, 0.12, 0.10)
    glBegin(GL_QUADS)
    for x in range(-half, half, 100):
        vertex(x, SPIKE_Y - 50, level_floor, iron, 0.85, True)
        vertex(x + 100, SPIKE_Y - 50, level_floor, iron, 0.85, True)
        vertex(x + 100, SPIKE_Y + 50, level_floor, iron, 1.05, True)
        vertex(x, SPIKE_Y + 50, level_floor, iron, 1.05, True)
    for edge in (SPIKE_Y - 50, SPIKE_Y + 47):  # riveted edge bars
        for x in range(-half, half, 100):
            vertex(x, edge, level_floor, iron, 0.55, True)
            vertex(x + 100, edge, level_floor, iron, 0.55, True)
            vertex(x + 100, edge + 3, level_floor, iron, 0.55, True)
            vertex(x, edge + 3, level_floor, iron, 0.55, True)
    glColor3f(0.04, 0.04, 0.05)
    for row in SPIKE_ROWS:
        for x in SPIKE_XS:
            glVertex3f(x - 9, row - 9, level_floor)
            glVertex3f(x + 9, row - 9, level_floor)
            glVertex3f(x + 9, row + 9, level_floor)
            glVertex3f(x - 9, row + 9, level_floor)
    glEnd()


def draw_bridge():
    # The narrow stone bridge over the chasm, with rope rails on posts just outside its walkway.
    length = CHASM_Y1 - CHASM_Y0 + 24
    centre = (CHASM_Y0 + CHASM_Y1) / 2.0
    shade_box(0, centre, level_floor - 34, 2 * BRIDGE_HALF, length, 34, (0.46, 0.42, 0.36), camera_pos, True, True)
    glBegin(GL_QUADS)
    y = CHASM_Y0 - 12
    while y < CHASM_Y1 + 12:  # joints between the bridge slabs
        vertex(-BRIDGE_HALF, y, level_floor + 0.5, (0.46, 0.42, 0.36), 0.45, True)
        vertex(BRIDGE_HALF, y, level_floor + 0.5, (0.46, 0.42, 0.36), 0.45, True)
        vertex(BRIDGE_HALF, y + 2, level_floor + 0.5, (0.46, 0.42, 0.36), 0.45, True)
        vertex(-BRIDGE_HALF, y + 2, level_floor + 0.5, (0.46, 0.42, 0.36), 0.45, True)
        y += 28
    glEnd()
    wood = (0.40, 0.27, 0.14)
    rope = (0.58, 0.48, 0.30)
    # Far rail first, so the near one paints over it.
    sides = (-1, 1) if camera_pos[0] > 0 else (1, -1)
    for side in sides:
        post_x = side * (BRIDGE_HALF + 4)
        for post_y in (CHASM_Y0 - 6, centre, CHASM_Y1 + 6):
            shade_box(post_x, post_y, level_floor, 7, 7, 48, wood, camera_pos)
        shade_box(post_x, centre, level_floor + 40, 3, CHASM_Y1 - CHASM_Y0 + 12, 3, rope, camera_pos)
        shade_box(post_x, centre, level_floor + 22, 3, CHASM_Y1 - CHASM_Y0 + 12, 3, rope, camera_pos)


def draw_checkpoints():
    # Checkpoint runes on the floor of every level; the active one glows and pulses.
    pulse = abs(frame_count % 60 - 30) / 30.0
    glBegin(GL_QUADS)
    for spot in LEVEL_CHECKPOINTS[game_level]:
        x = spot[0]
        y = spot[1]
        vertex(x - 34, y - 34, level_floor, (0.20, 0.20, 0.23), 1, True)
        vertex(x + 34, y - 34, level_floor, (0.20, 0.20, 0.23), 1, True)
        vertex(x + 34, y + 34, level_floor, (0.20, 0.20, 0.23), 1, True)
        vertex(x - 34, y + 34, level_floor, (0.20, 0.20, 0.23), 1, True)
        if (x, y) == (checkpoint_x, checkpoint_y):
            outer = (0.25 + 0.2 * pulse, 0.75 + 0.2 * pulse, 0.85 + 0.15 * pulse)
            inner = (0.85, 1.0, 1.0)
        else:
            outer = (0.22, 0.34, 0.38)
            inner = (0.16, 0.22, 0.25)
        for size, color in ((28, outer), (13, inner)):
            glColor3f(color[0], color[1], color[2])
            glVertex3f(x, y - size, level_floor)
            glVertex3f(x + size, y, level_floor)
            glVertex3f(x, y + size, level_floor)
            glVertex3f(x - size, y, level_floor)
    glEnd()


def on_bridge():
    return game_level == 3 and CHASM_Y0 - 12 < player_y < CHASM_Y1 + 12 and abs(player_x) <= BRIDGE_HALF


def draw_ground_shadow(x, y, radius):
    # A soft dark disc on the floor: a squashed sphere, darker in the middle.
    glPushMatrix()
    glTranslatef(x, y, level_floor + 0.5)
    glScalef(1, 1, 0.01)
    glColor3f(0.10, 0.08, 0.07)
    gluSphere(quadric, radius, 16, 4)
    glColor3f(0.04, 0.03, 0.03)
    gluSphere(quadric, radius * 0.62, 16, 4)
    glPopMatrix()


def draw_sconces():
    # Bronze wall torches; their flames flicker and light the stone around them (see light()).
    bronze = (0.50, 0.36, 0.16)
    index = 0
    for sconce in SCONCES_BY_LEVEL[game_level]:
        index += 1
        sx = sconce[0]
        sy = sconce[1]
        if abs(sy) == ROOM_HALF[game_level] + 22:
            nx = 0
            ny = -1 if sy > 0 else 1
            shade_box(sx, sy + ny * 7, level_floor + 94, 14, 14, 22, bronze, camera_pos)
        else:
            nx = -1 if sx > 0 else 1
            ny = 0
            shade_box(sx + nx * 7, sy, level_floor + 94, 14, 14, 22, bronze, camera_pos)
        bx = sx + nx * 18
        by = sy + ny * 18
        glColor3f(0.30, 0.21, 0.09)
        glPushMatrix()
        glTranslatef(bx, by, level_floor + 108)
        gluCylinder(quadric, 4, 13, 12, 12, 1)
        flick = FLICKER[(frame_count // 3 + index * 2) % 6]
        glTranslatef(0, 0, 16)
        glColor3f(0.90, 0.28, 0.04)
        gluSphere(quadric, 9 + flick, 10, 8)
        glTranslatef(0, 0, 4)
        glColor3f(1.0, 0.60, 0.12)
        gluSphere(quadric, 6.5 + flick * 0.5, 10, 8)
        glTranslatef(0, 0, 8 + flick)
        gluSphere(quadric, 4, 8, 6)
        glTranslatef(0, 0, -9 - flick)
        glColor3f(1.0, 0.93, 0.62)
        gluSphere(quadric, 3.5, 8, 6)
        glPopMatrix()


# ===================== NIGHT SKY AND OUTER WORLD =====================
# Replaces the black cave. Sky box, stars, moon, far hills, a big outer ground, dunes and rocks.
# Drawn far to near (no depth test), centred on the camera so the sky never moves closer.
def hash01(a, b, salt):
    # Repeatable pseudo random number in 0..1 from two whole numbers (no random module needed).
    n = (a * 73856093) ^ (b * 19349663) ^ (salt * 83492791)
    n = (n ^ (n >> 13)) * 1274126177
    return ((n ^ (n >> 16)) % 10007) / 10007.0


scatter_seed = [20240613]


def scatter_random():
    # Tiny linear congruential generator: the same stars, hills and rocks on every run.
    scatter_seed[0] = (scatter_seed[0] * 1103515245 + 12345) % 2147483648
    return scatter_seed[0] / 2147483648.0


# The outside world is about twice as big as before: ground out to 7200 units, mountains beyond it.
WORLD_EDGE = 7200
STAR_DISTANCE = 7600
SKY_REACH = 9000
# Volcanic night: the low sky glows red from the lava, smoke darkens it higher up.
SKY_BANDS = ((-1500, (0.32, 0.12, 0.05)), (250, (0.32, 0.12, 0.05)), (1800, (0.17, 0.07, 0.05)),
             (4500, (0.06, 0.03, 0.03)), (9500, (0.012, 0.008, 0.01)))  # (height above the floor, colour)
FOG_COLOR = (0.32, 0.12, 0.05)  # the far ground fades into the red, smoky horizon haze
MOON_TINT = (1.0, 0.62, 0.52)  # everything outside is lit by a blood-red moon and the lava glow
MOON_DIRECTION = (-0.52, 0.62, 0.44)
OUTER_BASE = [None, (0.17, 0.14, 0.13), (0.16, 0.14, 0.14), (0.15, 0.13, 0.14), (0.18, 0.15, 0.13)]  # basalt plain
# Finer near the temple, coarser far away where the haze hides detail anyway.
OUTER_EDGES = [-7200, -5400, -4000, -3000, -2200, -1600, -1150, -800, -700, -350, 0, 350, 700, 800, 1150, 1600,
               2200, 3000, 4000, 5400, 7200]
outer_tiles = {}  # per level: the outer ground quads with their colours, built once


def make_stars():
    # About 420 stars as tiny quads on a huge sphere. Two in five crowd into a band: the Milky Way.
    stars = []
    band = (0.35, -0.55, 0.76)
    band_length = (band[0] ** 2 + band[1] ** 2 + band[2] ** 2) ** 0.5
    band = (band[0] / band_length, band[1] / band_length, band[2] / band_length)
    count = 0
    while len(stars) < 420:
        count += 1
        x = scatter_random() * 2 - 1
        y = scatter_random() * 2 - 1
        z = scatter_random() * 2 - 1
        length2 = x * x + y * y + z * z
        if length2 > 1 or length2 < 0.04:
            continue
        length = length2 ** 0.5
        x /= length
        y /= length
        z /= length
        if count % 5 < 2:
            along = x * band[0] + y * band[1] + z * band[2]
            x -= band[0] * along * 0.9
            y -= band[1] * along * 0.9
            z -= band[2] * along * 0.9
            length = (x * x + y * y + z * z) ** 0.5
            if length < 0.05:
                continue
            x /= length
            y /= length
            z /= length
        flat = (x * x + y * y) ** 0.5
        if z < 0.03 or flat < 0.05:
            continue  # below the horizon, or straight overhead where the sideways axis breaks down
        # Sideways (right) and upward (up) axes of the star's flat square, both across the line of sight.
        rx = y / flat
        ry = -x / flat
        ux = -x * z / flat
        uy = -y * z / flat
        uz = flat
        pick = scatter_random()
        if pick < 0.70:
            size = 9
            bright = 0.45 + scatter_random() * 0.30
        elif pick < 0.92:
            size = 13
            bright = 0.70 + scatter_random() * 0.20
        elif pick < 0.985:
            size = 19
            bright = 0.90 + scatter_random() * 0.10
        else:
            size = 28
            bright = 1.0
        tint = scatter_random()
        if tint < 0.55:
            color = (0.85, 0.92, 1.0)
        elif tint < 0.85:
            color = (1.0, 1.0, 1.0)
        elif tint < 0.95:
            color = (1.0, 0.92, 0.70)
        else:
            color = (1.0, 0.72, 0.55)
        corners = []
        for side, up in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            corners.append((x * STAR_DISTANCE + rx * size * side + ux * size * up,
                            y * STAR_DISTANCE + ry * size * side + uy * size * up,
                            z * STAR_DISTANCE + uz * size * up))
        stars.append((corners, (color[0] * bright, color[1] * bright, color[2] * bright)))
    return stars


def make_outer_mounds():
    # Cooled lava domes (big, low) and obsidian boulders (small) outside the temple: (x, y, rx, ry, height, is_rock).
    mounds = []
    while len(mounds) < 30:
        x = (scatter_random() * 2 - 1) * 4300
        y = (scatter_random() * 2 - 1) * 4300
        if max(abs(x), abs(y)) < 1200:
            continue
        mounds.append((x, y, 280 + scatter_random() * 320, 220 + scatter_random() * 260, 45 + scatter_random() * 70, False))
    while len(mounds) < 80:
        x = (scatter_random() * 2 - 1) * 4200
        y = (scatter_random() * 2 - 1) * 4200
        if max(abs(x), abs(y)) < 950:
            continue
        size = 22 + scatter_random() * 60
        mounds.append((x, y, size * 1.3, size, size * 0.7, True))
    return mounds


def make_trees():
    # Burnt, dead trees standing on the plain: (x, y, height, lean, branch turn).
    trees = []
    while len(trees) < 22:
        x = (scatter_random() * 2 - 1) * 4800
        y = (scatter_random() * 2 - 1) * 4800
        if max(abs(x), abs(y)) < 1100:
            continue
        trees.append((x, y, 170 + scatter_random() * 190, (scatter_random() - 0.5) * 18, scatter_random() * 360))
    return trees


STARS = make_stars()
OUTER_MOUNDS = make_outer_mounds()
TREES = make_trees()


def ground_noise(x, y):
    # Smooth value noise: random values on a 250 unit grid, blended between the grid points.
    gx = int(x // 250)
    gy = int(y // 250)
    fx = (x - gx * 250) / 250.0
    fy = (y - gy * 250) / 250.0
    fx = fx * fx * (3 - 2 * fx)
    fy = fy * fy * (3 - 2 * fy)
    a = hash01(gx, gy, 3)
    b = hash01(gx + 1, gy, 3)
    c = hash01(gx, gy + 1, 3)
    d = hash01(gx + 1, gy + 1, 3)
    top = a + (b - a) * fx
    bottom = c + (d - c) * fx
    return top + (bottom - top) * fy


def fog_amount(x, y):
    # 0 near the temple, 1 at the edge of the world: the ground melts into the haze.
    far = max(abs(x), abs(y)) / float(WORLD_EDGE - 400)
    return min(1.0, far * far * 1.15)


def outer_color(level, x, y):
    # Black basalt plain, lighter where ash has settled, glowing where lava seeps through the crust.
    base = OUTER_BASE[level]
    noise = ground_noise(x, y) * 0.65 + ground_noise(x * 2 + 5, y * 2 + 9) * 0.35
    tone = 0.5 + 0.9 * noise
    seep = max(0.0, ground_noise(x * 0.7 + 311, y * 0.7 - 173) - 0.68) / 0.32
    fog = fog_amount(x, y)
    color = []
    for i in range(3):
        c = base[i] * MOON_TINT[i] * tone + MAGMA[i] * seep * 0.9
        color.append(c + (FOG_COLOR[i] - c) * fog)
    return color


# ======================= VOLCANIC MOUNTAIN RANGE =======================
# A ring of jagged mountains all around the plain, built once as a height-field mesh of quads
# (rings of points from 9600 in to 5000 units from the temple, every 4 degrees). Heights come from
# ridged noise, four volcanoes rise above the rest, every vertex gets its colour from the slope
# (lit by the red moon), the height (black basalt low, grey ash on the peaks), lava flowing down
# the volcano flanks, and the red haze that grows with distance.
MOUNTAIN_RADII = (9600, 9000, 8400, 7800, 7200, 6700, 6200, 5800, 5400, 5000)  # far to near
MOUNTAIN_STEP = 4  # degrees between mesh columns
VOLCANOES = ((32, 7700, 3600), (128, 8200, 4200), (212, 7400, 3300), (298, 8000, 3900))  # (angle, distance, height)


def polar(angle, radius):
    return sin_deg(angle + 90) * radius, sin_deg(angle) * radius


VOLCANO_SPOTS = [polar(v[0], v[1]) + (v[2],) for v in VOLCANOES]


def ridged(value):
    # Ridged noise: sharp crests where the smooth noise crosses its middle.
    return 1 - abs(2 * value - 1)


def mountain_height(x, y):
    # Height above the plain at (x, y), and how much lava glows there (0..1).
    r = (x * x + y * y) ** 0.5
    rise = max(0.0, min(1.0, (r - 5000) / 1900.0))
    rise = rise * rise * (3 - 2 * rise)
    big = ridged(ground_noise(x / 3.4 + 1000, y / 3.4 - 2000))
    mid = ridged(ground_noise(x / 1.5 + 77, y / 1.5 - 41))
    fine = ground_noise(x * 0.8 + 13, y * 0.8 + 29)
    h = rise * (700 + 1700 * big * big + 650 * big * mid + 160 * fine)
    lava = 0.0
    for vx, vy, top in VOLCANO_SPOTS:
        d = ((x - vx) ** 2 + (y - vy) ** 2) ** 0.5
        if d > 3000:
            continue
        cone = (1 - d / 3000.0) ** 1.35 * top
        if d < 380:
            cone -= (1 - d / 380.0) ** 2 * 520  # the crater
            lava = max(lava, 1 - d / 380.0)
        if cone > h:
            h = cone + 60 * fine
        # Lava runs down the flanks in a few narrow tongues.
        if 250 < d < 2600:
            around = (x - vx) * 0.6 + (y - vy) * 0.8
            side = (x - vx) * 0.8 - (y - vy) * 0.6
            channel = sin_deg(side * 0.11 + around * 0.02 + vx * 0.01)
            if channel > 0.93:
                lava = max(lava, (channel - 0.93) / 0.07 * (1 - d / 2600.0) * 1.3)
    return h, min(1.0, lava)


MOON_LIGHT = (-0.52, 0.62, 0.44)


def mountain_vertex(angle, radius):
    x, y = polar(angle, radius)
    # Rough the rings up a little so the mesh does not look like a lathe.
    jitter = (hash01(angle, radius, 41) - 0.5) * 140
    x, y = polar(angle + (hash01(angle, radius, 42) - 0.5) * 1.5, radius + jitter)
    h, lava = mountain_height(x, y)
    hx = (mountain_height(x + 80, y)[0] - mountain_height(x - 80, y)[0]) / 160.0
    hy = (mountain_height(x, y + 80)[0] - mountain_height(x, y - 80)[0]) / 160.0
    length = (hx * hx + hy * hy + 1) ** 0.5
    nx, ny, nz = -hx / length, -hy / length, 1 / length
    ml = (MOON_LIGHT[0] ** 2 + MOON_LIGHT[1] ** 2 + MOON_LIGHT[2] ** 2) ** 0.5
    sun = max(0.0, (nx * MOON_LIGHT[0] + ny * MOON_LIGHT[1] + nz * MOON_LIGHT[2]) / ml)
    # Rock colour by height: black basalt, brown-red scree, grey ash on the high slopes.
    ash = max(0.0, min(1.0, (h - 1500) / 1300.0))
    rock = (0.13 + 0.05 * hash01(angle, radius, 43), 0.10, 0.095)
    rock = (rock[0] + (0.40 - rock[0]) * ash, rock[1] + (0.37 - rock[1]) * ash, rock[2] + (0.37 - rock[2]) * ash)
    steep = 1 - nz  # cliffs are darker: ash does not stay on them
    bright = (0.30 + 1.25 * sun) * (1 - 0.45 * steep)
    color = [rock[i] * MOON_TINT[i] * bright for i in range(3)]
    glow = max(0.0, 1 - h / 900.0) * 0.12  # the plain's lava glow lights the foot of the range
    color = [color[0] + glow, color[1] + glow * 0.35, color[2] + glow * 0.08]
    color = [color[i] * (1 - lava) + MAGMA[i] * lava * 1.1 for i in range(3)]
    fog = max(0.0, min(0.72, (radius - 4600) / 7000.0)) * (1 - lava * 0.6)
    color = [color[i] + (FOG_COLOR[i] - color[i]) * fog for i in range(3)]
    return (x, y, h - 30, color[0], color[1], color[2])


def build_mountains():
    # Rows of quads between neighbouring rings, farthest row first (painter's order from the middle).
    columns = list(range(0, 360, MOUNTAIN_STEP))
    rings = [[mountain_vertex(a, r) for a in columns] for r in MOUNTAIN_RADII]
    rows = []
    for k in range(len(rings) - 1):
        quads = []
        for c in range(len(columns)):
            n = (c + 1) % len(columns)
            quads.append((rings[k][c], rings[k][n], rings[k + 1][n], rings[k + 1][c]))
        rows.append(quads)
    return rows


MOUNTAINS = build_mountains()


def draw_mountains():
    glPushMatrix()
    glTranslatef(0, 0, level_floor)
    glBegin(GL_QUADS)
    for row in MOUNTAINS:
        for quad in row:
            for v in quad:
                glColor3f(v[3], v[4], v[5])
                glVertex3f(v[0], v[1], v[2])
    glEnd()
    glPopMatrix()


def draw_volcano_glow():
    # Behind each volcano the smoke above it is lit orange from below: nested spheres, dim and wide to bright.
    for vx, vy, top in VOLCANO_SPOTS:
        glPushMatrix()
        glTranslatef(vx * 1.08, vy * 1.08, level_floor + top * 0.95)
        glScalef(1, 1, 0.55)
        for radius, color in ((2700, (0.17, 0.07, 0.05)), (2300, (0.21, 0.08, 0.05)), (1950, (0.25, 0.09, 0.05)),
                              (1600, (0.30, 0.11, 0.05)), (1250, (0.35, 0.13, 0.05)), (900, (0.41, 0.15, 0.05))):
            glColor3f(color[0], color[1], color[2])
            gluSphere(quadric, radius, 18, 10)
        glPopMatrix()


def draw_volcano_tops():
    # Crater fire and a column of smoke rising and drifting from each volcano.
    flick = FLICKER[(frame_count // 4) % 6]
    for index, (vx, vy, top) in enumerate(VOLCANO_SPOTS):
        crater_z = level_floor + top - 380
        glPushMatrix()
        glTranslatef(vx, vy, crater_z)
        glScalef(1, 1, 0.35)
        glColor3f(0.95, 0.30, 0.05)
        gluSphere(quadric, 330 + flick * 12, 16, 8)
        glColor3f(1.0, 0.65, 0.18)
        gluSphere(quadric, 190 + flick * 10, 14, 8)
        glPopMatrix()
        # Smoke: each puff rises, swells, drifts with the wind and darkens; then a new one starts.
        for puff in range(9):
            life = ((frame_count + index * 97 + puff * 70) % 630) / 630.0
            rise = life * 3400
            drift = life * life * 2200
            size = 230 + life * 820
            shade = 0.20 - life * 0.12
            lit = max(0.0, 0.35 - life) * 0.9  # the lower smoke glows from the crater
            glColor3f(shade + lit, shade * 0.85 + lit * 0.35, shade * 0.8 + lit * 0.1)
            glPushMatrix()
            glTranslatef(vx + drift * 0.8, vy + drift * 0.3, crater_z + 250 + rise)
            glScalef(1, 1, 0.75)
            gluSphere(quadric, size, 12, 8)
            glPopMatrix()


def make_volcano_flows():
    # Three lava flows down the face of each volcano that looks toward the temple: strips that follow
    # the mountain surface from the crater rim to the foot, wandering a little as they go.
    flows = []
    for index, (vx, vy, top) in enumerate(VOLCANO_SPOTS):
        d = (vx * vx + vy * vy) ** 0.5
        for spread in (-28, 4, 31):
            line = []
            for k in range(24):
                dist = 360 + k * 95
                turn = spread + sin_deg(k * 40 + index * 70 + spread) * 9
                c = sin_deg(turn + 90)
                sn = sin_deg(turn)
                ox = -vx / d
                oy = -vy / d  # toward the temple
                x = vx + (ox * c - oy * sn) * dist
                y = vy + (ox * sn + oy * c) * dist
                line.append((x, y, mountain_height(x, y)[0] - 30 + 8))
            flows.append(line)
    return flows


VOLCANO_FLOWS = make_volcano_flows()


def draw_volcano_flows():
    glPushMatrix()
    glTranslatef(0, 0, level_floor)
    glBegin(GL_QUADS)
    for n, line in enumerate(VOLCANO_FLOWS):
        for k in range(len(line) - 1):
            a = line[k]
            b = line[k + 1]
            dx = b[0] - a[0]
            dy = b[1] - a[1]
            length = max(1.0, (dx * dx + dy * dy) ** 0.5)
            sx = -dy / length
            sy = dx / length
            cool = k / float(len(line))  # the lava cools and darkens on the way down
            pulse = hash01((k - frame_count // 4) // 3, n, 14)
            for w, color in ((70 - 30 * cool, (0.55 - 0.3 * cool, 0.14, 0.04)),
                             (32 - 14 * cool, (1.0 - 0.3 * cool, 0.45 + 0.2 * pulse - 0.2 * cool, 0.08))):
                glColor3f(color[0], color[1], color[2])
                glVertex3f(a[0] + sx * w, a[1] + sy * w, a[2])
                glVertex3f(b[0] + sx * w, b[1] + sy * w, b[2])
                glVertex3f(b[0] - sx * w, b[1] - sy * w, b[2])
                glVertex3f(a[0] - sx * w, a[1] - sy * w, a[2])
    glEnd()
    glPopMatrix()


# Lava rivers wind across the plain from the mountains toward the temple: (start angle, end angle, width).
LAVA_RIVERS = ((20, 55, 110), (118, 90, 90), (200, 230, 120), (285, 310, 95), (340, 15, 80))


def river_points(river):
    # Centre line from 5300 out down to 1150, curving from the start angle to the end angle, with bends.
    points = []
    for k in range(41):
        t = k / 40.0
        radius = 5300 - t * 4150
        sweep = (river[1] - river[0] + 540) % 360 - 180
        angle = river[0] + sweep * t + sin_deg(t * 720 + river[0]) * 6
        points.append(polar(angle, radius))
    return points


RIVER_LINES = [river_points(r) for r in LAVA_RIVERS]


def draw_lava_rivers():
    # Each river: a dark cooled crust on its banks, a glowing core, and brighter veins that flow along it.
    glBegin(GL_QUADS)
    for river, line in zip(LAVA_RIVERS, RIVER_LINES):
        for k in range(len(line) - 1):
            ax, ay = line[k]
            bx, by = line[k + 1]
            dx = bx - ax
            dy = by - ay
            length = max(1.0, (dx * dx + dy * dy) ** 0.5)
            sx = -dy / length
            sy = dx / length
            width = river[2] * (0.6 + 0.4 * k / 40.0)  # the river spreads out as it reaches the plain
            fog = fog_amount(ax, ay)
            flow = hash01((k * 7 - frame_count // 3) // 4, river[0], 12)  # bright pulses slide downstream
            for w, color in ((width * 1.5, (0.09, 0.05, 0.045)), (width, (0.80, 0.24, 0.04)),
                             (width * 0.45, (1.0, 0.55 + 0.25 * flow, 0.12 + 0.1 * flow))):
                c = [color[i] + (FOG_COLOR[i] - color[i]) * fog * 0.7 for i in range(3)]
                glColor3f(c[0], c[1], c[2])
                glVertex3f(ax + sx * w, ay + sy * w, level_floor + 0.5)
                glVertex3f(bx + sx * w, by + sy * w, level_floor + 0.5)
                glVertex3f(bx - sx * w, by - sy * w, level_floor + 0.5)
                glVertex3f(ax - sx * w, ay - sy * w, level_floor + 0.5)
    glEnd()


def make_lava_pools():
    pools = []
    while len(pools) < 12:
        x = (scatter_random() * 2 - 1) * 4200
        y = (scatter_random() * 2 - 1) * 4200
        if max(abs(x), abs(y)) < 1150:
            continue
        pools.append((x, y, 120 + scatter_random() * 220))
    return pools


LAVA_POOLS = make_lava_pools()


def draw_lava_pools():
    # Round lava pools: a black crust rim, the molten pool, a bright bubbling middle.
    for x, y, radius in LAVA_POOLS:
        fog = fog_amount(x, y) * 0.7
        bubble = FLICKER[(frame_count // 5 + int(x)) % 6]
        glPushMatrix()
        glTranslatef(x, y, level_floor + 1)
        glScalef(1, 1, 0.02)
        for size, color in ((1.25, (0.08, 0.05, 0.045)), (1.0, (0.85, 0.26, 0.04)), (0.55, (1.0, 0.58, 0.14))):
            c = [color[i] + (FOG_COLOR[i] - color[i]) * fog for i in range(3)]
            glColor3f(c[0], c[1], c[2])
            gluSphere(quadric, radius * size + bubble * 3, 18, 4)
        glPopMatrix()


def make_embers():
    return [(hash01(k, 1, 70) * 1800 - 900, hash01(k, 2, 70) * 1800 - 900, hash01(k, 3, 70), 0.6 + hash01(k, 4, 70))
            for k in range(70)]


EMBERS = make_embers()


def draw_embers():
    # Glowing embers and ash drifting up through the air around the explorer; each fades as it rises.
    for x, y, phase, speed in EMBERS:
        life = ((frame_count * speed * 0.004) + phase) % 1.0
        ex = player_x + x + sin_deg(frame_count * 2 * speed + phase * 360) * 25
        ey = player_y + y
        heat = 1 - life
        glColor3f(0.3 + 0.7 * heat, 0.08 + 0.42 * heat * heat, 0.02 + 0.06 * heat)
        glPushMatrix()
        glTranslatef(ex, ey, level_floor + 20 + life * 420)
        glutSolidCube(2.2 + 2 * heat)
        glPopMatrix()


def build_outer_tiles(level):
    # Quads over the whole outside world, except under the room itself (so the Level 3 pit stays open).
    half = ROOM_HALF[level]
    tiles = []
    for i in range(len(OUTER_EDGES) - 1):
        for j in range(len(OUTER_EDGES) - 1):
            x0 = OUTER_EDGES[i]
            x1 = OUTER_EDGES[i + 1]
            y0 = OUTER_EDGES[j]
            y1 = OUTER_EDGES[j + 1]
            if x0 >= -half and x1 <= half and y0 >= -half and y1 <= half:
                continue
            corners = []
            for corner in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
                color = outer_color(level, corner[0], corner[1])
                corners.append((corner[0], corner[1], color[0], color[1], color[2]))
            tiles.append(corners)
    return tiles


def draw_sky():
    # A box around the camera with a night gradient: hazy blue at the horizon, near black overhead.
    cx = camera_pos[0]
    cy = camera_pos[1]
    reach = SKY_REACH
    glBegin(GL_QUADS)
    for side in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)):
        ax = cx + side[0] * reach
        ay = cy + side[1] * reach
        bx = cx + side[2] * reach
        by = cy + side[3] * reach
        for band in range(len(SKY_BANDS) - 1):
            low = SKY_BANDS[band]
            high = SKY_BANDS[band + 1]
            glColor3f(low[1][0], low[1][1], low[1][2])
            glVertex3f(ax, ay, level_floor + low[0])
            glVertex3f(bx, by, level_floor + low[0])
            glColor3f(high[1][0], high[1][1], high[1][2])
            glVertex3f(bx, by, level_floor + high[0])
            glVertex3f(ax, ay, level_floor + high[0])
    top = SKY_BANDS[-1]
    glColor3f(top[1][0], top[1][1], top[1][2])
    glVertex3f(cx - reach, cy - reach, level_floor + top[0])
    glVertex3f(cx + reach, cy - reach, level_floor + top[0])
    glVertex3f(cx + reach, cy + reach, level_floor + top[0])
    glVertex3f(cx - reach, cy + reach, level_floor + top[0])
    glEnd()


def draw_stars():
    # The stars sit on a sphere around the camera and twinkle a little (same FLICKER table as the torches).
    glPushMatrix()
    glTranslatef(camera_pos[0], camera_pos[1], camera_pos[2])
    glBegin(GL_QUADS)
    index = 0
    for star in STARS:
        index += 1
        glow = 0.45 + FLICKER[(frame_count // 7 + index) % 6] * 0.07  # dimmed by the volcanic smoke
        glColor3f(star[1][0] * glow, star[1][1] * glow, star[1][2] * glow)
        for corner in star[0]:
            glVertex3f(corner[0], corner[1], corner[2])
    glEnd()
    glPopMatrix()


def draw_moon():
    # A pale moon with a soft glow (rings of spheres, each close to the sky colour behind it) and craters.
    dx = MOON_DIRECTION[0]
    dy = MOON_DIRECTION[1]
    dz = MOON_DIRECTION[2]
    length = (dx * dx + dy * dy + dz * dz) ** 0.5
    dx /= length
    dy /= length
    dz /= length
    flat = (dx * dx + dy * dy) ** 0.5
    rx = dy / flat  # right and up across the line of sight, as for the stars
    ry = -dx / flat
    ux = -dx * dz / flat
    uy = -dy * dz / flat
    uz = flat
    distance = 6800
    glPushMatrix()
    glTranslatef(camera_pos[0] + dx * distance, camera_pos[1] + dy * distance, camera_pos[2] + dz * distance)
    glScalef(1.85, 1.85, 1.85)  # same size on screen as before, now that the sky is farther away
    # A blood moon seen through ash: rings of spheres from the sky colour to the moon's own.
    for radius, color in ((760, (0.08, 0.04, 0.035)), (600, (0.12, 0.05, 0.04)), (460, (0.18, 0.07, 0.045)),
                          (340, (0.28, 0.10, 0.05)), (260, (0.48, 0.19, 0.09)), (215, (0.78, 0.40, 0.22))):
        glColor3f(color[0], color[1], color[2])
        gluSphere(quadric, radius, 20, 12)
    # A brighter sphere shifted up and left: the moon looks round instead of flat.
    glColor3f(0.90, 0.52, 0.32)
    glPushMatrix()
    glTranslatef(-rx * 26 + ux * 26, -ry * 26 + uy * 26, uz * 26)
    gluSphere(quadric, 186, 20, 12)
    glPopMatrix()
    glColor3f(0.62, 0.30, 0.17)
    for crater in ((-60, 40, 34), (50, 70, 24), (70, -30, 38), (-20, -80, 30), (-95, -35, 18), (10, 10, 14)):
        glPushMatrix()
        glTranslatef(rx * crater[0] + ux * crater[1] - dx * 190,
                     ry * crater[0] + uy * crater[1] - dy * 190,
                     uz * crater[1] - dz * 190)
        gluSphere(quadric, crater[2], 10, 8)
        glPopMatrix()
    glPopMatrix()


def draw_outer_ground():
    # The big ground all around the temple, patchy like sand and rock, fading into the haze far away.
    if game_level not in outer_tiles:
        outer_tiles[game_level] = build_outer_tiles(game_level)
    glBegin(GL_QUADS)
    for tile in outer_tiles[game_level]:
        for corner in tile:
            glColor3f(corner[2], corner[3], corner[4])
            glVertex3f(corner[0], corner[1], level_floor)
    glEnd()


def draw_mounds():
    # Dunes and boulders: a dark squashed sphere with a lighter one pushed toward the moon on its lit side.
    base = OUTER_BASE[game_level]
    by_distance = sorted(OUTER_MOUNDS, key=lambda m: -((m[0] - camera_pos[0]) ** 2 + (m[1] - camera_pos[1]) ** 2))
    for mound in by_distance:
        fog = fog_amount(mound[0], mound[1])
        if mound[5]:
            dark = (0.06, 0.05, 0.06)  # obsidian
            lit = (0.26, 0.17, 0.16)
        else:
            dark = (base[0] * MOON_TINT[0] * 0.7, base[1] * MOON_TINT[1] * 0.7, base[2] * MOON_TINT[2] * 0.7)
            lit = (base[0] * MOON_TINT[0] * 1.7, base[1] * MOON_TINT[1] * 1.7, base[2] * MOON_TINT[2] * 1.7)
        glPushMatrix()
        glTranslatef(mound[0], mound[1], level_floor)
        glScalef(mound[2], mound[3], mound[4])
        for step in range(2):
            color = dark
            if step == 1:
                color = lit
            glColor3f(color[0] + (FOG_COLOR[0] - color[0]) * fog,
                      color[1] + (FOG_COLOR[1] - color[1]) * fog,
                      color[2] + (FOG_COLOR[2] - color[2]) * fog)
            gluSphere(quadric, 1, 14, 8)
            glTranslatef(-0.16, 0.2, 0.1)
            glScalef(0.8, 0.8, 0.8)
        glPopMatrix()


def draw_trees():
    # Black dead trees: a leaning trunk, a few bare branches, a moonlit edge; far ones fade into the haze.
    by_distance = sorted(TREES, key=lambda t: -((t[0] - camera_pos[0]) ** 2 + (t[1] - camera_pos[1]) ** 2))
    for tree in by_distance:
        fog = fog_amount(tree[0], tree[1])
        bark = (0.07 + (FOG_COLOR[0] - 0.07) * fog, 0.065 + (FOG_COLOR[1] - 0.065) * fog,
                0.07 + (FOG_COLOR[2] - 0.07) * fog)
        glColor3f(bark[0], bark[1], bark[2])
        glPushMatrix()
        glTranslatef(tree[0], tree[1], level_floor)
        glRotatef(tree[4], 0, 0, 1)
        glRotatef(tree[3], 1, 0, 0)
        gluCylinder(quadric, 13, 5, tree[2], 7, 1)
        for branch in range(4):
            glPushMatrix()
            glTranslatef(0, 0, tree[2] * (0.45 + branch * 0.15))
            glRotatef(branch * 97, 0, 0, 1)
            glRotatef(48 + branch * 6, 1, 0, 0)
            gluCylinder(quadric, 4.5, 0.5, tree[2] * (0.42 - branch * 0.06), 5, 1)
            glPopMatrix()
        glPopMatrix()
        glPushMatrix()
        glTranslatef(tree[0], tree[1], level_floor + 0.5)
        glScalef(1, 1, 0.01)
        glColor3f(bark[0] * 0.8, bark[1] * 0.8, bark[2] * 0.8)
        gluSphere(quadric, 40, 10, 3)  # its dark foot on the sand
        glPopMatrix()


def draw_backdrop():
    # Everything outside the temple, far to near.
    draw_sky()
    draw_stars()
    draw_moon()
    draw_volcano_glow()
    draw_outer_ground()
    draw_mountains()
    draw_volcano_flows()
    draw_volcano_tops()
    draw_lava_rivers()
    draw_lava_pools()
    draw_mounds()
    draw_trees()


def draw_rooms():
    # Room layout (shared job): sky and outer world, pit shaft, floor, outer walls with sconces, pillars,
    # inner walls and beams. Drawn far to near: there is no depth test.
    frame_light.clear()  # the explorer and the torch flicker moved: light this frame afresh
    draw_backdrop()
    if game_level == 3:
        draw_pit_shaft()
    draw_floor()
    if game_level == 3:
        draw_pit_rim()
        draw_spike_grate()
    draw_cast_shadows()
    draw_checkpoints()
    draw_object_shadows()
    # The explorer's shadow shrinks as they rise; none over a hole (on the bridge it is drawn with the bridge).
    if (not first_person or game_won) and player_z >= level_floor and not on_bridge():
        if not over_hole(player_x, player_y):
            draw_ground_shadow(player_x, player_y, max(9, 24 - (player_z - level_floor) * 0.08))

    wall = WALL_COLORS[game_level]
    wall_top = level_floor + 180
    gold = (0.78, 0.60, 0.26)
    half = ROOM_HALF[game_level]
    for box in ((0, -half - 45, 2 * half + 100, 45), (0, half + 45, 2 * half + 100, 45),
                (-half - 45, 0, 45, 2 * half + 100), (half + 45, 0, 45, 2 * half + 100)):
        shade_box(box[0], box[1], level_floor, box[2], box[3], 180, wall, camera_pos, True, True)
    # Gold frieze along the top of each wall, facing into the room.
    glBegin(GL_QUADS)
    edge = half + 22.5
    for side in ((True, -edge, 0.92), (True, edge, 0.80), (False, -edge, 0.72), (False, edge, 0.86)):
        stone_face(side[0], side[1], -edge, edge, wall_top - 32, wall_top - 22, gold, side[2], True, False)
        # A dark stone skirting along the foot of every wall.
        stone_face(side[0], side[1], -edge, edge, level_floor, level_floor + 14, (0.26, 0.22, 0.17), side[2], True, False)
    glEnd()
    draw_banners()
    draw_sconces()
    draw_rubble()
    draw_blockers(False)


view_targets = []  # (x, y) of every object drawn this frame that a pillar, wall or beam can hide
draw_pass = 'near'  # draw_objects pass: 'list' records view_targets, 'far' hidden objects, 'near' the rest


def view_hidden(x, y):
    # Does a pillar, inner wall or beam stand between the camera and (x, y)?
    for pillar_x, pillar_y in level_pillars(game_level):
        if hides(pillar_x, pillar_y, 80, 80, x, y):
            return True
    for solid in LEVEL_SOLIDS[game_level]:
        if hides(solid[0], solid[1], solid[2], solid[3], x, y):
            return True
    return False


def shown(x, y):
    # Is the object at (x, y) drawn in this pass? With no depth test, objects hidden behind a
    # blocker are drawn before it ('far'), all others after it ('near').
    if draw_pass == 'list':
        view_targets.append((x, y))
        return False
    return view_hidden(x, y) == (draw_pass == 'far')


def shown_wide(x, y, half_width):
    # Like shown(), for a wide object (the Level 2 door). A pillar, wall or beam that hides ANY part of it
    # counts, so the whole door is then drawn before that blocker and the blocker paints over it.
    samples = [x + half_width * k / 3.0 for k in (-3, -2, -1, 0, 1, 2, 3)]
    if draw_pass == 'list':
        for sample in samples:
            view_targets.append((sample, y))
        return False
    hidden = False
    for sample in samples:
        if view_hidden(sample, y):
            hidden = True
    return hidden == (draw_pass == 'far')


def hides_target(cx, cy, sx, sy):
    for target in view_targets:
        if hides(cx, cy, sx, sy, target[0], target[1]):
            return True
    return False


def hides(cx, cy, sx, sy, tx, ty):
    # Does this box (centre, size) stand on the camera-to-(tx, ty) line, seen from above?
    # Slab test: clip the segment's 0..1 range to the box along x, then along y.
    t0 = 0.0
    t1 = 1.0
    for start, end, centre, half in ((camera_pos[0], tx, cx, sx / 2), (camera_pos[1], ty, cy, sy / 2)):
        d = end - start
        if d == 0:
            if abs(start - centre) >= half:
                return False
            continue
        a = (centre - half - start) / d
        b = (centre + half - start) / d
        t0 = max(t0, min(a, b))
        t1 = min(t1, max(a, b))
    return t0 < t1


def draw_blockers(in_front):
    # Pillars, inner walls and beams. With no depth test, the ones between the camera and an
    # object or the explorer (in_front=True) are drawn after the hidden objects instead of before.
    gold = (0.78, 0.60, 0.26)
    wall = WALL_COLORS[game_level]
    pillar = (0.36, 0.31, 0.29)  # basalt
    for pillar_x, pillar_y in level_pillars(game_level):
        if hides_target(pillar_x, pillar_y, 80, 80) != in_front:
            continue
        shade_box(pillar_x, pillar_y, level_floor, 72, 72, 14, (0.27, 0.23, 0.22), camera_pos)
        shade_box(pillar_x, pillar_y, level_floor + 14, 54, 54, 122, pillar, camera_pos, True, True)
        shade_box(pillar_x, pillar_y, level_floor + 136, 62, 62, 7, gold, camera_pos)
        shade_box(pillar_x, pillar_y, level_floor + 143, 80, 80, 18, (0.62, 0.52, 0.38), camera_pos)

    # Inner walls and low beams of this level's layout (same list the explorer collides with).
    inner = (wall[0] * 1.2, wall[1] * 1.2, wall[2] * 1.2)
    # Far to near from the camera, so a near maze wall paints over the ones behind it.
    by_distance = sorted(LEVEL_SOLIDS[game_level], key=lambda s: -((s[0] - camera_pos[0]) ** 2 + (s[1] - camera_pos[1]) ** 2))
    for solid in by_distance:
        if hides_target(solid[0], solid[1], solid[2], solid[3]) != in_front:
            continue
        if solid[4] > 0:
            shade_box(solid[0], solid[1], level_floor + solid[4], solid[2], solid[3], solid[5] - solid[4],
                      (0.50, 0.32, 0.15), camera_pos)
        else:
            shade_box(solid[0], solid[1], level_floor, solid[2], solid[3], solid[5], inner, camera_pos, True, True)


BOULDER_ROCKS = [(0, 48, 0, 20), (0, -48, 0, 18), (0, 0, 48, 22), (0, 0, -48, 19),
                 (0, 34, 34, 16), (0, -34, -34, 17), (30, 30, -26, 15), (-30, -26, 30, 18),
                 (34, -20, 26, 16), (-34, 20, -26, 15), (40, 0, 26, 17), (-40, 0, -26, 16),
                 (-30, 30, 26, 14), (30, -30, -26, 15)]


def draw_boulder():
    # Stone ball rolling south. Layered spheres shifted toward the camera fake round shading;
    # only the rocks on the camera side are drawn (the back ones would show through).
    center_z = level_floor + 52
    cam_x = camera_pos[0]
    cam_y = camera_pos[1] - boulder_y
    cam_z = camera_pos[2] - center_z
    draw_ground_shadow(0, boulder_y, 62)

    # Dust kicked up behind the ball: drawn first when it is behind the ball from the camera.
    dust_behind = cam_y < 0
    if dust_behind:
        draw_boulder_dust()

    reach = abs(cam_x) + abs(cam_y) + abs(cam_z) + 1
    to_x = cam_x / reach
    to_y = cam_y / reach
    to_z = cam_z / reach
    glPushMatrix()
    glTranslatef(0, boulder_y, center_z)
    for radius, push, color in ((52, 0, (0.22, 0.20, 0.18)), (47, 6, (0.36, 0.33, 0.29)),
                                (34, 16, (0.47, 0.43, 0.38)), (16, 32, (0.60, 0.56, 0.49))):
        glColor3f(color[0], color[1], color[2])
        glPushMatrix()
        glTranslatef(to_x * push, to_y * push, to_z * push + push * 0.4)
        gluSphere(quadric, radius, 18, 14)
        glPopMatrix()

    # Rolling south: turn by distance / radius (52), in degrees, top moving south.
    turn = (BOULDER_START_Y - boulder_y) * 1.1
    s = sin_deg(turn)
    c = sin_deg(turn + 90)
    glRotatef(turn, 1, 0, 0)
    index = 0
    for rock in BOULDER_ROCKS:
        index += 1
        world_y = rock[1] * c - rock[2] * s
        world_z = rock[1] * s + rock[2] * c
        facing = rock[0] * cam_x + world_y * cam_y + world_z * cam_z
        if facing <= 0:
            continue
        if index % 3 == 0:
            glColor3f(0.27, 0.31, 0.18)  # moss
        else:
            glColor3f(0.17 + (index % 2) * 0.05, 0.15 + (index % 2) * 0.05, 0.13 + (index % 2) * 0.04)
        glPushMatrix()
        glTranslatef(rock[0], rock[1], rock[2])
        glRotatef(index * 37, 1, 1, 0)
        glScalef(rock[3], rock[3] * 0.8, rock[3] * 0.6)
        glutSolidCube(1)
        glPopMatrix()
    glPopMatrix()

    if not dust_behind:
        draw_boulder_dust()


def draw_boulder_dust():
    # Each puff grows and fades toward the floor colour as it is left behind.
    for puff in range(4):
        size = 5 + (frame_count + puff * 6) % 12
        glColor3f(0.46 - size * 0.012, 0.42 - size * 0.011, 0.38 - size * 0.010)
        glPushMatrix()
        glTranslatef((puff % 3 - 1) * 26, boulder_y + 48 + puff * 12, level_floor + size * 0.6)
        gluSphere(quadric, size, 8, 6)
        glPopMatrix()


def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    glColor3f(1, 1, 1)
    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    gluOrtho2D(0, 1000, 0, 800)
    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))
    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)


def draw_shapes():
    # No depth test, so painter's order: blockers that hide nothing, objects hidden behind a
    # blocker, the blockers in front of them, then every object nothing hides.
    global draw_pass
    view_targets.clear()
    draw_pass = 'list'
    draw_objects()
    draw_rooms()
    draw_pass = 'far'
    draw_objects()
    draw_blockers(True)
    draw_pass = 'near'
    draw_objects()


def draw_objects():
    # Level 1 puzzle objects.
    if game_level == 1:
        # Pot with a key hidden inside.
        if not shown(pot_x, pot_y):
            pass
        elif not pot_broken:
            glColor3f(0.54, 0.22, 0.12)
            glPushMatrix()
            glTranslatef(pot_x, pot_y, level_floor + 5)
            gluCylinder(quadric, 28, 38, 55, 12, 2)
            glTranslatef(0, 0, 55)
            gluCylinder(quadric, 38, 30, 8, 12, 1)
            glPopMatrix()
        elif pot_piece_frames > 0:
            for piece in range(3):
                glColor3f(0.58, 0.27, 0.15)
                glPushMatrix()
                glTranslatef(pot_x + (piece - 1) * (pot_piece_frames % 45), pot_y + (piece - 1) * 18, level_floor + 20 + piece * 5)
                glRotatef(piece * 22 + frame_count, 0, 0, 1)
                glScalef(18, 12, 8)
                glutSolidCube(1)
                glPopMatrix()

        # Buttons and pushable blocks.
        for button_x in (-100, 100):
            if not shown(button_x, 200):
                continue
            glColor3f(0.70, 0.56, 0.20)
            glPushMatrix()
            glTranslatef(button_x, 200, level_floor + 7)
            glScalef(70, 70, 14)
            glutSolidCube(1)
            glPopMatrix()
        for object_index in range(2):
            if object_index == 0:
                object_x = block_a_x
                object_y = block_a_y
            else:
                object_x = block_b_x
                object_y = block_b_y
            if not shown(object_x, object_y):
                continue
            glColor3f(0.40, 0.33, 0.30)  # basalt push block
            glPushMatrix()
            glTranslatef(object_x, object_y, level_floor + 42)
            glScalef(72, 72, 84)
            glutSolidCube(1)
            glPopMatrix()

        # Secret wall slides upward when both blocks reach their buttons.
        if (not secret_wall_open or secret_wall_slide < 150) and shown(0, 285):
            glColor3f(0.27, 0.22, 0.21)
            glPushMatrix()
            glTranslatef(0, 285, level_floor + 80 + secret_wall_slide)
            glScalef(185, 26, 150)
            glutSolidCube(1)
            glPopMatrix()

        # High block and the stone stairs up to it (they replace the old blue moving slab).
        # Painter's order: the piece farthest from the camera is drawn first.
        pieces = [(high_block_x, high_block_y, 0)] + [(s[1], s[2], s[5]) for s in STAIRS]
        pieces.sort(key=lambda p: -((p[0] - camera_pos[0]) ** 2 + (p[1] - camera_pos[1]) ** 2))
        for piece in pieces:
            if not shown(piece[0], piece[1]):
                continue
            if piece[2] == 0:
                glColor3f(0.42, 0.34, 0.30)
                glPushMatrix()
                glTranslatef(high_block_x, high_block_y, level_floor + 40)
                glScalef(110, 110, 80)
                glutSolidCube(1)
                glPopMatrix()
            else:
                shade_box(piece[0], piece[1], level_floor, 40, 110, piece[2], (0.40, 0.33, 0.30), camera_pos, True, True)

        # Exit arch at the south side: low stubs until all 3 keys are found, then it rises.
        arch_height = 30 + arch_rise
        glColor3f(0.63, 0.51, 0.28)
        for side_x in (-80, 80):
            if not shown(side_x, ARCH_Y):
                continue
            glPushMatrix()
            glTranslatef(side_x, ARCH_Y, level_floor + arch_height / 2)
            glScalef(32, 42, arch_height)
            glutSolidCube(1)
            glPopMatrix()
        if shown(0, ARCH_Y):
            glColor3f(0.63, 0.51, 0.28)
            glPushMatrix()
            glTranslatef(0, ARCH_Y, level_floor + arch_height - 2)
            glScalef(190, 42, 28)
            glutSolidCube(1)
            glPopMatrix()

        # Three spinning golden keys.
        for key_index in range(3):
            show_key = False
            key_x = 0
            key_y = 0
            bob = abs(frame_count % 60 - 30) / 3.0  # keys float up and down
            key_z = level_floor + 80 + bob
            if key_index == 0 and pot_broken and not keys_found[0]:
                show_key = True
                key_x = pot_x
                key_y = pot_y
            if key_index == 1 and secret_wall_open and not keys_found[1]:
                show_key = True
                key_x = 0
                key_y = 355
            if key_index == 2 and not keys_found[2]:
                show_key = True
                key_x = high_block_x
                key_y = high_block_y
                key_z = level_floor + 112 + bob
            if show_key and shown(key_x, key_y):
                glColor3f(1.0, 0.79, 0.10)
                glPushMatrix()
                glTranslatef(key_x, key_y, key_z)
                glRotatef(frame_count * 4, 0, 0, 1)
                glPushMatrix()
                glScalef(25, 25, 25)
                glutSolidCube(1)
                glPopMatrix()
                glPushMatrix()
                glTranslatef(24, 0, 0)
                glScalef(48, 10, 10)
                glutSolidCube(1)
                glPopMatrix()
                glPushMatrix()
                glTranslatef(39, 9, 0)
                glScalef(9, 12, 10)
                glutSolidCube(1)
                glPopMatrix()
                glPopMatrix()
            if key_finder_frames > 0 and not keys_found[key_index]:
                if key_index == 0 and shown(pot_x, pot_y):
                    beam_x = pot_x
                    beam_y = pot_y
                    beam_z = level_floor
                    glColor3f(1.0, 0.92, 0.25)
                    glPushMatrix()
                    glTranslatef(beam_x, beam_y, beam_z)
                    gluCylinder(quadric, 8, 2, 185, 8, 1)
                    glPopMatrix()
                if key_index == 1 and shown(0, 355):
                    glColor3f(1.0, 0.92, 0.25)
                    glPushMatrix()
                    glTranslatef(0, 355, level_floor)
                    gluCylinder(quadric, 8, 2, 185, 8, 1)
                    glPopMatrix()
                if key_index == 2 and shown(high_block_x, high_block_y):
                    glColor3f(1.0, 0.92, 0.25)
                    glPushMatrix()
                    glTranslatef(high_block_x, high_block_y, level_floor)
                    gluCylinder(quadric, 8, 2, 205, 8, 1)
                    glPopMatrix()

    # Level 2 double door and its trap. It follows the same painter's order as every other object
    # (shown), so a maze wall standing between the camera and the door hides it.
    if game_level == 2:
        door_visible = shown_wide(0, DOOR_Y, 95)
        if draw_pass == 'near' and key_finder_frames > 0:
            # Q cheat: glowing stones along the way to the door (drawn last, so seen through walls).
            glColor3f(1.0, 0.92, 0.25)
            path = maze_path(player_x, player_y)
            for k in range(1, len(path)):
                for t in (0.0, 0.5):
                    glPushMatrix()
                    glTranslatef(path[k - 1][0] + (path[k][0] - path[k - 1][0]) * t,
                                 path[k - 1][1] + (path[k][1] - path[k - 1][1]) * t, level_floor + 6)
                    glScalef(14, 14, 8)
                    glutSolidCube(1)
                    glPopMatrix()
        if door_visible:
            # The wall behind the door first: with no depth test it would paint over the door.
            glColor3f(0.40, 0.40, 0.42)
            glPushMatrix()
            glTranslatef(0, DOOR_Y + 60, level_floor + 90)
            glScalef(260, 70, 180)
            glutSolidCube(1)
            glPopMatrix()
            # Door halves swing toward the explorer on hinges at their outer edges (x -91 and 91).
            swing = max(0, door_angle - 50)
            glColor3f(0.49, 0.37, 0.20)
            for hinge in (-1, 1):
                glPushMatrix()
                glTranslatef(hinge * 91, DOOR_Y, level_floor + 95)
                glRotatef(hinge * swing, 0, 0, 1)
                glTranslatef(-hinge * 43, 0, 0)
                glScalef(86, 30, 185)
                glutSolidCube(1)
                glPopMatrix()
            # Keyholes in the door (once the keys have flown in they glow).
            if door_angle <= 50 and not (door_opening and door_angle < 30):
                for hole_x in (-46, 0, 46):
                    if not door_opening:
                        glColor3f(0.10, 0.08, 0.05)
                    elif frame_count % 10 < 5:
                        glColor3f(1.0, 0.79, 0.10)
                    else:
                        glColor3f(1.0, 0.97, 0.60)
                    glPushMatrix()
                    glTranslatef(hole_x, DOOR_Y - 20, level_floor + 65)
                    glScalef(14, 12, 14)
                    glutSolidCube(1)
                    glPopMatrix()
        if draw_pass == 'near' and door_opening and door_angle < 30:
            # Using the door makes the 3 keys fly from the explorer into the keyholes.
            fly = door_angle / 30.0
            glColor3f(1.0, 0.79, 0.10)
            for hole_x in (-46, 0, 46):
                glPushMatrix()
                glTranslatef(player_x + (hole_x - player_x) * fly, player_y + (DOOR_Y - 20 - player_y) * fly,
                             player_z + 80 + (level_floor - 15 - player_z) * fly)
                glScalef(14, 12, 14)
                glutSolidCube(1)
                glPopMatrix()

    # Level 3: swinging blades, spike strip, boulder, and ghost boss.
    if game_level == 3:
        # The chasm bridge is an object too, so walls between it and the camera paint over it.
        if shown(0, (CHASM_Y0 + CHASM_Y1) / 2.0):
            draw_bridge()
            if on_bridge() and (not first_person or game_won):
                draw_ground_shadow(player_x, player_y, max(9, 24 - (player_z - level_floor) * 0.08))

        # Pendulum blades, one in each gate of the blade wall: iron rod, dark axe head, bright edge.
        for blade_x, blade_angle in zip(BLADE_XS, (blade1_angle, blade2_angle, blade3_angle)):
            if not shown(blade_x, BLADE_Y):
                continue
            glPushMatrix()
            glTranslatef(blade_x, BLADE_Y, level_floor + 175)
            glColor3f(0.30, 0.30, 0.33)
            glPushMatrix()
            glRotatef(90, 1, 0, 0)
            glTranslatef(0, 0, -14)
            gluCylinder(quadric, 6, 6, 28, 10, 1)  # the axle in the lintel
            glPopMatrix()
            glRotatef(blade_angle, 0, 1, 0)
            glTranslatef(0, 0, -95)
            glColor3f(0.36, 0.36, 0.39)
            gluCylinder(quadric, 5, 5, 125, 8, 1)
            glTranslatef(0, 0, -18)
            glColor3f(0.32, 0.33, 0.36)
            glPushMatrix()
            glScalef(18, 110, 14)
            glutSolidCube(1)
            glPopMatrix()
            glColor3f(0.86, 0.88, 0.92)  # honed cutting edge along the bottom
            glPushMatrix()
            glTranslatef(0, 0, -8)
            glScalef(8, 112, 4)
            glutSolidCube(1)
            glPopMatrix()
            glPopMatrix()

        # Spikes across the whole iron plate, two rows; they rise together.
        spike_height = 8
        if 90 <= spike_cycle <= 140:
            spike_height = 72
        for row in SPIKE_ROWS:
            for spike_x in SPIKE_XS:
                if not shown(spike_x, row):
                    continue
                glColor3f(0.64, 0.65, 0.67)
                glPushMatrix()
                glTranslatef(spike_x, row, level_floor + 1)
                gluCylinder(quadric, 9, 0, spike_height, 6, 1)
                glColor3f(0.86, 0.87, 0.90)
                glTranslatef(0, 0, spike_height * 0.55)
                gluCylinder(quadric, 9 * 0.45, 0, spike_height * 0.45, 6, 1)
                glPopMatrix()

        if boulder_active and shown(0, boulder_y):
            draw_boulder()

        if ghost_health > 0 and shown(ghost_x, ghost_y):
            # Darker, hooded-looking ghost with glowing eyes and a jagged lower cloak.
            glPushMatrix()
            glTranslatef(ghost_x, ghost_y, level_floor + 80 + ghost_bob)

            # Shadowy body and ragged cloak.
            glColor3f(0.10, 0.07, 0.17)
            gluSphere(quadric, 49, 16, 14)
            glPushMatrix()
            glRotatef(180, 1, 0, 0)
            gluCylinder(quadric, 39, 4, 78, 12, 3)
            glPopMatrix()

            # Hood and pale, unsettling face.
            glColor3f(0.035, 0.025, 0.065)
            glPushMatrix()
            glTranslatef(0, 0, 42)
            gluSphere(quadric, 39, 16, 14)
            glColor3f(0.48, 0.48, 0.55)
            glTranslatef(0, -17, -2)
            glScalef(0.78, 0.42, 0.88)
            gluSphere(quadric, 31, 14, 12)
            glPopMatrix()

            # Two sharp horns emerging from the hood.
            glColor3f(0.055, 0.035, 0.075)
            glPushMatrix()
            glTranslatef(-24, -2, 68)
            glRotatef(-22, 0, 1, 0)
            gluCylinder(quadric, 10, 0, 38, 8, 2)
            glPopMatrix()
            glPushMatrix()
            glTranslatef(24, -2, 68)
            glRotatef(22, 0, 1, 0)
            gluCylinder(quadric, 10, 0, 38, 8, 2)
            glPopMatrix()

            # Bright red eyes; they become more intense as the boss weakens. Dim embers while it sleeps.
            if not ghost_awake:
                glColor3f(0.30, 0.04, 0.03)
            elif ghost_health <= 3:
                glColor3f(1.0, 0.02, 0.02)
            else:
                glColor3f(0.95, 0.08, 0.025)
            glPushMatrix()
            glTranslatef(-13, -29, 47)
            glScalef(1.0, 0.55, 1.45)
            gluSphere(quadric, 7, 10, 8)
            glPopMatrix()
            glPushMatrix()
            glTranslatef(13, -29, 47)
            glScalef(1.0, 0.55, 1.45)
            gluSphere(quadric, 7, 10, 8)
            glPopMatrix()

            # Black, open mouth.
            glColor3f(0.015, 0.005, 0.015)
            glPushMatrix()
            glTranslatef(0, -29, 28)
            glScalef(0.72, 0.35, 1.35)
            gluSphere(quadric, 9, 10, 10)
            glPopMatrix()

            # Long, crooked arms and pointed claws.
            glColor3f(0.075, 0.045, 0.12)
            for arm_side in (-1, 1):
                glPushMatrix()
                glTranslatef(arm_side * 38, 0, 12)
                glRotatef(arm_side * -24, 0, 1, 0)
                glRotatef(arm_side * 18, 1, 0, 0)
                gluCylinder(quadric, 10, 5, 62, 8, 2)
                glTranslatef(0, 0, 62)
                glColor3f(0.55, 0.52, 0.60)
                gluCylinder(quadric, 6, 0, 24, 7, 2)
                glPopMatrix()
                glColor3f(0.075, 0.045, 0.12)

            glPopMatrix()

            # Floating boss health bar.
            glColor3f(0.12, 0.08, 0.10)
            glBegin(GL_QUADS)
            glVertex3f(ghost_x - 65, ghost_y, level_floor + 170 + ghost_bob)
            glVertex3f(ghost_x + 65, ghost_y, level_floor + 170 + ghost_bob)
            glVertex3f(ghost_x + 65, ghost_y, level_floor + 182 + ghost_bob)
            glVertex3f(ghost_x - 65, ghost_y, level_floor + 182 + ghost_bob)
            glEnd()
            glColor3f(0.85, 0.12, 0.20)
            glBegin(GL_QUADS)
            glVertex3f(ghost_x - 63, ghost_y - 1, level_floor + 171 + ghost_bob)
            glVertex3f(ghost_x - 63 + ghost_health * 12, ghost_y - 1, level_floor + 171 + ghost_bob)
            glVertex3f(ghost_x - 63 + ghost_health * 12, ghost_y - 1, level_floor + 181 + ghost_bob)
            glVertex3f(ghost_x - 63, ghost_y - 1, level_floor + 181 + ghost_bob)
            glEnd()

        # Gate to Level 4 opens when the ghost is defeated.
        glColor3f(0.45, 0.35, 0.22)
        for gate_x in (-80, 80):
            if not shown(gate_x, GATE_Y):
                continue
            glPushMatrix()
            glTranslatef(gate_x, GATE_Y, level_floor + 95)
            glScalef(28, 35, 190)
            glutSolidCube(1)
            glPopMatrix()
        if shown(0, GATE_Y):
            glPushMatrix()
            glTranslatef(0, GATE_Y, level_floor + 188)
            glScalef(190, 35, 25)
            glutSolidCube(1)
            glPopMatrix()
            if ghost_health > 0:
                glColor3f(0.22, 0.20, 0.20)
                glPushMatrix()
                glTranslatef(0, GATE_Y, level_floor + 88)
                glScalef(132, 12, 176)
                glutSolidCube(1)
                glPopMatrix()

    # Level 4 treasure chest and its primitive coin effects.
    if game_level == 4 and shown(120, 130):
        glColor3f(0.35, 0.20, 0.09)
        glPushMatrix()
        glTranslatef(120, 130, level_floor + 38)
        glScalef(110, 80, 72)
        glutSolidCube(1)
        glPopMatrix()
        glColor3f(0.82, 0.58, 0.12)
        glPushMatrix()
        glTranslatef(120, 130, level_floor + 78)
        glRotatef(-chest_lid_angle, 1, 0, 0)
        glTranslatef(0, 0, 25)
        glScalef(112, 84, 22)
        glutSolidCube(1)
        glPopMatrix()
        if coins_frames > 0:
            for coin_index in range(7):
                coin_x = 120 + (coin_index - 3) * 22
                if coins_frames < 40:
                    coin_z = level_floor + 82 + coins_frames * 2 + coin_index * 3
                elif coins_frames < 100:
                    coin_z = level_floor + 162 - (coins_frames - 40) * 2 + coin_index * 3
                else:
                    coin_z = level_floor + 12 + coin_index * 2
                glColor3f(1.0, 0.78, 0.08)
                glPushMatrix()
                glTranslatef(coin_x, 130, coin_z)
                glRotatef(frame_count * 7 + coin_index * 19, 0, 1, 0)
                glScalef(16, 8, 16)
                glutSolidCube(1)
                glPopMatrix()

    # Fireballs in flight.
    for ball in fireballs:
        if not shown(ball[0], ball[1]):
            continue
        glColor3f(1.0, 0.30, 0.04)
        glPushMatrix()
        glTranslatef(ball[0], ball[1], ball[2])
        gluSphere(quadric, 13, 10, 10)
        glPopMatrix()

    # Explorer built from the allowed sphere, cube, and cylinder primitives.
    # Hidden in first person (no depth test: the body would cover the whole view).
    if (not first_person or game_won) and shown(player_x, player_y):
        draw_explorer()
    if draw_pass == 'near':
        draw_embers()
    if first_person and not game_won and draw_pass == 'near':
        draw_first_person_sword()


SKIN = (0.86, 0.66, 0.46)
JACKET = (0.46, 0.29, 0.14)
PANTS = (0.36, 0.33, 0.25)
BOOTS = (0.22, 0.14, 0.08)
STEEL = (0.66, 0.69, 0.75)  # polished plate armour
STEEL_DARK = (0.42, 0.44, 0.50)
GOLD_TRIM = (0.90, 0.72, 0.30)
LEATHER = (0.24, 0.14, 0.07)
PLUME = (0.70, 0.10, 0.10)


def steel_shine():
    # Polished steel catches the torch: a slow shimmer that follows the flame's flicker.
    return 1.0 + FLICKER[(frame_count // 3) % 6] * 0.05


def draw_explorer():
    # An armoured explorer: steel helmet with a plume, breastplate, pauldrons, bracers, greaves,
    # a torch in the right hand and a sword in the left. Feet stand on player_z.
    # The body turns smoothly: turn_visual is the angle still to go.
    crouched = player_crouched
    hip = 38
    torso_height = 60
    lean = 0
    leg_bend = 0
    if crouched:
        hip = 31
        torso_height = 44
        lean = 35
        leg_bend = 35

    arm_swing = walk_phase
    shine = steel_shine()

    # The camera in the explorer's own frame (x right, y forward, z up from the hips):
    # with no depth test, parts nearer the camera must be drawn last.
    face = blend_direction(player_angle // 90, int(turn_visual))
    dx = camera_pos[0] - player_x
    dy = camera_pos[1] - player_y
    cam = (dx * face[1] - dy * face[0], dx * face[0] + dy * face[1], camera_pos[2] - player_z - hip)
    near_side = 1 if cam[0] > 0 else -1
    in_front = cam[1] > 0

    glPushMatrix()
    glTranslatef(player_x, player_y, player_z)
    glRotatef(-(player_angle - turn_visual), 0, 0, 1)

    # Legs hang from the hips and swing opposite to each other: trousers, knee cop, steel greave, boot.
    for side in (-near_side, near_side):
        glPushMatrix()
        glTranslatef(side * 11, 0, hip)
        glRotatef(leg_bend + side * walk_phase * 0.8, 1, 0, 0)
        glRotatef(180, 1, 0, 0)
        glColor3f(PANTS[0], PANTS[1], PANTS[2])
        gluCylinder(quadric, 9.5, 7.5, 22, 10, 1)
        glTranslatef(0, 0, 21)
        glColor3f(STEEL[0] * shine, STEEL[1] * shine, STEEL[2] * shine)
        gluSphere(quadric, 8.4, 10, 8)  # knee cop
        glColor3f(STEEL_DARK[0] * shine, STEEL_DARK[1] * shine, STEEL_DARK[2] * shine)
        gluCylinder(quadric, 8.6, 8.0, 15, 10, 1)  # greave
        glTranslatef(0, 0, 14)
        glColor3f(BOOTS[0], BOOTS[1], BOOTS[2])
        gluCylinder(quadric, 8.2, 8.2, 3, 10, 1)
        glTranslatef(0, -5, 6)
        glScalef(15, 24, 8)
        glutSolidCube(1)
        glPopMatrix()

    # Torso, head, arms and torch lean forward together when crouched.
    glPushMatrix()
    glTranslatef(0, 0, hip)
    glRotatef(-lean, 1, 0, 0)
    if in_front:
        draw_backpack(torso_height, cam)
    draw_arm(-near_side, torso_height, arm_swing)
    # Tassets: steel plates hanging over the hips.
    for plate_x in (-10, 10):
        shade_box(plate_x, 2, -13, 17, 22, 15, (STEEL_DARK[0] * shine, STEEL_DARK[1] * shine, STEEL_DARK[2] * shine), cam, False)
    shade_box(0, 0, 0, 38, 24, 9, LEATHER, cam, False)  # sword belt
    shade_box(0, 0, 9, 36, 22, torso_height - 9, JACKET, cam, False)
    shade_box(0, 0, 11, 40, 26, torso_height - 15, (STEEL[0] * shine, STEEL[1] * shine, STEEL[2] * shine), cam, False)
    if in_front:
        # Breastplate front: a bright centre ridge, gold trim at the neck, plate lines, and the belt buckle.
        glBegin(GL_QUADS)
        glColor3f(0.92 * shine, 0.94 * shine, 0.97 * shine)
        glVertex3f(-2, 13.2, 13)
        glVertex3f(2, 13.2, 13)
        glVertex3f(2, 13.2, torso_height - 6)
        glVertex3f(-2, 13.2, torso_height - 6)
        glColor3f(STEEL_DARK[0], STEEL_DARK[1], STEEL_DARK[2])
        for line_z in (20, 28):
            glVertex3f(-19, 13.2, line_z)
            glVertex3f(19, 13.2, line_z)
            glVertex3f(19, 13.2, line_z + 1.4)
            glVertex3f(-19, 13.2, line_z + 1.4)
        glColor3f(GOLD_TRIM[0], GOLD_TRIM[1], GOLD_TRIM[2])
        glVertex3f(-20, 13.3, torso_height - 7)
        glVertex3f(20, 13.3, torso_height - 7)
        glVertex3f(20, 13.3, torso_height - 4)
        glVertex3f(-20, 13.3, torso_height - 4)
        glVertex3f(-4, 12.2, 1.5)
        glVertex3f(4, 12.2, 1.5)
        glVertex3f(4, 12.2, 7.5)
        glVertex3f(-4, 12.2, 7.5)
        glEnd()
    else:
        draw_backpack(torso_height, cam)

    # Head: neck, face (from the front) or hair (from behind), and a steel helmet.
    glColor3f(SKIN[0] * 0.9, SKIN[1] * 0.9, SKIN[2] * 0.9)
    glPushMatrix()
    glTranslatef(0, 0, torso_height - 2)
    gluCylinder(quadric, 7, 7, 8, 10, 1)
    glTranslatef(0, 0, 22)
    glColor3f(SKIN[0], SKIN[1], SKIN[2])
    gluSphere(quadric, 19, 14, 12)
    if in_front:
        glColor3f(0.10, 0.07, 0.05)
        for eye in (-7, 7):
            glPushMatrix()
            glTranslatef(eye, 17, 2)
            gluSphere(quadric, 2.6, 6, 6)
            glPopMatrix()
        glColor3f(SKIN[0] * 0.85, SKIN[1] * 0.8, SKIN[2] * 0.75)
        glPushMatrix()
        glTranslatef(0, 19, -4)
        gluSphere(quadric, 3.6, 6, 6)
        glPopMatrix()
    else:
        glColor3f(0.30, 0.19, 0.10)
        glPushMatrix()
        glTranslatef(0, -5, 1)
        gluSphere(quadric, 17, 12, 10)
        glPopMatrix()
    draw_helmet(in_front, shine)
    glPopMatrix()

    draw_arm(near_side, torso_height, arm_swing)
    glPopMatrix()
    glPopMatrix()


def draw_helmet(in_front, shine):
    # Called at the centre of the head. An open-faced steel helmet: band, gold rim, dome, cheek guards,
    # nose guard and a red plume. The dome starts above the eyes, so the face stays visible.
    glColor3f(STEEL_DARK[0] * shine, STEEL_DARK[1] * shine, STEEL_DARK[2] * shine)
    for cheek in (-1, 1):
        glPushMatrix()
        glTranslatef(cheek * 17.5, 5, -3)
        glScalef(3.5, 13, 17)
        glutSolidCube(1)
        glPopMatrix()
    glPushMatrix()
    glTranslatef(0, 0, 6)
    glColor3f(GOLD_TRIM[0], GOLD_TRIM[1], GOLD_TRIM[2])
    gluCylinder(quadric, 20.6, 20.4, 2.2, 16, 1)
    glTranslatef(0, 0, 2)
    glColor3f(STEEL[0] * 0.9 * shine, STEEL[1] * 0.9 * shine, STEEL[2] * 0.9 * shine)
    gluCylinder(quadric, 20.3, 19.2, 7, 16, 1)
    glTranslatef(0, 0, 7)
    glColor3f(STEEL[0] * 1.1 * shine, STEEL[1] * 1.1 * shine, STEEL[2] * 1.1 * shine)
    glPushMatrix()
    glScalef(1, 1, 0.45)
    gluSphere(quadric, 19.2, 16, 8)
    glPopMatrix()
    glColor3f(0.97, 0.98, 1.0)  # a bright glint on top of the dome
    glPushMatrix()
    glTranslatef(-6, 4, 7.5)
    glScalef(1, 1, 0.4)
    gluSphere(quadric, 4.5, 8, 5)
    glPopMatrix()
    glColor3f(GOLD_TRIM[0], GOLD_TRIM[1], GOLD_TRIM[2])  # crest ridge
    glPushMatrix()
    glTranslatef(0, 0, 8)
    glScalef(3, 30, 4)
    glutSolidCube(1)
    glPopMatrix()
    glColor3f(PLUME[0], PLUME[1], PLUME[2])
    glPushMatrix()
    glTranslatef(0, -6, 14)
    glScalef(0.28, 1.3, 0.55)
    gluSphere(quadric, 16, 12, 8)
    glPopMatrix()
    glPopMatrix()
    if in_front:
        glColor3f(STEEL[0] * shine, STEEL[1] * shine, STEEL[2] * shine)
        glPushMatrix()
        glTranslatef(0, 20, 3)
        glScalef(3.5, 2.5, 13)
        glutSolidCube(1)  # nose guard
        glPopMatrix()


def draw_backpack(torso_height, cam):
    # Canvas pack on the back with a red bedroll strapped on top.
    shade_box(0, -18, torso_height * 0.2, 28, 10, torso_height * 0.66, (0.38, 0.35, 0.22), cam, False)
    glColor3f(0.62, 0.20, 0.14)
    glPushMatrix()
    glTranslatef(-16, -18, torso_height * 0.88 + 6)
    glRotatef(90, 0, 1, 0)
    gluCylinder(quadric, 7, 7, 32, 10, 1)
    glPopMatrix()


def sword_arm_angle():
    # Forward swing of the sword arm (degrees about the shoulder): windup over the head, then the slash.
    t = 1 - sword_frames / float(SWORD_SWING)
    if t < 0.3:
        return 25 + 140 * (t / 0.3)
    return 165 - 160 * ((t - 0.3) / 0.7)


def draw_arm(side, torso_height, arm_swing):
    # side = -1 left arm (holds the sword), side = 1 right arm (holds the torch, tilted forward).
    shine = steel_shine()
    glPushMatrix()
    glTranslatef(side * 25, 0, torso_height - 8)
    glColor3f(JACKET[0], JACKET[1], JACKET[2])
    gluSphere(quadric, 9, 10, 8)
    # Pauldron: a rounded steel shoulder plate with a gold rim.
    glPushMatrix()
    glTranslatef(side * 2, 0, 3)
    glColor3f(GOLD_TRIM[0], GOLD_TRIM[1], GOLD_TRIM[2])
    glPushMatrix()
    glScalef(1.2, 1.15, 0.75)
    gluSphere(quadric, 13, 12, 8)
    glPopMatrix()
    glColor3f(STEEL[0] * shine, STEEL[1] * shine, STEEL[2] * shine)
    glTranslatef(0, 0, 1.5)
    glScalef(1.1, 1.05, 0.75)
    gluSphere(quadric, 13, 12, 8)
    glPopMatrix()
    if game_won:
        glRotatef(min(arms_raise * 3, 165), 1, 0, 0)  # both arms rise over the head and stay up
    elif side == 1:
        glRotatef(35 - arm_swing * 0.3, 1, 0, 0)
    elif sword_frames > 0:
        glRotatef(sword_arm_angle(), 1, 0, 0)
    else:
        glRotatef(22 + arm_swing * 0.5, 1, 0, 0)
    glRotatef(180, 1, 0, 0)
    glColor3f(JACKET[0], JACKET[1], JACKET[2])
    gluCylinder(quadric, 8, 7, 20, 10, 1)
    glTranslatef(0, 0, 20)
    glColor3f(STEEL_DARK[0] * shine, STEEL_DARK[1] * shine, STEEL_DARK[2] * shine)
    gluCylinder(quadric, 7.2, 6.6, 19, 10, 1)  # steel bracer over the forearm
    glColor3f(GOLD_TRIM[0], GOLD_TRIM[1], GOLD_TRIM[2])
    gluCylinder(quadric, 7.6, 7.4, 2.5, 10, 1)
    glTranslatef(0, 0, 20)
    glColor3f(STEEL[0] * shine, STEEL[1] * shine, STEEL[2] * shine)
    gluSphere(quadric, 7, 8, 8)  # gauntlet
    if side == -1:
        # The sword sits in the fist, its blade pointing forward and a little down (more upright mid-swing).
        glPushMatrix()
        glRotatef(80 if sword_frames > 0 else 62, 1, 0, 0)
        draw_sword()
        glPopMatrix()
    if side == 1:
        # Torch: a wooden handle held in the hand, wrapped cloth on top, and a flickering flame.
        glRotatef(180, 1, 0, 0)
        glColor3f(0.35, 0.20, 0.08)
        gluCylinder(quadric, 4, 5, 34, 8, 1)
        glTranslatef(0, 0, 30)
        glColor3f(0.20, 0.14, 0.10)
        gluCylinder(quadric, 6, 6.5, 8, 8, 1)
        flick = FLICKER[(frame_count // 3) % 6]
        glTranslatef(0, 0, 14)
        glColor3f(0.92, 0.30, 0.04)
        gluSphere(quadric, 10 + flick, 10, 8)
        glTranslatef(0, 0, 4)
        glColor3f(1.0, 0.62, 0.12)
        gluSphere(quadric, 7 + flick * 0.5, 10, 8)
        glTranslatef(0, 0, 9 + flick)
        gluSphere(quadric, 4.5, 8, 6)
        glTranslatef(0, 0, -10 - flick)
        glColor3f(1.0, 0.94, 0.64)
        gluSphere(quadric, 4, 8, 6)
    glPopMatrix()


def draw_sword():
    # A shiny longsword along +z from the fist: ruby pommel, leather grip, gold crossguard,
    # mirror-bright blade with a darker fuller and a white edge, a pointed tip and a glint that runs up it.
    shine = steel_shine()
    glPushMatrix()
    glTranslatef(0, 0, -9)
    glColor3f(GOLD_TRIM[0], GOLD_TRIM[1], GOLD_TRIM[2])
    gluSphere(quadric, 4.4, 10, 8)  # pommel
    glColor3f(0.85, 0.06, 0.10)
    gluSphere(quadric, 2.2, 8, 6)  # ruby
    glColor3f(LEATHER[0], LEATHER[1], LEATHER[2])
    gluCylinder(quadric, 2.5, 2.7, 16, 8, 1)  # grip
    glTranslatef(0, 0, 16)
    glColor3f(GOLD_TRIM[0], GOLD_TRIM[1], GOLD_TRIM[2])
    glPushMatrix()
    glScalef(30, 5.5, 5)
    glutSolidCube(1)  # crossguard
    glPopMatrix()
    for end in (-15, 15):
        glPushMatrix()
        glTranslatef(end, 0, 0)
        gluSphere(quadric, 3.2, 8, 6)
        glPopMatrix()
    glTranslatef(0, 0, 2.5)
    glColor3f(0.82 * shine, 0.85 * shine, 0.90 * shine)
    glPushMatrix()
    glTranslatef(0, 0, 34)
    glScalef(8, 2, 68)
    glutSolidCube(1)  # blade
    glPopMatrix()
    glColor3f(0.50, 0.54, 0.62)
    glPushMatrix()
    glTranslatef(0, 0, 28)
    glScalef(2.2, 2.4, 50)
    glutSolidCube(1)  # fuller
    glPopMatrix()
    glColor3f(1.0, 1.0, 1.0)
    glPushMatrix()
    glTranslatef(3.6, 0, 34)
    glScalef(0.9, 2.2, 68)
    glutSolidCube(1)  # honed edge catching the light
    glPopMatrix()
    glint = (frame_count * 3) % 140
    if glint < 68:
        glPushMatrix()
        glTranslatef(1.5, 0, glint)
        gluSphere(quadric, 2.4, 8, 6)
        glScalef(9, 1, 1)
        glutSolidCube(1)  # a little star of light
        glScalef(1 / 9.0, 1, 9)
        glutSolidCube(1)
        glPopMatrix()
    glTranslatef(0, 0, 68)
    glColor3f(0.90 * shine, 0.92 * shine, 0.96 * shine)
    glScalef(1, 0.25, 1)
    gluCylinder(quadric, 4, 0, 12, 8, 1)  # tip
    glPopMatrix()


def draw_first_person_sword():
    # In first person the explorer's body is hidden; the sword is drawn in front of the eyes instead.
    glPushMatrix()
    glTranslatef(camera_pos[0], camera_pos[1], camera_pos[2])
    glRotatef(-(player_angle - turn_visual), 0, 0, 1)
    tilt = -62
    right = 20
    drop = -22
    if sword_frames > 0:
        t = 1 - sword_frames / float(SWORD_SWING)
        if t < 0.3:
            tilt = -62 + 45 * (t / 0.3)
        else:
            k = (t - 0.3) / 0.7
            tilt = -17 - 100 * k
            right = 20 - 30 * k
            drop = -22 - 6 * k
    glTranslatef(right + 6, 40, drop - 4)
    glRotatef(18, 0, 1, 0)
    glRotatef(tilt, 1, 0, 0)
    glScalef(0.42, 0.42, 0.42)
    draw_sword()
    glPopMatrix()


def keyboardListener(key, x, y):
    global move_request, move_frames, turn_request
    global jump_request, crouch_request, use_request, pause_request
    global map_request, key_finder_request, restart_request
    global camera_toggle_request, sword_request
    key = key.lower()
    if paused and key in (b'w', b's', b'a', b'd', b' ', b'c', b'v', b'e', b'q', b'f'):
        return  # action and camera keys pressed while paused must not fire when the game resumes
    if key == b'w':
        move_request = 1
        move_frames = 9
    elif key == b's':
        move_request = -1
        move_frames = 9
    elif key == b'a':
        turn_request = -1
    elif key == b'd':
        turn_request = 1
    elif key == b' ':
        jump_request = True
    elif key == b'c':
        crouch_request = True
    elif key == b'e':
        use_request = True
    elif key == b'f':
        sword_request = True
    elif key == b'q':
        key_finder_request = True
    elif key == b'm':
        map_request = True
    elif key == b'p':
        pause_request = True
    elif key == b'v':
        camera_toggle_request = True
    elif key == b'r':
        restart_request = True


def specialKeyListener(key, x, y):
    global camera_turn_request, camera_height_request
    if paused:
        return  # arrow keys pressed while paused must not turn the camera when the game resumes
    if key == GLUT_KEY_LEFT:
        camera_turn_request = -1
    elif key == GLUT_KEY_RIGHT:
        camera_turn_request = 1
    elif key == GLUT_KEY_UP:
        camera_height_request = 1
    elif key == GLUT_KEY_DOWN:
        camera_height_request = -1


def mouseListener(button, state, x, y):
    global fire_request, camera_toggle_request
    if state == GLUT_DOWN and button == GLUT_LEFT_BUTTON and not paused:
        fire_request = True
    elif state == GLUT_DOWN and button == GLUT_RIGHT_BUTTON and not paused:
        camera_toggle_request = True


def setupCamera():
    global camera_pos
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    # Aspect ratio follows the window, so a wide full-screen window is not stretched.
    gluPerspective(fovY, window_width / float(window_height), 0.1, 17000)  # far enough for the bigger outside world
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    # Shake when the explorer is hit (both views).
    shake_x = 0
    shake_z = 0
    if camera_shake_frames > 0:
        if frame_count % 2 == 0:
            shake_x = 8
            shake_z = 12
        else:
            shake_x = -8
            shake_z = -8

    # Follow the explorer, but not below the floor (game-over sink, pit drop).
    body_z = max(player_z, level_floor)

    if game_won:
        # Circle the chest: 190 units behind it (inside the chamber walls), one side per camera_orbit step.
        side = DIRS[camera_orbit]
        camera_pos = (120 - side[0] * 190, 130 - side[1] * 190, level_floor + 230)
        gluLookAt(camera_pos[0], camera_pos[1], camera_pos[2],
                  120, 130, level_floor + 55, 0, 0, 1)
    elif first_person:
        # Eyes of the explorer: at head height, looking along the facing direction.
        look = blend_direction(player_angle // 90, int(turn_visual))
        eye_height = 85 if player_crouched else 125
        camera_pos = (player_x + shake_x, player_y, body_z + eye_height + shake_z)
        gluLookAt(camera_pos[0], camera_pos[1], camera_pos[2],
                  player_x + look[0] * 120, player_y + look[1] * 120, body_z + eye_height - 5, 0, 0, 1)
    else:
        # Behind the explorer; the arrow keys turn the camera around in 90 degree steps.
        sector = ((player_angle // 90) + camera_orbit) % 4
        behind = blend_direction(sector, int(camera_visual))
        camera_x = player_x - behind[0] * 360
        camera_y = player_y - behind[1] * 360
        # Keep the camera inside the room so it never looks through an outer wall.
        limit = ROOM_HALF[game_level] + 5
        camera_x = max(-limit, min(limit, camera_x))
        camera_y = max(-limit, min(limit, camera_y))
        camera_pos = (camera_x + shake_x, camera_y, body_z + camera_height + shake_z)
        gluLookAt(camera_pos[0], camera_pos[1], camera_pos[2],
                  player_x, player_y, body_z + 40, 0, 0, 1)


def update_explorer():
    # Walk/turn, crouch, jump and gravity (Rafi). Reads the queued input from the callbacks.
    global player_x, player_y, player_z, player_angle, player_crouched
    global player_jumping, jump_velocity, standing_surface, walk_phase, walk_direction
    global move_request, move_frames, turn_request, turn_visual
    global jump_request, crouch_request, status_message, status_frames
    turn_visual = toward_zero(turn_visual, 5)
    if game_over or game_won or falling_to_next_level:
        # Drop movement input instead of queueing it.
        move_frames = 0
        turn_request = 0
        jump_request = False
        crouch_request = False
        if falling_to_next_level:
            # A jump cut short by the trap floor must not carry on after landing in Level 3.
            player_jumping = False
            jump_velocity = 0
            standing_surface = 0
        return
    in_pit = player_z < level_floor  # sinking into the Level 3 pit: no walking or jumping

    # Turn: one press is one 90 degree step; turn_visual lets the body catch up smoothly.
    if turn_request != 0:
        player_angle = (player_angle + turn_request * 90) % 360
        turn_visual = max(-270, min(270, turn_visual + turn_request * 90))
        turn_request = 0

    # Walk (slower while crouched). A move is refused only if it would walk into something.
    if move_frames > 0:
        if not in_pit:
            move_step = 4 if player_crouched else 7
            direction = blend_direction(player_angle // 90, int(turn_visual))
            direction_length = (direction[0] ** 2 + direction[1] ** 2) ** 0.5
            if direction_length > 0:
                direction = (direction[0] / direction_length, direction[1] / direction_length)
            next_x = player_x + direction[0] * move_step * move_request
            next_y = player_y + direction[1] * move_step * move_request
            # Already overlapping something (pushed block)? Only moves that
            # make the overlap smaller are allowed, so the explorer walks out, never deeper in.
            blocked_next = move_blocked(next_x, next_y)
            moved = blocked_next == 0 or blocked_next < move_blocked(player_x, player_y)
            if not moved and not player_jumping:
                # Stairs: walk up onto a step that is only a little higher than the feet.
                climb = step_up(next_x, next_y)
                if climb is not None:
                    old_z = player_z
                    player_z = level_floor + climb[1]
                    if move_blocked(next_x, next_y) == 0:
                        moved = True
                        standing_surface = climb[0]
                    else:
                        player_z = old_z
            if moved:
                player_x = next_x
                player_y = next_y
                walk_phase += walk_direction * (5 if player_crouched else 9)
                if walk_phase > 28 or walk_phase < -28:
                    walk_direction = -walk_direction
        # Holding W/S keeps walking: OS key repeat re-arms move_frames before it runs out.
        move_frames -= 1
        if move_frames == 0:
            move_request = 0
    else:
        walk_phase = toward_zero(walk_phase, 6)  # arms and legs settle back to rest

    # Crouch on/off. Not in the air, and not standing up under a low beam.
    if crouch_request and not player_jumping and not in_pit:
        if not player_crouched:
            player_crouched = True
            status_message = "Crouching: you fit under low beams."
            status_frames = 90
        elif body_hits(player_x, player_y, HEAD_STAND):
            status_message = "Not enough room to stand up here."
            status_frames = 90
        else:
            player_crouched = False
    crouch_request = False
    if jump_request and not player_jumping and not player_crouched and not in_pit:
        jump_velocity = 18
        player_jumping = True
        standing_surface = 0
    jump_request = False

    # Gravity and landing on blocks and stairs. Edge margin = PLAYER_R, same as body_hits,
    # so a fall off an edge never starts inside the block. A fall off an edge is a jump with speed 0,
    # so the explorer cannot jump again in mid-air.
    surfaces = level_surfaces()
    if player_jumping:
        previous_z = player_z
        player_z += jump_velocity
        falling = jump_velocity <= 0
        jump_velocity -= 1
        landed = False
        if falling:
            for surface in surfaces:
                top = level_floor + surface[5]
                if abs(player_x - surface[1]) < surface[3] + PLAYER_R and abs(player_y - surface[2]) < surface[4] + PLAYER_R:
                    if previous_z >= top and player_z <= top:
                        player_z = top
                        standing_surface = surface[0]
                        landed = True
                        break
        if not landed and player_z <= level_floor:
            player_z = level_floor
            standing_surface = 0
            landed = True
        if landed:
            player_jumping = False
            jump_velocity = 0
    elif not in_pit:
        if standing_surface != 0:
            held = False
            for surface in surfaces:
                if surface[0] == standing_surface:
                    held = abs(player_x - surface[1]) < surface[3] + PLAYER_R and abs(player_y - surface[2]) < surface[4] + PLAYER_R
            if not held:
                standing_surface = 0
        if standing_surface == 0 and player_z > level_floor:
            player_jumping = True
            jump_velocity = 0


def update_camera():
    # Camera keys and the third-person swing (Rafi). Runs after update_explorer: it follows the new facing.
    global camera_toggle_request, camera_turn_request, camera_height_request
    global first_person, camera_orbit, camera_height, camera_visual, last_sector
    if camera_toggle_request:
        first_person = not first_person
        camera_toggle_request = False
    if not first_person:
        # The arrow keys only steer the third-person camera; first person ignores them.
        camera_orbit = (camera_orbit + camera_turn_request) % 4
        camera_height = max(100, min(420, camera_height + camera_height_request * 25))
    camera_turn_request = 0
    camera_height_request = 0

    # Swing: remember how far the third-person camera still has to turn to reach its sector.
    sector_now = ((player_angle // 90) + camera_orbit) % 4
    if sector_now != last_sector:
        sector_step = (sector_now - last_sector + 1) % 4 - 1
        camera_visual = max(-270, min(270, camera_visual + sector_step * 90))
        last_sector = sector_now
    camera_visual = toward_zero(camera_visual, 5)


def hit_explorer(message, cooldown):
    # Lose a life and go back to the checkpoint, standing on the floor.
    global lives, camera_shake_frames, player_x, player_y, player_z, player_jumping, jump_velocity
    global standing_surface, damage_cooldown, status_message, status_frames, game_over
    lives -= 1
    camera_shake_frames = 24
    player_x = checkpoint_x
    player_y = checkpoint_y
    player_z = level_floor
    player_jumping = False
    jump_velocity = 0
    standing_surface = 0
    damage_cooldown = cooldown
    status_message = message
    status_frames = 150
    if lives <= 0:
        game_over = True


def update_boulder_run():
    # Level 3 boulder run, pit and checkpoints (Rafi).
    global boulder_y, boulder_active, boulder_wait, player_z
    global checkpoint_x, checkpoint_y, status_message, status_frames

    # The ball rolls down the hall toward the spawn point, then comes back.
    if boulder_wait > 0:
        boulder_wait -= 1
        if boulder_wait == 90 and player_y < -300:
            status_message = "A boulder is coming! Hide in a side alcove."
            status_frames = 120
    elif not boulder_active:
        boulder_active = True
        boulder_y = BOULDER_START_Y
    if boulder_active:
        boulder_y -= BOULDER_SPEED
        if boulder_y < BOULDER_END_Y:
            boulder_active = False
            boulder_wait = BOULDER_WAIT

    if falling_to_next_level:
        return

    # The chasm drops an explorer who steps (or lands from a jump) off the bridge.
    if not player_jumping and (player_z < level_floor or over_hole(player_x, player_y)):
        player_z -= 7
        if player_z < level_floor - 75:
            hit_explorer("You fell into the chasm. Stay on the bridge.", 70)

    # The boulder costs 1 life unless the explorer hides in a side gap.
    if boulder_active and not game_over and damage_cooldown == 0 and abs(player_x) < 80 and abs(player_y - boulder_y) < 60:
        hit_explorer("Boulder hit. Hide in a side alcove.", 90)

    # Checkpoints: one per stretch of the course, at a safe spot before its trap.
    # Walking into a stretch makes its spot the checkpoint (nothing changes while on the bridge).
    if player_z == level_floor:
        spots = LEVEL_CHECKPOINTS[3]
        zone = None
        if player_y < -300:
            zone = spots[0]  # boulder hall: the west alcove
        elif player_y < -120:
            zone = spots[1]  # in front of the spike strip
        elif player_y < CHASM_Y0:
            zone = spots[2]  # in front of the bridge
        elif player_y >= CHASM_Y1 and player_y < BLADE_Y:
            zone = spots[3]  # in front of the blade gates
        elif player_y >= BLADE_Y:
            zone = spots[4]  # the ghost arena
        if zone is not None and zone != (checkpoint_x, checkpoint_y):
            checkpoint_x, checkpoint_y = zone
            status_message = "Checkpoint reached."
            status_frames = 90


def keep_in_arena(x, y):
    # The ghost stays in the north arena, behind the blade gates.
    return max(-640, min(640, x)), max(ARENA_Y + 40, min(GATE_Y - 20, y))


def fireball_blocked(ball):
    # A fireball bursts on any wall, pillar or post it flies into (it passes under low beams).
    height = ball[2] - level_floor
    for s in active_solids():
        if s[4] <= height <= s[5] and abs(ball[0] - s[0]) < s[2] / 2 + 6 and abs(ball[1] - s[1]) < s[3] / 2 + 6:
            return True
    return False


def sword_reaches(x, y, reach):
    # Is (x, y) in front of the explorer, within the sword's reach?
    push = DIRS[player_angle // 90]
    ahead = (x - player_x) * push[0] + (y - player_y) * push[1]
    side = (x - player_x) * push[1] - (y - player_y) * push[0]
    return -10 < ahead < reach and abs(side) < 70


def sword_strike():
    # The moment the slash connects: hurts the awake ghost (2 health, knocks it back), or smashes the Level 1 pot.
    global ghost_health, ghost_x, ghost_y, score, status_message, status_frames
    global pot_broken, key1_visible, pot_piece_frames
    if game_level == 3 and ghost_health > 0 and sword_reaches(ghost_x, ghost_y, 125):
        if not ghost_awake:
            status_message = "The sleeping ghost is shielded. Cross every trap to reach it."
            status_frames = 120
            return
        push = DIRS[player_angle // 90]
        ghost_health = max(0, ghost_health - 2)
        score += 40
        ghost_x, ghost_y = keep_in_arena(ghost_x + push[0] * 60, ghost_y + push[1] * 60)
        status_message = "Sword strike! Ghost health: " + str(ghost_health)
        status_frames = 90
    elif game_level == 1 and not pot_broken and sword_reaches(pot_x, pot_y, 100):
        pot_broken = True
        key1_visible = True
        pot_piece_frames = 48
        status_message = "Your sword smashed the pot. Take the key inside (E)."
        status_frames = 150


def level1_hint(key_number):
    # Automatic Level 1 hints: one line about how to get the key that is still missing.
    if key_number == 0:
        if pot_broken:
            return "Hint 1: take the key from the broken pot in the west (press E beside it)."
        return "Hint 1: the first key is in the clay pot in the west. Stand next to it and press E."
    if key_number == 1:
        if secret_wall_open:
            return "Hint 2: the secret wall is open. Take the key in the north (press E beside it)."
        return "Hint 2: push both grey blocks (face one, press E) onto the gold pads in the north."
    return "Hint 3: climb the stairs in the east onto the high block, then press E at the key."


def idle():
    global game_level, level_floor, lives, score, keys_found
    global player_x, player_y, player_z, player_angle, player_crouched
    global player_jumping, jump_velocity, standing_surface, walk_phase, walk_direction
    global move_request, move_frames, turn_request, turn_visual
    global jump_request, crouch_request, use_request, fire_request
    global camera_toggle_request, camera_turn_request, camera_height_request
    global pause_request, map_request, key_finder_request, restart_request
    global status_message, status_frames, camera_orbit, camera_height, first_person
    global camera_visual, last_sector
    global camera_shake_frames, damage_cooldown, checkpoint_x, checkpoint_y
    global falling_to_next_level, paused, game_over, game_won, map_visible, frame_count
    global pot_broken, pot_piece_frames, key1_visible, secret_wall_open, secret_wall_slide
    global block_a_x, block_a_y, block_b_x, block_b_y
    global arch_rise, hint_wait, hint_index
    global door_opening, door_angle, trap_tiles, trap_tick
    global boulder_y, boulder_active, boulder_wait
    global blade1_angle, blade2_angle, blade3_angle
    global blade1_direction, blade2_direction, blade3_direction, spike_cycle
    global ghost_x, ghost_y, ghost_health, ghost_awake, ghost_bob, ghost_step_tick, ghost_dash_frames
    global fireballs, key_finder_frames, key_finder_cooldown, sword_request, sword_frames
    global chest_opening, chest_lid_angle, coins_frames, win_camera_tick, arms_raise

    frame_count += 1

    if restart_request and not game_won:
        # R puts the explorer back on the last checkpoint of the current level (not the first spawn).
        # Keys, puzzles and the level stay as they are; after a game over the lives come back.
        if game_over:
            lives = 5
        game_over = False
        paused = False
        falling_to_next_level = False
        player_x = checkpoint_x
        player_y = checkpoint_y
        player_z = level_floor
        player_crouched = False
        player_jumping = False
        jump_velocity = 0
        standing_surface = 0
        move_request = 0
        move_frames = 0
        turn_request = 0
        jump_request = False
        crouch_request = False
        use_request = False
        fire_request = False
        sword_request = False
        sword_frames = 0
        camera_shake_frames = 0
        damage_cooldown = 60
        fireballs = []
        boulder_active = False
        boulder_wait = 180
        status_message = "Back at your last checkpoint."
        status_frames = 150
        restart_request = False
        glutPostRedisplay()
        return

    if restart_request:
        # After winning, R starts a brand new game.
        game_level = 1
        level_floor = 0
        lives = 5
        score = 0
        keys_found = [False, False, False]
        player_x = -300
        player_y = -430
        player_z = 0
        player_angle = 0
        player_crouched = False
        player_jumping = False
        jump_velocity = 0
        standing_surface = 0
        move_request = 0
        move_frames = 0
        turn_request = 0
        turn_visual = 0
        camera_visual = 0
        last_sector = 0
        walk_phase = 0
        jump_request = False
        crouch_request = False
        use_request = False
        fire_request = False
        camera_toggle_request = False
        camera_turn_request = 0
        camera_height_request = 0
        paused = False
        game_over = False
        game_won = False
        map_visible = False
        camera_orbit = 0
        camera_height = 210
        first_person = False
        camera_shake_frames = 0
        damage_cooldown = 0
        checkpoint_x = -300
        checkpoint_y = -430
        falling_to_next_level = False
        status_message = "Find the three golden keys."
        status_frames = 240
        hint_wait = 120
        hint_index = 0
        pot_broken = False
        pot_piece_frames = 0
        key1_visible = False
        secret_wall_open = False
        secret_wall_slide = 0
        block_a_x = -100
        block_a_y = 0
        block_b_x = 100
        block_b_y = 0
        arch_rise = 0
        door_opening = False
        door_angle = 0
        trap_tiles = 0
        trap_tick = 0
        boulder_y = BOULDER_START_Y
        boulder_active = False
        boulder_wait = 360
        blade1_angle = -45
        blade2_angle = 25
        blade3_angle = -10
        blade1_direction = 1
        blade2_direction = -1
        blade3_direction = 1
        spike_cycle = 0
        ghost_x = 0
        ghost_y = 540
        ghost_health = 10
        ghost_awake = False
        sword_request = False
        sword_frames = 0
        ghost_bob = 0
        ghost_step_tick = 0
        ghost_dash_frames = 0
        fireballs = []
        key_finder_frames = 0
        key_finder_cooldown = 0
        chest_opening = False
        chest_lid_angle = 0
        coins_frames = 0
        win_camera_tick = 0
        arms_raise = 0
        restart_request = False
        glutPostRedisplay()
        return

    if pause_request:
        paused = not paused
        pause_request = False
        if paused:
            status_message = "Paused. Press P to continue."
        else:
            status_message = "Game resumed."
        status_frames = 180
    if map_request:
        map_visible = not map_visible
        map_request = False
    if paused:
        glutPostRedisplay()
        return

    if key_finder_request:
        if key_finder_cooldown == 0:
            key_finder_frames = 300
            key_finder_cooldown = 1200
            status_message = "Cheat (Q): key finder active for 5 seconds."
            if game_level == 2:
                status_message = "Cheat (Q): follow the glowing stones for 5 seconds."
            status_frames = 150
        else:
            status_message = "Cheat (Q) is recharging."
            status_frames = 120
        key_finder_request = False
    if key_finder_frames > 0:
        key_finder_frames -= 1
    if key_finder_cooldown > 0:
        key_finder_cooldown -= 1
    if status_frames > 0:
        status_frames -= 1
    if damage_cooldown > 0:
        damage_cooldown -= 1
    if camera_shake_frames > 0:
        camera_shake_frames -= 1

    level_floor = LEVEL_FLOORS[game_level]
    update_explorer()
    update_camera()

    # Sword (F): one slash at a time; the blade connects halfway through the swing.
    if sword_request and sword_frames == 0 and not game_over and not game_won and not falling_to_next_level:
        sword_frames = SWORD_SWING
    sword_request = False
    if sword_frames > 0:
        sword_frames -= 1
        if sword_frames == SWORD_SWING // 2:
            sword_strike()

    # All moving scene pieces advance here, without a GLUT timer callback.
    if pot_piece_frames > 0:
        pot_piece_frames -= 1
    if secret_wall_open and secret_wall_slide < 150:
        secret_wall_slide += 3

    if game_level == 2 and door_opening and door_angle < 142:
        door_angle += 2
    if game_level == 2 and door_angle >= 142:
        trap_tick += 1
        if trap_tick >= 8 and trap_tiles < 6:
            trap_tick = 0
            trap_tiles += 1
        # The explorer drops as soon as the tile under them is gone (after landing, if mid-jump).
        if not player_jumping and floor_tile_missing(int(player_x // 100), int(player_y // 100)):
            falling_to_next_level = True
            game_level = 3
            level_floor = -440
            player_z = -220
            player_x = L3_LANDING[0]
            player_y = L3_LANDING[1]
            trap_tiles = 0
            trap_tick = 0
            fireballs = []
            status_message = "The floor was a trap! Run up the boulder hall and hide in the alcoves."
            status_frames = 240
    if falling_to_next_level:
        player_z -= 9
        if player_z <= level_floor:
            player_z = level_floor
            falling_to_next_level = False
            player_x = L3_LANDING[0]
            player_y = L3_LANDING[1]
            checkpoint_x, checkpoint_y = LEVEL_CHECKPOINTS[3][0]  # the west alcove, safe from the boulder
            boulder_active = False
            boulder_wait = 150  # a moment to get your bearings before the first boulder

    if game_level == 3:
        spike_cycle = (spike_cycle + 1) % 180
        blade1_angle += blade1_direction * 3
        blade2_angle += blade2_direction * 2
        blade3_angle += blade3_direction * 4
        # Wide swings: each gate is open for a moment while its blade is out at the side.
        if blade1_angle > 60 or blade1_angle < -60:
            blade1_direction = -blade1_direction
        if blade2_angle > 60 or blade2_angle < -60:
            blade2_direction = -blade2_direction
        if blade3_angle > 60 or blade3_angle < -60:
            blade3_direction = -blade3_direction

        update_boulder_run()

        ghost_bob += 1
        if ghost_bob > 24:
            ghost_bob = -24
        # The ghost sleeps until the explorer has come through the blade gates into its arena.
        if ghost_health > 0 and not ghost_awake and not falling_to_next_level and player_y > ARENA_Y:
            ghost_awake = True
            status_message = "The ghost awakens! Left click: fireball. F: sword."
            status_frames = 180
        if ghost_health > 0 and ghost_awake:
            ghost_step_tick += 1
            if ghost_step_tick >= 4:
                ghost_step_tick = 0
                ghost_speed = 2
                if ghost_health <= 3:
                    # Faster at low health, with a short dash every 60 steps (4 s).
                    ghost_speed = 5
                    ghost_dash_frames = (ghost_dash_frames + 1) % 60
                    if ghost_dash_frames < 12:
                        ghost_speed = 8
                if abs(player_x - ghost_x) >= abs(player_y - ghost_y):
                    if player_x > ghost_x:
                        ghost_x += ghost_speed
                    elif player_x < ghost_x:
                        ghost_x -= ghost_speed
                else:
                    if player_y > ghost_y:
                        ghost_y += ghost_speed
                    elif player_y < ghost_y:
                        ghost_y -= ghost_speed
            ghost_x, ghost_y = keep_in_arena(ghost_x, ghost_y)  # bound to its arena: it never comes into the traps

        if fire_request and not game_over:
            shot_x = player_x
            shot_y = player_y
            shot_dx = 0
            shot_dy = 14
            if player_angle == 90:
                shot_dx = 14
                shot_dy = 0
            elif player_angle == 180:
                shot_dx = 0
                shot_dy = -14
            elif player_angle == 270:
                shot_dx = -14
                shot_dy = 0
            fireballs.append([shot_x, shot_y, player_z + 55, shot_dx, shot_dy])
            status_message = "Fireball thrown."
            status_frames = 60
        fire_request = False

        remaining_fireballs = []
        for ball in fireballs:
            ball[0] += ball[3]
            ball[1] += ball[4]
            hit_ghost = ghost_health > 0 and abs(ball[0] - ghost_x) < 55 and abs(ball[1] - ghost_y) < 55
            if hit_ghost and not ghost_awake:
                status_message = "The sleeping ghost is shielded. Cross every trap to reach it."
                status_frames = 120
            elif hit_ghost:
                ghost_health -= 1
                score += 25
                if ghost_health < 0:
                    ghost_health = 0
                ghost_x, ghost_y = keep_in_arena(ghost_x + ball[3] * 2, ghost_y + ball[4] * 2)
                status_message = "Ghost hit. Health: " + str(ghost_health)
                status_frames = 90
            elif fireball_blocked(ball):
                pass  # it bursts on the stone
            elif abs(ball[0]) < ROOM_HALF[3] and abs(ball[1]) < ROOM_HALF[3]:
                remaining_fireballs.append(ball)
        fireballs = remaining_fireballs

        # Blades, spikes and the ghost: each hit costs 1 life and restores the checkpoint.
        # Crouching or jumping does not save you from a blade: time your run through the gate.
        if damage_cooldown == 0 and not game_over and not falling_to_next_level and player_z >= level_floor:
            under_blade = False
            for blade_x, blade_angle in zip(BLADE_XS, (blade1_angle, blade2_angle, blade3_angle)):
                if abs(player_x - blade_x) < 62 and abs(blade_angle) < 30:
                    under_blade = True
            if under_blade and abs(player_y - BLADE_Y) < 38:
                hit_explorer("A swinging blade hit you. Wait until it swings aside.", 90)
            elif 90 <= spike_cycle <= 140 and not player_jumping and abs(player_y - SPIKE_Y) < 58:
                score = max(0, score - 10)
                hit_explorer("The floor spikes caught you. Cross while they are down.", 90)
            elif ghost_health > 0 and ghost_awake and abs(player_x - ghost_x) < 48 and abs(player_y - ghost_y) < 48:
                hit_explorer("The ghost touched you.", 90)
    else:
        fire_request = False

    # Checkpoint runes of Levels 1, 2 and 4: stepping on one makes it the place R returns to.
    # (Level 3 sets its checkpoints by zone in update_boulder_run.)
    if game_level != 3 and not game_over and not game_won and not falling_to_next_level and player_z == level_floor:
        for spot in LEVEL_CHECKPOINTS[game_level]:
            if abs(player_x - spot[0]) < 40 and abs(player_y - spot[1]) < 40 and spot != (checkpoint_x, checkpoint_y):
                checkpoint_x = spot[0]
                checkpoint_y = spot[1]
                status_message = "Checkpoint reached. Press R to come back here."
                status_frames = 120

    # Level 1 hints pop up by themselves while keys are still missing (never over another message).
    if game_level == 1 and not game_over and not game_won and not (keys_found[0] and keys_found[1] and keys_found[2]):
        if status_frames == 0:
            hint_wait -= 1
            if hint_wait <= 0:
                for offset in range(3):
                    key_number = (hint_index + offset) % 3
                    if not keys_found[key_number]:
                        status_message = level1_hint(key_number)
                        status_frames = 300
                        hint_index = key_number + 1
                        break
                hint_wait = 180

    # Interactions are handled here so the keyboard callback only queues input.
    if use_request and not game_over and not game_won and not falling_to_next_level:
        if game_level == 1:
            if not pot_broken and abs(player_x - pot_x) < 78 and abs(player_y - pot_y) < 78:
                pot_broken = True
                key1_visible = True
                pot_piece_frames = 48
                status_message = "Pot broken. Take the key inside."
                status_frames = 150
            elif pot_broken and not keys_found[0] and abs(player_x - pot_x) < 72 and abs(player_y - pot_y) < 72:
                keys_found[0] = True
                score += 100
                status_message = "Keys collected: " + str(sum(keys_found)) + " of 3."
                status_frames = 120
            elif pushes(block_a_x, block_a_y):
                push = DIRS[player_angle // 90]
                if block_push_free(block_a_x + push[0] * 100, block_a_y + push[1] * 100, block_b_x, block_b_y):
                    block_a_x += push[0] * 100
                    block_a_y += push[1] * 100
                    status_message = "Block A pushed one tile."
                else:
                    status_message = "Block A will not move that way."
                status_frames = 90
            elif pushes(block_b_x, block_b_y):
                push = DIRS[player_angle // 90]
                if block_push_free(block_b_x + push[0] * 100, block_b_y + push[1] * 100, block_a_x, block_a_y):
                    block_b_x += push[0] * 100
                    block_b_y += push[1] * 100
                    status_message = "Block B pushed one tile."
                else:
                    status_message = "Block B will not move that way."
                status_frames = 90
            elif secret_wall_open and not keys_found[1] and abs(player_x) < 85 and abs(player_y - 355) < 85:
                keys_found[1] = True
                score += 100
                status_message = "Keys collected: " + str(sum(keys_found)) + " of 3."
                status_frames = 120
            elif not keys_found[2] and abs(player_x - high_block_x) < 75 and abs(player_y - high_block_y) < 75:
                if standing_surface == 1 or player_z >= level_floor + 65:
                    keys_found[2] = True
                    score += 100
                    status_message = "Keys collected: " + str(sum(keys_found)) + " of 3."
                    status_frames = 120
                else:
                    status_message = "Climb the stairs onto the high block first."
                    status_frames = 120
            elif arch_rise >= ARCH_UP and abs(player_x) < 120 and player_y < ARCH_Y + 50:
                game_level = 2
                level_floor = -220
                player_x = L2_START[0]
                player_y = L2_START[1]
                player_z = level_floor
                player_jumping = False  # E pressed mid-jump must not carry the jump into Level 2
                jump_velocity = 0
                standing_surface = 0
                checkpoint_x = player_x
                checkpoint_y = player_y
                door_opening = False
                door_angle = 0
                status_message = "Level 2. Use E at the locked door."
                status_frames = 180
            elif abs(player_x) < 120 and player_y < ARCH_Y + 50:
                status_message = "The arch opens when all three keys are found."
                status_frames = 120
            else:
                status_message = "Nothing usable is in front of you."
                status_frames = 90
        elif game_level == 2:
            if abs(player_x) < 125 and player_y > DOOR_Y - 110:
                if keys_found[0] and keys_found[1] and keys_found[2]:
                    door_opening = True
                    status_message = "The three keys open the door. It is a trap!"
                    status_frames = 210
                else:
                    status_message = "The door needs all three keys."
                    status_frames = 120
            else:
                status_message = "Move to the big door and press E."
                status_frames = 100
        elif game_level == 4 and abs(player_x - 120) < 110 and abs(player_y - 130) < 100:
            if not chest_opening:
                chest_opening = True
                status_message = "The treasure chest opens!"
                status_frames = 180
            else:
                status_message = "The treasure is already open."
                status_frames = 100
    use_request = False

    # Pushing both blocks onto their pads reveals key 2 and opens the secret wall.
    if game_level == 1 and {(block_a_x, block_a_y), (block_b_x, block_b_y)} == {(-100, 200), (100, 200)}:
        if not secret_wall_open:
            secret_wall_open = True
            status_message = "Puzzle solved. The secret wall is moving."
            status_frames = 180
    if game_level == 1 and keys_found == [True, True, True] and arch_rise < ARCH_UP:
        if arch_rise == 0:
            status_message = "All 3 keys found! The stone arch in the south rises: go under it and press E."
            status_frames = 240
        arch_rise += 2

    # Only reachable through the gap between the gate posts (x -66..66).
    if game_level == 3 and ghost_health == 0 and player_y > GATE_Y - 20 and abs(player_x) < 60 and not falling_to_next_level:
        game_level = 4
        level_floor = -660
        player_x = -300
        player_y = -430
        player_z = level_floor
        checkpoint_x = player_x
        checkpoint_y = player_y
        status_message = "Level 4. Find the treasure chest."
        status_frames = 180
        fireballs = []

    if game_level == 4 and chest_opening:
        if chest_lid_angle < 65:
            chest_lid_angle += 2
        if coins_frames < 150:
            coins_frames += 1
        if coins_frames >= 100 and not game_won:
            game_won = True
            score += 500
            status_message = "YOU FOUND THE TREASURE!"
            status_frames = 999999
        if game_won:
            arms_raise += 1
            win_camera_tick += 1
            if win_camera_tick >= 70:
                win_camera_tick = 0
                camera_orbit = (camera_orbit + 1) % 4

    if game_level == 3 and ghost_health == 0 and status_frames == 0:
        status_message = "Ghost defeated. Reach the open gate."
        status_frames = 150

    if lives <= 0:
        game_over = True
        status_message = "GAME OVER. Press R to restart at your checkpoint."
        status_frames = 999999
    if game_over:
        player_z -= 2

    glutPostRedisplay()


def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, window_width, window_height)  # draw over the whole window, whatever its size
    setupCamera()
    draw_shapes()

    # Count only keys that have actually been collected.
    key_total = sum(1 for key_found in keys_found if key_found)
    draw_text(12, 770, "LOST TEMPLE")
    draw_text(12, 744, "Level: " + str(game_level) + "   Lives: " + str(lives) + "   Keys collected: " + str(key_total) + " of 3   Score: " + str(score))
    if game_level == 1:
        draw_text(12, 718, "Find keys: break pot, solve block puzzle, climb the stairs to the high block.")
    elif game_level == 2:
        draw_text(12, 718, "Find the way through the maze to the big door. Crouch (C) under low beams. Q cheat shows the path.")
    elif game_level == 3:
        draw_text(12, 718, "Boulder hall, spikes, bridge, blade gates, then the ghost. Click: fireball, F: sword.")
        draw_text(12, 692, "Ghost health: " + str(ghost_health) + "/10")
    else:
        draw_text(12, 718, "Press E beside the chest to claim the treasure.")

    if status_frames > 0:
        draw_text(12, 668, status_message)
    if key_finder_cooldown > 0:
        draw_text(12, 642, "Cheat (Q) recharge: " + str(key_finder_cooldown // 60 + 1) + " sec")
    if map_visible:
        draw_text(700, 770, "MAP")
        draw_text(700, 744, "Explorer: " + str(int(player_x)) + ", " + str(int(player_y)))
        if game_level == 1:
            draw_text(700, 718, "Pot: west | blocks: center")
            draw_text(700, 692, "Secret key: north | high key: east")
        elif game_level == 2:
            draw_text(700, 718, "Big door: north")
        elif game_level == 3:
            draw_text(700, 718, "Ghost arena and gate: north")
            draw_text(700, 692, "Blades, bridge, spikes, boulder: south")
        else:
            draw_text(700, 718, "Treasure chest: east")

    draw_text(12, 36, "W/S move  A/D turn  Space jump  C crouch  E use  Q cheat  M map  P pause  V view  R back to checkpoint")
    draw_text(12, 12, "Arrow keys move camera | Right click changes view | Left click fireball (Level 3) | F sword")
    if paused:
        draw_text(430, 410, "PAUSED")
    if game_over:
        draw_text(300, 430, "GAME OVER - PRESS R TO RESTART AT CHECKPOINT")
    if game_won:
        draw_text(350, 430, "YOU FOUND THE TREASURE!")
        draw_text(420, 400, "FINAL SCORE: " + str(score))
        draw_text(400, 370, "PRESS R TO PLAY AGAIN")

    glutSwapBuffers()


def reshapeListener(width, height):
    # Called by GLUT when the window is resized or maximised to full screen.
    global window_width, window_height
    window_width = max(1, width)
    window_height = max(1, height)
    glutPostRedisplay()


def main():
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000, 800)
    glutInitWindowPosition(0, 0)
    wind = glutCreateWindow(b"Lost Temple - 3D OpenGL Intro")
    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)
    glutReshapeFunc(reshapeListener)  # follow the window when it is resized or made full screen
    glutMainLoop()


if __name__ == "__main__":
    main()