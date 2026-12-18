from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *

# Camera-related variables from the supplied 3D OpenGL intro template.
camera_pos = (0, 500, 500)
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

# Level 1: pot, secret wall, push blocks, high block, and moving platform.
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
moving_platform_x = 100
moving_platform_direction = 1
arch_rise = 0  # the exit arch grows out of the floor once all 3 keys are found
ARCH_UP = 160

# Level 2: door and falling floor.
# door_angle is the door's clock: 0..30 the keys fly into the keyholes, 30..50 they glow,
# 50..142 the halves swing open (angle - 50), then the floor tiles fall.
door_opening = False
door_angle = 0
trap_tiles = 0
trap_tick = 0

# Level 3: rolling boulder, blades, spikes, pit, and ghost boss.
# The boulder rolls south down the Level 3 hall (x = 0) toward the spawn point.
# Roll time + wait time = 360 frames, so it comes back every 6 seconds at 60 fps.
BOULDER_START_Y = -267  # hall exit (-215) minus the boulder radius (52): never pokes out of the hall
BOULDER_END_Y = -525
BOULDER_SPEED = 6
BOULDER_WAIT = 360 - (BOULDER_START_Y - BOULDER_END_Y) // BOULDER_SPEED
boulder_y = BOULDER_START_Y
boulder_active = False
boulder_wait = 360
blade1_angle = -35
blade2_angle = 25
blade3_angle = -10
blade1_direction = 1
blade2_direction = -1
blade3_direction = 1
spike_cycle = 0
ghost_x = 250
ghost_y = 260
ghost_health = 10
ghost_bob = 0
ghost_step_tick = 0
ghost_dash_frames = 0
fireballs = []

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
HEAD_STAND = 140
HEAD_CROUCH = 106
DIRS = [(0, 1), (1, 0), (0, -1), (-1, 0)]  # facing 0/90/180/270 -> walking direction
WALL_COLORS = [(0, 0, 0), (0.40, 0.33, 0.25), (0.33, 0.34, 0.38), (0.27, 0.27, 0.32), (0.50, 0.40, 0.22)]

LEVEL_SOLIDS = [
    [],
    # Level 1: two low dividers split the entry hall into zones.
    [(-230, -170, 220, 24, 0, 110),
     (430, 40, 24, 200, 0, 110)],
    # Level 2: a 10 x 10 maze of 100 unit cells; the explorer starts in the middle (-50, -150).
    # Generated once from a fixed seed: the shortest route is 46 cells with 4 low beams on it,
    # there are about 45 dead ends, and 9 loops so following one wall never reaches the door room.
    [(-400, -250, 24, 124, 0, 150),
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
     (-250, 400, 100, 24, 112, 142)],
    # Level 3: boulder hall (x -102..102, y -522..-215) with a hiding gap on each side,
    # a low beam over the hall exit, and a second low beam across the room.
    [(-102, -481, 24, 82, 0, 150), (-102, -287, 24, 145, 0, 150),
     (102, -426, 24, 192, 0, 150), (102, -232, 24, 35, 0, 150),
     (-150, -440, 72, 12, 0, 150), (-150, -360, 72, 12, 0, 150), (-186, -400, 12, 92, 0, 150),
     (150, -330, 72, 12, 0, 150), (150, -250, 72, 12, 0, 150), (186, -290, 12, 92, 0, 150),
     (0, -215, 204, 24, 112, 142),
     (0, 240, 1044, 24, 112, 142)],
    # Level 4: a treasure chamber with an entrance in the south wall.
    [(-250, 175, 24, 550, 0, 150), (330, 175, 24, 550, 0, 150), (40, 430, 604, 24, 0, 150),
     (-161, -100, 202, 24, 0, 150), (261, -100, 162, 24, 0, 150)],
]

# Things that stop the explorer but are drawn elsewhere (arch, door, gate, chest).
LEVEL_COLLIDERS = [
    [],
    [(-80, -505, 32, 42, 0, 190), (80, -505, 32, 42, 0, 190)],
    [(0, 440, 190, 34, 0, 185)],
    [(-80, 500, 28, 35, 0, 190), (80, 500, 28, 35, 0, 190)],
    [(120, 130, 110, 84, 0, 100)],
]


PILLARS = ((-420, -420), (-420, 420), (420, -420), (420, 420))  # corner pillars, same in every level
LEVEL_FLOORS = (0, 0, -220, -440, -660)
# Size 96 - 2 * PLAYER_R gives the pillars a 48 unit hit reach from their centre.
PILLAR_SOLIDS = [(p[0], p[1], 96 - 2 * PLAYER_R, 96 - 2 * PLAYER_R, 0, 161) for p in PILLARS]
# Everything that never moves, joined once instead of on every collision test.
LEVEL_BLOCKERS = [PILLAR_SOLIDS + LEVEL_SOLIDS[i] + LEVEL_COLLIDERS[i] for i in range(5)]


def active_solids():
    solids = LEVEL_BLOCKERS[game_level]
    if game_level == 1:
        if not pot_broken:
            solids = solids + [(pot_x, pot_y, 76, 76, 0, 63)]
        if not secret_wall_open:
            solids = solids + [(0, 285, 185, 26, 0, 150)]
    if game_level == 3 and ghost_health > 0:
        solids = solids + [(0, 500, 132, 16, 0, 190)]  # the gate stays shut until the ghost is beaten
    return solids


def block_push_free(x, y, other_x, other_y):
    # Can a push block (72 wide) move to (x, y)? Stays on the room's tile grid, clear of walls,
    # the other block, the high block, the moving platform's lane and the explorer.
    if abs(x) > 400 or abs(y) > 400:
        return False
    for s in active_solids():
        if abs(x - s[0]) < s[2] / 2 + 36 and abs(y - s[1]) < s[3] / 2 + 36:
            return False
    for rect in ((other_x, other_y, 36), (high_block_x, high_block_y, 55), (player_x, player_y, PLAYER_R)):
        if abs(x - rect[0]) < rect[2] + 36 and abs(y - rect[1]) < rect[2] + 36:
            return False
    return not (abs(x - 175) < 160 + 36 and abs(y + 260) < 45 + 36)  # platform travels x 15..335


def pushes(block_x, block_y):
    # E moves a block only from the floor, standing behind it in its lane and facing it.
    push = DIRS[player_angle // 90]
    ahead = (block_x - player_x) * push[0] + (block_y - player_y) * push[1]
    side = (block_x - player_x) * push[1] - (block_y - player_y) * push[0]
    return player_z == level_floor and 36 < ahead < 82 and abs(side) < 36 + PLAYER_R


def level_surfaces():
    # Things the explorer can stand on: (id, centre x, centre y, half x, half y, top z).
    # The ids match standing_surface: 1 high block, 2 moving platform, 3/4 push blocks.
    if game_level != 1:
        return []
    return [(1, high_block_x, high_block_y, 55, 55, 80),
            (2, moving_platform_x, -260, 65, 45, 32),
            (3, block_a_x, block_a_y, 36, 36, 84),
            (4, block_b_x, block_b_y, 36, 36, 84)]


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
    if abs(x) > 500 or abs(y) > 500:
        return 10000  # deeper than any overlap: never walk out of the room
    return body_hits(x, y, HEAD_CROUCH if player_crouched else HEAD_STAND)


def maze_path(x, y):
    # Level 2 Q cheat: cell centres of the shortest way from (x, y) to the door, found by a
    # breadth-first search over the 100 unit maze cells. Beams do not block: the explorer crouches.
    def cell(i, j):
        return (-450 + 100 * i, -450 + 100 * j)

    def open_between(a, b):
        mid_x = (a[0] + b[0]) / 2
        mid_y = (a[1] + b[1]) / 2
        for s in LEVEL_SOLIDS[2]:
            if s[4] == 0 and abs(mid_x - s[0]) < s[2] / 2 and abs(mid_y - s[1]) < s[3] / 2:
                return False
        return True

    start = (min(9, max(0, int((x + 500) // 100))), min(9, max(0, int((y + 500) // 100))))
    came_from = {start: None}
    queue = [start]
    for here in queue:  # the list grows while it is walked: a plain FIFO queue
        if abs(cell(*here)[0]) < 125 and cell(*here)[1] > 330:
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
SCONCES = [(-260, -522), (260, -522), (-260, 522), (260, 522),
           (-522, -260), (-522, 260), (522, -260), (522, 260)]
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
    if key not in sconce_glow:
        glow = 0
        for sconce in SCONCES:
            d2 = (x - sconce[0]) ** 2 + (y - sconce[1]) ** 2
            if d2 < 52900:
                glow += 1 - d2 / 52900
        sconce_glow[key] = glow
    glow = sconce_glow[key] * (0.9 + FLICKER[(frame_count // 5) % 6] * 0.05)
    torch = 0
    d2 = (x - player_x) ** 2 + (y - player_y) ** 2
    if d2 < 78400:
        torch = (1 - d2 / 78400) ** 2 * (0.94 + FLICKER[(frame_count // 3) % 6] * 0.03)
    tint = (0.62 + 0.55 * glow + 0.72 * torch,
            0.60 + 0.38 * glow + 0.54 * torch,
            0.68 + 0.16 * glow + 0.28 * torch)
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


FLOOR_COLORS = [None,
                ((0.36, 0.29, 0.20), (0.42, 0.34, 0.23)),
                ((0.28, 0.29, 0.31), (0.34, 0.35, 0.37)),
                ((0.24, 0.25, 0.28), (0.30, 0.31, 0.34)),
                ((0.37, 0.29, 0.15), (0.46, 0.35, 0.18))]  # (even tile, odd tile) per level


def floor_tile_missing(tile_x, tile_y):
    # The Level 3 pit, and the Level 2 tiles that disappear one by one after the door trap.
    if game_level == 3 and -1 <= tile_x <= 0 and -1 <= tile_y <= 0:
        return True
    if game_level == 2 and trap_tiles > 0 and -1 <= tile_x <= 0 and 2 <= tile_y <= 4:
        tile_number = (tile_x + 1) * 3 + (tile_y - 2)
        if tile_number < trap_tiles:
            return True
    return False


def draw_floor():
    # Stone tiles with dark grout between them; each tile a slightly different shade.
    # Corner light comes from the frame cache in light(), shared by the four tiles that meet there.
    colors = FLOOR_COLORS[game_level]
    if game_level == 3 and 70 <= spike_cycle <= 90:
        colors = ((0.65, 0.10, 0.12), (0.65, 0.10, 0.12))  # the floor flashes red before the spikes rise
    glBegin(GL_QUADS)
    for tile_x in range(-5, 5):
        for tile_y in range(-5, 5):
            if floor_tile_missing(tile_x, tile_y):
                continue
            base = colors[(tile_x + tile_y) % 2]
            shade = 1 + ((tile_x * 37 + tile_y * 61) % 5 - 2) * 0.035
            # Corners: (grid x, grid y, inset x, inset y, shade); the tile is lit brighter toward one corner.
            corners = ((tile_x, tile_y, 3, 3, 0.92), (tile_x + 1, tile_y, -3, 3, 1),
                       (tile_x + 1, tile_y + 1, -3, -3, 1.08), (tile_x, tile_y + 1, 3, -3, 1))
            for inset in (False, True):
                for corner in corners:
                    x = corner[0] * 100
                    y = corner[1] * 100
                    tint = light(x, y)
                    k = 0.4
                    if inset:
                        k = shade * corner[4]
                        x += corner[2]
                        y += corner[3]
                    glColor3f(base[0] * k * tint[0], base[1] * k * tint[1], base[2] * k * tint[2])
                    glVertex3f(x, y, level_floor)
    glEnd()


def draw_pit_shaft():
    # The Level 3 pit as a deep stone shaft fading into the dark. Drawn before the floor:
    # the floor then hides every part of it except what shows through the opening.
    bottom = level_floor - 240
    glBegin(GL_QUADS)
    for corner in ((-100, -100), (100, -100), (100, 100), (-100, 100)):
        glColor3f(0, 0, 0)
        glVertex3f(corner[0], corner[1], bottom)
        glVertex3f(corner[0], 0, bottom)
        glColor3f(0.24, 0.07, 0.03)  # faint ember glow far below
        glVertex3f(0, 0, bottom)
        glColor3f(0, 0, 0)
        glVertex3f(0, corner[1], bottom)
    stone = (0.34, 0.33, 0.36)
    bands = ((0, 0.9), (-50, 0.5), (-130, 0.18), (-240, 0))
    for wall in ((True, 100, camera_pos[1] < 100), (True, -100, camera_pos[1] > -100),
                 (False, 100, camera_pos[0] < 100), (False, -100, camera_pos[0] > -100)):
        if not wall[2]:
            continue
        for band in range(3):
            top_z = level_floor + bands[band][0]
            low_z = level_floor + bands[band + 1][0]
            face_vertex(wall[0], wall[1], -100, low_z, stone, bands[band + 1][1], True)
            face_vertex(wall[0], wall[1], 100, low_z, stone, bands[band + 1][1], True)
            face_vertex(wall[0], wall[1], 100, top_z, stone, bands[band][1], True)
            face_vertex(wall[0], wall[1], -100, top_z, stone, bands[band][1], True)
    glEnd()


def draw_pit_rim():
    # A worn stone lip around the opening (on the floor, so drawn after it).
    rim = (0.50, 0.47, 0.42)
    glBegin(GL_QUADS)
    for side in ((-112, -112, 112, -100), (-112, 100, 112, 112), (-112, -100, -100, 100), (100, -100, 112, 100)):
        vertex(side[0], side[1], level_floor, rim, 1, True)
        vertex(side[2], side[1], level_floor, rim, 1, True)
        vertex(side[2], side[3], level_floor, rim, 1, True)
        vertex(side[0], side[3], level_floor, rim, 1, True)
    glEnd()


def draw_checkpoints():
    # Level 3 checkpoint runes on the floor; the active one glows and pulses.
    pulse = abs(frame_count % 60 - 30) / 30.0
    glBegin(GL_QUADS)
    for spot in ((-300, -150), (-300, 40), (0, 330)):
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
    for sconce in SCONCES:
        index += 1
        sx = sconce[0]
        sy = sconce[1]
        if abs(sy) == 522:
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


def draw_cavern():
    # The temple sits in a cave: dark rock all round instead of empty black, warm where the
    # torchlight spills over the walls and fading to night-blue darkness above.
    low = level_floor - 300
    high = level_floor + 1000
    glBegin(GL_QUADS)
    for side in ((-1400, -1400, 1400, -1400), (1400, -1400, 1400, 1400),
                 (1400, 1400, -1400, 1400), (-1400, 1400, -1400, -1400)):
        glColor3f(0.05, 0.035, 0.03)
        glVertex3f(side[0], side[1], low)
        glVertex3f(side[2], side[3], low)
        glColor3f(0.17, 0.11, 0.07)
        glVertex3f(side[2], side[3], level_floor + 200)
        glVertex3f(side[0], side[1], level_floor + 200)
        glVertex3f(side[0], side[1], level_floor + 200)
        glVertex3f(side[2], side[3], level_floor + 200)
        glColor3f(0.02, 0.02, 0.05)
        glVertex3f(side[2], side[3], high)
        glVertex3f(side[0], side[1], high)
    glVertex3f(-1400, -1400, high)
    glVertex3f(1400, -1400, high)
    glVertex3f(1400, 1400, high)
    glVertex3f(-1400, 1400, high)
    glEnd()


def draw_rooms():
    # Room layout (shared job): cavern backdrop, pit shaft, floor, outer walls with sconces, pillars,
    # inner walls and beams. Drawn far to near: there is no depth test.
    frame_light.clear()  # the explorer and the torch flicker moved: light this frame afresh
    draw_cavern()
    if game_level == 3:
        draw_pit_shaft()
    draw_floor()
    if game_level == 3:
        draw_pit_rim()
        draw_checkpoints()
    # The explorer's shadow shrinks as they rise; none over a hole in the floor.
    if (not first_person or game_won) and player_z >= level_floor:
        if not floor_tile_missing(int(player_x // 100), int(player_y // 100)):
            draw_ground_shadow(player_x, player_y, max(9, 24 - (player_z - level_floor) * 0.08))

    wall = WALL_COLORS[game_level]
    wall_top = level_floor + 180
    gold = (0.78, 0.60, 0.26)
    for box in ((0, -545, 1100, 45), (0, 545, 1100, 45), (-545, 0, 45, 1100), (545, 0, 45, 1100)):
        shade_box(box[0], box[1], level_floor, box[2], box[3], 180, wall, camera_pos, True, True)
    # Gold frieze along the top of each wall, facing into the room.
    glBegin(GL_QUADS)
    for side in ((True, -522.5, 0.92), (True, 522.5, 0.80), (False, -522.5, 0.72), (False, 522.5, 0.86)):
        stone_face(side[0], side[1], -522.5, 522.5, wall_top - 32, wall_top - 22, gold, side[2], True, False)
    glEnd()
    draw_sconces()
    draw_blockers(False)


view_targets = []  # (x, y) of every object drawn this frame that a pillar, wall or beam can hide
draw_pass = 'near'  # draw_objects pass: 'list' records view_targets, 'far' hidden objects, 'near' the rest


def view_hidden(x, y):
    # Does a pillar, inner wall or beam stand between the camera and (x, y)?
    for pillar_x, pillar_y in PILLARS:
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
    pillar = (0.50, 0.44, 0.36)
    for pillar_x, pillar_y in PILLARS:
        if hides_target(pillar_x, pillar_y, 80, 80) != in_front:
            continue
        shade_box(pillar_x, pillar_y, level_floor, 72, 72, 14, (0.40, 0.35, 0.29), camera_pos)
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
            glColor3f(0.45, 0.45, 0.43)
            glPushMatrix()
            glTranslatef(object_x, object_y, level_floor + 42)
            glScalef(72, 72, 84)
            glutSolidCube(1)
            glPopMatrix()

        # Secret wall slides upward when both blocks reach their buttons.
        if (not secret_wall_open or secret_wall_slide < 150) and shown(0, 285):
            glColor3f(0.34, 0.32, 0.30)
            glPushMatrix()
            glTranslatef(0, 285, level_floor + 80 + secret_wall_slide)
            glScalef(185, 26, 150)
            glutSolidCube(1)
            glPopMatrix()

        # High block and moving platform.
        if shown(high_block_x, high_block_y):
            glColor3f(0.46, 0.46, 0.44)
            glPushMatrix()
            glTranslatef(high_block_x, high_block_y, level_floor + 40)
            glScalef(110, 110, 80)
            glutSolidCube(1)
            glPopMatrix()
        if shown(moving_platform_x, -260):
            glColor3f(0.34, 0.56, 0.58)
            glPushMatrix()
            glTranslatef(moving_platform_x, -260, level_floor + 18)
            glScalef(130, 90, 28)
            glutSolidCube(1)
            glPopMatrix()

        # Exit arch at the south side: low stubs until all 3 keys are found, then it rises.
        arch_height = 30 + arch_rise
        glColor3f(0.63, 0.51, 0.28)
        for side_x in (-80, 80):
            if not shown(side_x, -505):
                continue
            glPushMatrix()
            glTranslatef(side_x, -505, level_floor + arch_height / 2)
            glScalef(32, 42, arch_height)
            glutSolidCube(1)
            glPopMatrix()
        if shown(0, -505):
            glColor3f(0.63, 0.51, 0.28)
            glPushMatrix()
            glTranslatef(0, -505, level_floor + arch_height - 2)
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

    # Level 2 double door and its trap: always drawn after the maze walls, so the door shows
    # through them as the goal to head for.
    if game_level == 2 and draw_pass == 'near':
        if key_finder_frames > 0:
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
        # The wall behind the door first: with no depth test it would paint over the door.
        glColor3f(0.40, 0.40, 0.42)
        glPushMatrix()
        glTranslatef(0, 500, level_floor + 90)
        glScalef(260, 70, 180)
        glutSolidCube(1)
        glPopMatrix()
        # Door halves swing toward the explorer on hinges at their outer edges (x -91 and 91).
        swing = max(0, door_angle - 50)
        glColor3f(0.49, 0.37, 0.20)
        for hinge in (-1, 1):
            glPushMatrix()
            glTranslatef(hinge * 91, 440, level_floor + 95)
            glRotatef(hinge * swing, 0, 0, 1)
            glTranslatef(-hinge * 43, 0, 0)
            glScalef(86, 30, 185)
            glutSolidCube(1)
            glPopMatrix()
        # Keyholes. Using the door makes the 3 keys fly from the explorer into them and glow.
        if door_angle <= 50:
            t = min(1.0, door_angle / 30.0) if door_opening else 1.0
            for hole_x in (-46, 0, 46):
                if not door_opening:
                    glColor3f(0.10, 0.08, 0.05)
                elif t < 1 or frame_count % 10 < 5:
                    glColor3f(1.0, 0.79, 0.10)
                else:
                    glColor3f(1.0, 0.97, 0.60)
                glPushMatrix()
                glTranslatef(player_x + (hole_x - player_x) * t, player_y + (420 - player_y) * t,
                             player_z + 80 + (level_floor - 15 - player_z) * t)
                glScalef(14, 12, 14)
                glutSolidCube(1)
                glPopMatrix()

    # Level 3: swinging blades, spike strip, boulder, and ghost boss.
    if game_level == 3:
        for blade_index in range(3):
            if blade_index == 0:
                blade_x = -250
                blade_angle = blade1_angle
            elif blade_index == 1:
                blade_x = 0
                blade_angle = blade2_angle
            else:
                blade_x = 250
                blade_angle = blade3_angle
            if not shown(blade_x, 140):
                continue
            glColor3f(0.48, 0.48, 0.51)
            glPushMatrix()
            glTranslatef(blade_x, 140, level_floor + 175)
            glRotatef(blade_angle, 0, 1, 0)
            glTranslatef(0, 0, -95)
            gluCylinder(quadric, 7, 7, 125, 8, 1)
            glTranslatef(0, 0, -18)
            glScalef(18, 110, 12)
            glutSolidCube(1)
            glPopMatrix()

        for spike_index in range(5):
            spike_height = 8
            if 90 <= spike_cycle <= 140:
                spike_height = 72
            spike_x = (spike_index - 2) * 60
            if not shown(spike_x, -150):
                continue
            glColor3f(0.64, 0.65, 0.67)
            glPushMatrix()
            glTranslatef(spike_x, -150, level_floor + 2)
            gluCylinder(quadric, 20, 0, spike_height, 8, 1)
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

            # Bright red eyes; they become more intense as the boss weakens.
            if ghost_health <= 3:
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
            if not shown(gate_x, 500):
                continue
            glPushMatrix()
            glTranslatef(gate_x, 500, level_floor + 95)
            glScalef(28, 35, 190)
            glutSolidCube(1)
            glPopMatrix()
        if shown(0, 500):
            glPushMatrix()
            glTranslatef(0, 500, level_floor + 188)
            glScalef(190, 35, 25)
            glutSolidCube(1)
            glPopMatrix()
            if ghost_health > 0:
                glColor3f(0.22, 0.20, 0.20)
                glPushMatrix()
                glTranslatef(0, 500, level_floor + 88)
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


SKIN = (0.86, 0.66, 0.46)
JACKET = (0.46, 0.29, 0.14)
SHIRT = (0.80, 0.70, 0.48)
PANTS = (0.36, 0.33, 0.25)
BOOTS = (0.22, 0.14, 0.08)
HAT = (0.42, 0.28, 0.14)


def draw_explorer():
    # Feet stand on player_z. The body turns smoothly: turn_visual is the angle still to go.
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

    # Legs hang from the hips and swing opposite to each other: trousers, boots, feet.
    for side in (-near_side, near_side):
        glPushMatrix()
        glTranslatef(side * 11, 0, hip)
        glRotatef(leg_bend + side * walk_phase * 0.8, 1, 0, 0)
        glRotatef(180, 1, 0, 0)
        glColor3f(PANTS[0], PANTS[1], PANTS[2])
        gluCylinder(quadric, 9.5, 7.5, 26, 10, 1)
        glTranslatef(0, 0, 25)
        glColor3f(BOOTS[0], BOOTS[1], BOOTS[2])
        gluCylinder(quadric, 8.5, 8.5, 13, 10, 1)
        glTranslatef(0, -5, 10)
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
    shade_box(0, 0, 0, 36, 22, 8, (0.18, 0.11, 0.06), cam, False)
    shade_box(0, 0, 8, 36, 22, torso_height - 8, JACKET, cam, False)
    if in_front:
        # Open jacket over a khaki shirt, and a brass belt buckle.
        glBegin(GL_QUADS)
        glColor3f(SHIRT[0], SHIRT[1], SHIRT[2])
        glVertex3f(-1, 11.2, 8)
        glVertex3f(1, 11.2, 8)
        glVertex3f(8, 11.2, torso_height)
        glVertex3f(-8, 11.2, torso_height)
        glColor3f(0.92, 0.72, 0.28)
        glVertex3f(-4, 11.3, 1)
        glVertex3f(4, 11.3, 1)
        glVertex3f(4, 11.3, 7)
        glVertex3f(-4, 11.3, 7)
        glEnd()
    else:
        draw_backpack(torso_height, cam)

    # Head: neck, face (from the front) or hair (from behind), and a brimmed hat.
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
            glTranslatef(eye, 17, 3)
            gluSphere(quadric, 2.6, 6, 6)
            glPopMatrix()
        glColor3f(SKIN[0] * 0.85, SKIN[1] * 0.8, SKIN[2] * 0.75)
        glPushMatrix()
        glTranslatef(0, 19, -3)
        gluSphere(quadric, 3.6, 6, 6)
        glPopMatrix()
    else:
        glColor3f(0.30, 0.19, 0.10)
        glPushMatrix()
        glTranslatef(0, -5, 1)
        gluSphere(quadric, 17, 12, 10)
        glPopMatrix()
    glTranslatef(0, 0, 9)
    glColor3f(HAT[0] * 0.8, HAT[1] * 0.8, HAT[2] * 0.8)
    glPushMatrix()
    glScalef(1, 1, 0.1)
    gluSphere(quadric, 31, 18, 6)
    glPopMatrix()
    glColor3f(HAT[0], HAT[1], HAT[2])
    gluCylinder(quadric, 17, 14, 15, 14, 1)
    glColor3f(0.14, 0.09, 0.05)
    gluCylinder(quadric, 17.4, 16.6, 4.5, 14, 1)
    glTranslatef(0, 0, 15)
    glColor3f(HAT[0] * 1.1, HAT[1] * 1.1, HAT[2] * 1.1)
    glScalef(1, 1, 0.3)
    gluSphere(quadric, 14, 12, 6)
    glPopMatrix()

    draw_arm(near_side, torso_height, arm_swing)
    glPopMatrix()
    glPopMatrix()


def draw_backpack(torso_height, cam):
    # Canvas pack on the back with a red bedroll strapped on top.
    shade_box(0, -16, torso_height * 0.2, 28, 12, torso_height * 0.68, (0.38, 0.35, 0.22), cam, False)
    glColor3f(0.62, 0.20, 0.14)
    glPushMatrix()
    glTranslatef(-16, -16, torso_height * 0.88 + 6)
    glRotatef(90, 0, 1, 0)
    gluCylinder(quadric, 7, 7, 32, 10, 1)
    glPopMatrix()


def draw_arm(side, torso_height, arm_swing):
    # side = -1 left arm, side = 1 right arm (holds the torch, tilted forward).
    glPushMatrix()
    glTranslatef(side * 25, 0, torso_height - 8)
    glColor3f(JACKET[0], JACKET[1], JACKET[2])
    gluSphere(quadric, 9, 10, 8)
    if game_won:
        glRotatef(min(arms_raise * 3, 165), 1, 0, 0)  # both arms rise over the head and stay up
    elif side == 1:
        glRotatef(35 - arm_swing * 0.3, 1, 0, 0)
    else:
        glRotatef(arm_swing * 0.8, 1, 0, 0)
    glRotatef(180, 1, 0, 0)
    gluCylinder(quadric, 8, 7, 20, 10, 1)
    glTranslatef(0, 0, 20)
    glColor3f(SKIN[0], SKIN[1], SKIN[2])
    gluCylinder(quadric, 6, 5.5, 19, 10, 1)
    glTranslatef(0, 0, 20)
    gluSphere(quadric, 6.5, 8, 8)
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


def keyboardListener(key, x, y):
    global move_request, move_frames, turn_request
    global jump_request, crouch_request, use_request, pause_request
    global map_request, key_finder_request, restart_request
    global camera_toggle_request
    key = key.lower()
    if paused and key in (b'w', b's', b'a', b'd', b' ', b'c', b'v', b'e', b'q'):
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
    gluPerspective(fovY, 1.25, 0.1, 2200)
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
        camera_x = max(-505, min(505, camera_x))
        camera_y = max(-505, min(505, camera_y))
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
            # Already overlapping something (pushed block, moving platform)? Only moves that
            # make the overlap smaller are allowed, so the explorer walks out, never deeper in.
            blocked_next = move_blocked(next_x, next_y)
            if blocked_next == 0 or blocked_next < move_blocked(player_x, player_y):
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
            status_message = "Crouching: you fit under low beams and blades."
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

    # Gravity and landing on blocks and platforms. Edge margin = PLAYER_R, same as body_hits,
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
        if boulder_wait == 90 and player_y < -100:
            status_message = "A boulder is coming! Hide in a side gap."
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

    # The central floor opening drops an explorer who walks into it.
    if not player_jumping and abs(player_x) < 72 and abs(player_y) < 72:
        player_z -= 7
        if player_z < level_floor - 75:
            hit_explorer("You fell into the pit. Checkpoint restored.", 70)

    # The boulder costs 1 life unless the explorer hides in a side gap.
    if boulder_active and not game_over and damage_cooldown == 0 and abs(player_x) < 80 and abs(player_y - boulder_y) < 60:
        hit_explorer("Boulder hit. Use the side gap.", 90)

    # Checkpoints: the room is split by the low beam (y 240) and the spike strip (y -100).
    # Entering a zone, from either side, makes its safe spot (clear of every trap) the checkpoint.
    if player_z == level_floor:
        zone = (-300, -150)  # south: spikes and boulder hall
        if player_y > 240:
            zone = (0, 330)  # north: landing spot and gate
        elif player_y > -100:
            zone = (-300, 40)  # middle: blades and pit
        if zone != (checkpoint_x, checkpoint_y):
            checkpoint_x, checkpoint_y = zone
            status_message = "Checkpoint reached."
            status_frames = 90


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
    global moving_platform_x, moving_platform_direction, arch_rise
    global door_opening, door_angle, trap_tiles, trap_tick
    global boulder_y, boulder_active, boulder_wait
    global blade1_angle, blade2_angle, blade3_angle
    global blade1_direction, blade2_direction, blade3_direction, spike_cycle
    global ghost_x, ghost_y, ghost_health, ghost_bob, ghost_step_tick, ghost_dash_frames
    global fireballs, key_finder_frames, key_finder_cooldown
    global chest_opening, chest_lid_angle, coins_frames, win_camera_tick, arms_raise

    frame_count += 1

    if restart_request:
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
        pot_broken = False
        pot_piece_frames = 0
        key1_visible = False
        secret_wall_open = False
        secret_wall_slide = 0
        block_a_x = -100
        block_a_y = 0
        block_b_x = 100
        block_b_y = 0
        moving_platform_x = 100
        moving_platform_direction = 1
        arch_rise = 0
        door_opening = False
        door_angle = 0
        trap_tiles = 0
        trap_tick = 0
        boulder_y = BOULDER_START_Y
        boulder_active = False
        boulder_wait = 360
        blade1_angle = -35
        blade2_angle = 25
        blade3_angle = -10
        blade1_direction = 1
        blade2_direction = -1
        blade3_direction = 1
        spike_cycle = 0
        ghost_x = 250
        ghost_y = 260
        ghost_health = 10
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
    platform_old_x = moving_platform_x  # used below to carry an explorer standing on the platform
    update_explorer()
    update_camera()

    # All moving scene pieces advance here, without a GLUT timer callback.
    moving_platform_x += moving_platform_direction * 2
    if moving_platform_x > 270 or moving_platform_x < 80:
        moving_platform_direction = -moving_platform_direction
    # An explorer standing on the platform rides along with it, and one it runs into on the
    # floor is shoved along instead of passed through (unless a wall is in the way).
    platform_dx = moving_platform_x - platform_old_x
    rides = standing_surface == 2 and not player_jumping
    shoved = player_z - level_floor < 26 and (player_x - moving_platform_x) * platform_dx > 0 \
        and abs(player_x - moving_platform_x) < 65 + PLAYER_R and abs(player_y + 260) < 45 + PLAYER_R
    if game_level == 1 and (rides or shoved):
        ride_x = player_x + platform_dx
        if move_blocked(ride_x, player_y) <= move_blocked(player_x, player_y):
            player_x = ride_x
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
            player_x = 0
            player_y = 330
            trap_tiles = 0
            trap_tick = 0
            status_message = "The floor was a trap. Survive Level 3."
            status_frames = 240
    if falling_to_next_level:
        player_z -= 9
        if player_z <= level_floor:
            player_z = level_floor
            falling_to_next_level = False
            player_x = 0
            player_y = 330
            checkpoint_x = 0
            checkpoint_y = 330

    if game_level == 3:
        spike_cycle = (spike_cycle + 1) % 180
        blade1_angle += blade1_direction * 3
        blade2_angle += blade2_direction * 2
        blade3_angle += blade3_direction * 4
        if blade1_angle > 55 or blade1_angle < -55:
            blade1_direction = -blade1_direction
        if blade2_angle > 50 or blade2_angle < -50:
            blade2_direction = -blade2_direction
        if blade3_angle > 60 or blade3_angle < -60:
            blade3_direction = -blade3_direction

        update_boulder_run()

        ghost_bob += 1
        if ghost_bob > 24:
            ghost_bob = -24
        if ghost_health > 0:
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
            if hit_ghost:
                ghost_health -= 1
                score += 25
                if ghost_health < 0:
                    ghost_health = 0
                ghost_x += ball[3] * 2
                ghost_y += ball[4] * 2
                status_message = "Ghost hit. Health: " + str(ghost_health)
                status_frames = 90
            elif abs(ball[0]) < 560 and abs(ball[1]) < 560:
                remaining_fireballs.append(ball)
        fireballs = remaining_fireballs

        # Blades, spikes and the ghost: each hit costs 1 life and restores the checkpoint.
        if damage_cooldown == 0 and not game_over and not falling_to_next_level:
            under_blade = (abs(player_x + 250) < 40 and abs(blade1_angle) < 42) or \
                (abs(player_x) < 40 and abs(blade2_angle) < 42) or \
                (abs(player_x - 250) < 40 and abs(blade3_angle) < 42)
            if under_blade and not player_crouched and not player_jumping and abs(player_y - 140) < 42:
                hit_explorer("A swinging blade hit you.", 90)
            elif 90 <= spike_cycle <= 140 and not player_jumping and abs(player_y + 150) < 45 and abs(player_x) < 150:
                score = max(0, score - 10)
                hit_explorer("The floor spikes caught you.", 90)
            elif ghost_health > 0 and abs(player_x - ghost_x) < 48 and abs(player_y - ghost_y) < 48:
                hit_explorer("The ghost touched you.", 90)
    else:
        fire_request = False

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
                    status_message = "Jump onto the high block first."
                    status_frames = 120
            elif arch_rise >= ARCH_UP and abs(player_x) < 120 and player_y < -455:
                game_level = 2
                level_floor = -220
                player_x = -50
                player_y = -150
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
            elif abs(player_x) < 120 and player_y < -455:
                status_message = "The arch opens when all three keys are found."
                status_frames = 120
            else:
                status_message = "Nothing usable is in front of you."
                status_frames = 90
        elif game_level == 2:
            if abs(player_x) < 125 and player_y > 330:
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
    if game_level == 3 and ghost_health == 0 and player_y > 470 and abs(player_x) < 60 and not falling_to_next_level:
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
        status_message = "GAME OVER. Press R to restart."
        status_frames = 999999
    if game_over:
        player_z -= 2

    glutPostRedisplay()


def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, 1000, 800)
    setupCamera()
    draw_shapes()

    # Count only keys that have actually been collected.
    key_total = sum(1 for key_found in keys_found if key_found)
    draw_text(12, 770, "LOST TEMPLE")
    draw_text(12, 744, "Level: " + str(game_level) + "   Lives: " + str(lives) + "   Keys collected: " + str(key_total) + " of 3   Score: " + str(score))
    if game_level == 1:
        draw_text(12, 718, "Find keys: break pot, solve block puzzle, jump onto the high block.")
    elif game_level == 2:
        draw_text(12, 718, "Find the way through the maze to the big door. Crouch (C) under low beams. Q cheat shows the path.")
    elif game_level == 3:
        draw_text(12, 718, "Dodge blades/spikes/boulder. Left click fireballs at the ghost.")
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
            draw_text(700, 718, "Ghost/gate: north")
            draw_text(700, 692, "Pit: center | spike strip: south")
        else:
            draw_text(700, 718, "Treasure chest: east")

    draw_text(12, 36, "W/S move  A/D turn  Space jump  C crouch  E use  Q cheat  M map  P pause  V view  R restart")
    draw_text(12, 12, "Arrow keys move camera | Right click changes view | Left click throws fireball in Level 3")
    if paused:
        draw_text(430, 410, "PAUSED")
    if game_over:
        draw_text(385, 430, "GAME OVER - PRESS R")
    if game_won:
        draw_text(350, 430, "YOU FOUND THE TREASURE!")
        draw_text(420, 400, "FINAL SCORE: " + str(score))
        draw_text(400, 370, "PRESS R TO PLAY AGAIN")

    glutSwapBuffers()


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
    glutMainLoop()


if __name__ == "__main__":
    main()
