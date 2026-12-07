from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *

# Camera-related variables from the supplied 3D OpenGL intro template.
camera_pos = (0, 500, 500)
fovY = 85
GRID_LENGTH = 600
rand_var = 423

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
turn_frames = 0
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

# Level 2: door and falling floor.
door_opening = False
door_angle = 0
trap_tiles = 0
trap_tick = 0

# Level 3: rolling boulder, blades, spikes, pit, and ghost boss.
boulder_y = -500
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
    # Tiled floor. The Level 2 tiles disappear one by one after the door trap.
    glBegin(GL_QUADS)
    for tile_x in range(-5, 5):
        for tile_y in range(-5, 5):
            skip_tile = False
            if game_level == 3 and -1 <= tile_x <= 0 and -1 <= tile_y <= 0:
                skip_tile = True
            if game_level == 2 and trap_tiles > 0 and -1 <= tile_x <= 0 and 2 <= tile_y <= 4:
                tile_number = (tile_x + 1) * 3 + (tile_y - 2)
                if tile_number < trap_tiles:
                    skip_tile = True
            if skip_tile:
                continue
            if game_level == 1:
                if (tile_x + tile_y) % 2 == 0:
                    glColor3f(0.36, 0.29, 0.20)
                else:
                    glColor3f(0.42, 0.34, 0.23)
            elif game_level == 2:
                if trap_tiles >= 2 and 70 <= spike_cycle <= 90:
                    glColor3f(0.65, 0.12, 0.10)
                elif (tile_x + tile_y) % 2 == 0:
                    glColor3f(0.28, 0.29, 0.31)
                else:
                    glColor3f(0.34, 0.35, 0.37)
            elif game_level == 3:
                if 70 <= spike_cycle <= 90:
                    glColor3f(0.65, 0.10, 0.12)
                elif (tile_x + tile_y) % 2 == 0:
                    glColor3f(0.24, 0.25, 0.28)
                else:
                    glColor3f(0.30, 0.31, 0.34)
            else:
                if (tile_x + tile_y) % 2 == 0:
                    glColor3f(0.37, 0.29, 0.15)
                else:
                    glColor3f(0.46, 0.35, 0.18)
            x0 = tile_x * 100
            x1 = x0 + 100
            y0 = tile_y * 100
            y1 = y0 + 100
            glVertex3f(x0, y0, level_floor)
            glVertex3f(x1, y0, level_floor)
            glVertex3f(x1, y1, level_floor)
            glVertex3f(x0, y1, level_floor)
    glEnd()

    # Temple walls and pillars.
    wall_height = 180
    wall_center = level_floor + wall_height / 2
    glColor3f(0.30, 0.27, 0.24)
    glPushMatrix()
    glTranslatef(0, -545, wall_center)
    glScalef(1100, 45, wall_height)
    glutSolidCube(1)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(0, 545, wall_center)
    glScalef(1100, 45, wall_height)
    glutSolidCube(1)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(-545, 0, wall_center)
    glScalef(45, 1100, wall_height)
    glutSolidCube(1)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(545, 0, wall_center)
    glScalef(45, 1100, wall_height)
    glutSolidCube(1)
    glPopMatrix()

    for pillar_x in (-420, 420):
        for pillar_y in (-420, 420):
            glColor3f(0.40, 0.35, 0.29)
            glPushMatrix()
            glTranslatef(pillar_x, pillar_y, level_floor + 75)
            glScalef(58, 58, 150)
            glutSolidCube(1)
            glPopMatrix()
            glColor3f(0.56, 0.46, 0.34)
            glPushMatrix()
            glTranslatef(pillar_x, pillar_y, level_floor + 154)
            glScalef(78, 78, 18)
            glutSolidCube(1)
            glPopMatrix()

    # Level 1 puzzle objects.
    if game_level == 1:
        # Pot with a key hidden inside.
        if not pot_broken:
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
            glColor3f(0.45, 0.45, 0.43)
            glPushMatrix()
            glTranslatef(object_x, object_y, level_floor + 42)
            glScalef(72, 72, 84)
            glutSolidCube(1)
            glPopMatrix()

        # Secret wall slides upward when both blocks reach their buttons.
        if not secret_wall_open or secret_wall_slide < 150:
            glColor3f(0.34, 0.32, 0.30)
            glPushMatrix()
            glTranslatef(0, 285, level_floor + 80 + secret_wall_slide)
            glScalef(185, 26, 150)
            glutSolidCube(1)
            glPopMatrix()

        # High block and moving platform.
        glColor3f(0.46, 0.46, 0.44)
        glPushMatrix()
        glTranslatef(high_block_x, high_block_y, level_floor + 40)
        glScalef(110, 110, 80)
        glutSolidCube(1)
        glPopMatrix()
        glColor3f(0.34, 0.56, 0.58)
        glPushMatrix()
        glTranslatef(moving_platform_x, -260, level_floor + 18)
        glScalef(130, 90, 28)
        glutSolidCube(1)
        glPopMatrix()

        # Entry arch at the south side.
        glColor3f(0.63, 0.51, 0.28)
        for side_x in (-80, 80):
            glPushMatrix()
            glTranslatef(side_x, -505, level_floor + 95)
            glScalef(32, 42, 190)
            glutSolidCube(1)
            glPopMatrix()
        glPushMatrix()
        glTranslatef(0, -505, level_floor + 188)
        glScalef(190, 42, 28)
        glutSolidCube(1)
        glPopMatrix()

        # Three spinning golden keys.
        for key_index in range(3):
            show_key = False
            key_x = 0
            key_y = 0
            key_z = level_floor + 80 + key_finder_frames % 8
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
                key_z = level_floor + 112 + key_finder_frames % 8
            if show_key:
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
                if key_index == 0 and pot_broken:
                    beam_x = pot_x
                    beam_y = pot_y
                    beam_z = level_floor
                    glColor3f(1.0, 0.92, 0.25)
                    glPushMatrix()
                    glTranslatef(beam_x, beam_y, beam_z)
                    gluCylinder(quadric, 8, 2, 185, 8, 1)
                    glPopMatrix()
                if key_index == 1:
                    glColor3f(1.0, 0.92, 0.25)
                    glPushMatrix()
                    glTranslatef(0, 355, level_floor)
                    gluCylinder(quadric, 8, 2, 185, 8, 1)
                    glPopMatrix()
                if key_index == 2:
                    glColor3f(1.0, 0.92, 0.25)
                    glPushMatrix()
                    glTranslatef(high_block_x, high_block_y, level_floor)
                    gluCylinder(quadric, 8, 2, 205, 8, 1)
                    glPopMatrix()

    # Level 2 double door and its trap.
    if game_level == 2:
        glColor3f(0.49, 0.37, 0.20)
        glPushMatrix()
        glTranslatef(-48, 440, level_floor + 95)
        glRotatef(-door_angle, 0, 0, 1)
        glScalef(86, 30, 185)
        glutSolidCube(1)
        glPopMatrix()
        glPushMatrix()
        glTranslatef(48, 440, level_floor + 95)
        glRotatef(door_angle, 0, 0, 1)
        glScalef(86, 30, 185)
        glutSolidCube(1)
        glPopMatrix()
        for hole_x in (-46, 0, 46):
            glColor3f(1.0, 0.79, 0.10)
            glPushMatrix()
            glTranslatef(hole_x, 420, level_floor + 65)
            glScalef(14, 12, 14)
            glutSolidCube(1)
            glPopMatrix()
        glColor3f(0.40, 0.40, 0.42)
        glPushMatrix()
        glTranslatef(0, 500, level_floor + 90)
        glScalef(260, 70, 180)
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
            glColor3f(0.64, 0.65, 0.67)
            glPushMatrix()
            glTranslatef(spike_x, -150, level_floor + 2)
            gluCylinder(quadric, 20, 0, spike_height, 8, 1)
            glPopMatrix()

        if boulder_active:
            glColor3f(0.40, 0.39, 0.37)
            glPushMatrix()
            glTranslatef(0, boulder_y, level_floor + 48)
            glRotatef(frame_count * 7, 1, 0, 0)
            gluSphere(quadric, 52, 12, 12)
            glPopMatrix()

        # The pit is an empty floor tile at the center of Level 3.
        glColor3f(0.07, 0.07, 0.09)
        glBegin(GL_QUADS)
        glVertex3f(-100, -100, level_floor + 1)
        glVertex3f(100, -100, level_floor + 1)
        glVertex3f(100, 100, level_floor + 1)
        glVertex3f(-100, 100, level_floor + 1)
        glEnd()

        if ghost_health > 0:
            if ghost_health <= 3:
                glColor3f(0.73, 0.16, 0.55)
            else:
                glColor3f(0.54, 0.83, 0.94)
            glPushMatrix()
            glTranslatef(ghost_x, ghost_y, level_floor + 80 + ghost_bob)
            gluSphere(quadric, 46, 14, 14)
            glTranslatef(0, 0, 42)
            gluSphere(quadric, 34, 12, 12)
            glColor3f(0.80, 0.82, 0.92)
            glTranslatef(0, 0, -85)
            glRotatef(180, 1, 0, 0)
            gluCylinder(quadric, 25, 0, 62, 10, 2)
            glColor3f(0.05, 0.05, 0.08)
            glTranslatef(-14, -32, 44)
            gluSphere(quadric, 6, 8, 8)
            glTranslatef(28, 0, 0)
            gluSphere(quadric, 6, 8, 8)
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
            glPushMatrix()
            glTranslatef(gate_x, 500, level_floor + 95)
            glScalef(28, 35, 190)
            glutSolidCube(1)
            glPopMatrix()
        glPushMatrix()
        glTranslatef(0, 500, level_floor + 188)
        glScalef(190, 35, 25)
        glutSolidCube(1)
        glPopMatrix()

    # Level 4 treasure chest and its primitive coin effects.
    if game_level == 4:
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
        glColor3f(1.0, 0.30, 0.04)
        glPushMatrix()
        glTranslatef(ball[0], ball[1], ball[2])
        gluSphere(quadric, 13, 10, 10)
        glPopMatrix()

    # Explorer built from the allowed sphere, cube, and cylinder primitives.
    torso_height = 62
    if player_crouched:
        torso_height = 38
    glPushMatrix()
    glTranslatef(player_x, player_y, player_z + torso_height / 2 + 20)
    glRotatef(player_angle, 0, 0, 1)
    glColor3f(0.48, 0.29, 0.14)
    glPushMatrix()
    glScalef(38, 27, torso_height)
    glutSolidCube(1)
    glPopMatrix()
    glColor3f(0.79, 0.63, 0.43)
    glPushMatrix()
    glTranslatef(0, 0, torso_height / 2 + 23)
    gluSphere(quadric, 21, 12, 12)
    glPopMatrix()

    arm_swing = walk_phase
    if game_won and arms_raise < 70:
        arm_swing = -55
    glColor3f(0.68, 0.48, 0.30)
    glPushMatrix()
    glTranslatef(-25, 0, 10)
    glRotatef(arm_swing, 1, 0, 0)
    gluCylinder(quadric, 8, 6, 42, 8, 1)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(25, 0, 10)
    glRotatef(-arm_swing, 1, 0, 0)
    gluCylinder(quadric, 8, 6, 42, 8, 1)
    glColor3f(1.0, 0.42, 0.05)
    glTranslatef(0, 0, 43)
    gluSphere(quadric, 10, 8, 8)
    glColor3f(1.0, 0.78, 0.14)
    glTranslatef(0, 0, 13)
    gluSphere(quadric, 6, 8, 8)
    glPopMatrix()

    glColor3f(0.23, 0.25, 0.29)
    glPushMatrix()
    glTranslatef(-12, 0, -18)
    glRotatef(-walk_phase, 1, 0, 0)
    gluCylinder(quadric, 10, 7, 40, 8, 1)
    glPopMatrix()
    glPushMatrix()
    glTranslatef(12, 0, -18)
    glRotatef(walk_phase, 1, 0, 0)
    gluCylinder(quadric, 10, 7, 40, 8, 1)
    glPopMatrix()
    glPopMatrix()


def keyboardListener(key, x, y):
    global move_request, move_frames, turn_request, turn_frames
    global jump_request, crouch_request, use_request, pause_request
    global map_request, key_finder_request, restart_request
    global camera_toggle_request
    if key == b'w' or key == b'W':
        move_request = 1
        move_frames = 9
    elif key == b's' or key == b'S':
        move_request = -1
        move_frames = 9
    elif key == b'a' or key == b'A':
        turn_request = -1
        turn_frames = 6
    elif key == b'd' or key == b'D':
        turn_request = 1
        turn_frames = 6
    elif key == b' ':
        jump_request = True
    elif key == b'c' or key == b'C':
        crouch_request = True
    elif key == b'e' or key == b'E':
        use_request = True
    elif key == b'q' or key == b'Q':
        key_finder_request = True
    elif key == b'm' or key == b'M':
        map_request = True
    elif key == b'p' or key == b'P':
        pause_request = True
    elif key == b'v' or key == b'V':
        camera_toggle_request = True
    elif key == b'r' or key == b'R':
        restart_request = True


def specialKeyListener(key, x, y):
    global camera_turn_request, camera_height_request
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
    if state == GLUT_DOWN and button == GLUT_LEFT_BUTTON:
        fire_request = True
    elif state == GLUT_DOWN and button == GLUT_RIGHT_BUTTON:
        camera_toggle_request = True


def setupCamera():
    global camera_pos
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, 1.25, 0.1, 2200)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

    if game_won:
        camera_x = 120
        camera_y = 130
        if camera_orbit == 0:
            camera_y -= 270
        elif camera_orbit == 1:
            camera_x -= 270
        elif camera_orbit == 2:
            camera_y += 270
        else:
            camera_x += 270
        camera_z = level_floor + 230
        camera_pos = (camera_x, camera_y, camera_z)
        gluLookAt(camera_x, camera_y, camera_z,
                  120, 130, level_floor + 55, 0, 0, 1)
    elif first_person:
        target_x = player_x
        target_y = player_y
        if player_angle == 0:
            target_y += 120
        elif player_angle == 90:
            target_x += 120
        elif player_angle == 180:
            target_y -= 120
        else:
            target_x -= 120
        eye_height = 78
        if player_crouched:
            eye_height = 48
        camera_pos = (player_x, player_y, player_z + eye_height)
        gluLookAt(camera_pos[0], camera_pos[1], camera_pos[2],
                  target_x, target_y, player_z + eye_height, 0, 0, 1)
    else:
        sector = ((player_angle // 90) + camera_orbit) % 4
        camera_x = player_x
        camera_y = player_y
        if sector == 0:
            camera_y -= 360
        elif sector == 1:
            camera_x -= 360
        elif sector == 2:
            camera_y += 360
        else:
            camera_x += 360
        camera_z = player_z + camera_height
        if camera_shake_frames > 0 and frame_count % 2 == 0:
            camera_z += 12
        camera_pos = (camera_x, camera_y, camera_z)
        gluLookAt(camera_x, camera_y, camera_z,
                  player_x, player_y, player_z + 40, 0, 0, 1)


def idle():
    global game_level, level_floor, lives, score, keys_found
    global player_x, player_y, player_z, player_angle, player_crouched
    global player_jumping, jump_velocity, standing_surface, walk_phase, walk_direction
    global move_request, move_frames, turn_request, turn_frames
    global jump_request, crouch_request, use_request, fire_request
    global camera_toggle_request, camera_turn_request, camera_height_request
    global pause_request, map_request, key_finder_request, restart_request
    global status_message, status_frames, camera_orbit, camera_height, first_person
    global camera_shake_frames, damage_cooldown, checkpoint_x, checkpoint_y
    global falling_to_next_level, paused, game_over, game_won, map_visible, frame_count
    global pot_broken, pot_piece_frames, key1_visible, secret_wall_open, secret_wall_slide
    global block_a_x, block_a_y, block_b_x, block_b_y
    global moving_platform_x, moving_platform_direction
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
        turn_frames = 0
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
        door_opening = False
        door_angle = 0
        trap_tiles = 0
        trap_tick = 0
        boulder_y = -500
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
    if paused:
        glutPostRedisplay()
        return

    # The queued input callbacks never move the player or camera directly.
    if camera_toggle_request:
        first_person = not first_person
        camera_toggle_request = False
    if camera_turn_request != 0:
        camera_orbit = (camera_orbit + camera_turn_request) % 4
        camera_turn_request = 0
    if camera_height_request != 0:
        camera_height += camera_height_request * 25
        if camera_height < 100:
            camera_height = 100
        if camera_height > 420:
            camera_height = 420
        camera_height_request = 0
    if map_request:
        map_visible = not map_visible
        map_request = False
    if key_finder_request:
        if key_finder_cooldown == 0:
            key_finder_frames = 300
            key_finder_cooldown = 1200
            status_message = "Key finder active for 5 seconds."
            status_frames = 150
        else:
            status_message = "Key finder is recharging."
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

    # Set the active floor height for the current room.
    if game_level == 1:
        level_floor = 0
    elif game_level == 2:
        level_floor = -220
    elif game_level == 3:
        level_floor = -440
    else:
        level_floor = -660

    if not game_over and not game_won and not falling_to_next_level:
        if turn_frames > 0:
            player_angle = (player_angle + turn_request * 15) % 360
            turn_frames -= 1
            if turn_frames == 0:
                turn_request = 0

        if move_frames > 0:
            move_step = 7
            if move_request < 0:
                move_step = -7
            next_x = player_x
            next_y = player_y
            if player_angle == 0:
                next_y += move_step
            elif player_angle == 90:
                next_x += move_step
            elif player_angle == 180:
                next_y -= move_step
            else:
                next_x -= move_step
            blocked = False
            if next_x < -510 or next_x > 510 or next_y < -510 or next_y > 510:
                blocked = True
            for pillar_x in (-420, 420):
                for pillar_y in (-420, 420):
                    if abs(next_x - pillar_x) < 48 and abs(next_y - pillar_y) < 48:
                        blocked = True
            if game_level == 1 and not secret_wall_open and abs(next_x) < 95 and 245 < next_y < 325:
                blocked = True
            if game_level == 1 and abs(next_x - high_block_x) < 60 and abs(next_y - high_block_y) < 60 and player_z < level_floor + 60:
                blocked = True
            if not blocked:
                player_x = next_x
                player_y = next_y
                walk_phase += walk_direction * 9
                if walk_phase > 28 or walk_phase < -28:
                    walk_direction = -walk_direction
            move_frames -= 1
            if move_frames == 0:
                move_request = 0

        if crouch_request:
            player_crouched = not player_crouched
            crouch_request = False
        if jump_request:
            if not player_jumping and not player_crouched:
                jump_velocity = 18
                player_jumping = True
                standing_surface = 0
            jump_request = False

        if player_jumping:
            previous_z = player_z
            player_z += jump_velocity
            jump_velocity -= 1
            platform_top = level_floor + 32
            block_top = level_floor + 82
            on_platform = abs(player_x - moving_platform_x) < 65 and abs(player_y + 260) < 45
            on_block = abs(player_x - high_block_x) < 55 and abs(player_y - high_block_y) < 55
            if jump_velocity < 0 and on_block and previous_z > block_top and player_z <= block_top:
                player_z = block_top
                player_jumping = False
                jump_velocity = 0
                standing_surface = 1
            elif jump_velocity < 0 and on_platform and previous_z > platform_top and player_z <= platform_top:
                player_z = platform_top
                player_jumping = False
                jump_velocity = 0
                standing_surface = 2
            elif player_z <= level_floor:
                player_z = level_floor
                player_jumping = False
                jump_velocity = 0
                standing_surface = 0
        else:
            if standing_surface == 1 and (abs(player_x - high_block_x) > 62 or abs(player_y - high_block_y) > 62):
                standing_surface = 0
            if standing_surface == 2 and (abs(player_x - moving_platform_x) > 70 or abs(player_y + 260) > 55):
                standing_surface = 0
            if standing_surface == 0 and player_z > level_floor:
                player_z -= 5
                if player_z < level_floor:
                    player_z = level_floor

    # All moving scene pieces advance here, without a GLUT timer callback.
    key_finder_bob = frame_count % 16
    moving_platform_x += moving_platform_direction * 2
    if moving_platform_x > 270 or moving_platform_x < 80:
        moving_platform_direction = -moving_platform_direction
    if pot_piece_frames > 0:
        pot_piece_frames -= 1
    if secret_wall_open and secret_wall_slide < 150:
        secret_wall_slide += 3

    if game_level == 2 and door_opening and door_angle < 92:
        door_angle += 2
    if game_level == 2 and door_opening:
        trap_tick += 1
        if trap_tick >= 8 and trap_tiles < 6:
            trap_tick = 0
            trap_tiles += 1
        if door_angle >= 92 and trap_tiles >= 6 and not falling_to_next_level:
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

        if boulder_wait > 0:
            boulder_wait -= 1
        elif not boulder_active:
            boulder_active = True
            boulder_y = -500
        if boulder_active:
            boulder_y += 10
            if boulder_y > 500:
                boulder_active = False
                boulder_wait = 260

        ghost_bob += 1
        if ghost_bob > 24:
            ghost_bob = -24
        if ghost_health > 0:
            ghost_step_tick += 1
            if ghost_step_tick >= 4:
                ghost_step_tick = 0
                ghost_speed = 2
                if ghost_health <= 3:
                    ghost_speed = 5
                    if ghost_dash_frames == 0:
                        ghost_dash_frames = 24
                if ghost_dash_frames > 0:
                    ghost_speed = 8
                    ghost_dash_frames -= 1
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
    elif game_level != 3:
        fire_request = False

        # The central floor opening drops an explorer who walks into it.
        if not player_jumping and abs(player_x) < 72 and abs(player_y) < 72 and not falling_to_next_level:
            player_z -= 7
            if player_z < level_floor - 75:
                player_z = level_floor
                lives -= 1
                camera_shake_frames = 24
                player_x = checkpoint_x
                player_y = checkpoint_y
                status_message = "You fell into the pit. Checkpoint restored."
                status_frames = 150
                damage_cooldown = 70

        if not player_crouched and not player_jumping and abs(player_y - 140) < 42:
            if abs(player_x + 250) < 40 and abs(blade1_angle) < 42:
                damage_cooldown = 0
            elif abs(player_x) < 40 and abs(blade2_angle) < 42:
                damage_cooldown = 0
            elif abs(player_x - 250) < 40 and abs(blade3_angle) < 42:
                damage_cooldown = 0
            else:
                damage_cooldown = damage_cooldown
            if (abs(player_x + 250) < 40 and abs(blade1_angle) < 42) or (abs(player_x) < 40 and abs(blade2_angle) < 42) or (abs(player_x - 250) < 40 and abs(blade3_angle) < 42):
                status_message = "A swinging blade hit you."
                lives -= 1
                camera_shake_frames = 24
                player_x = checkpoint_x
                player_y = checkpoint_y
                player_z = level_floor
                damage_cooldown = 90
                if lives <= 0:
                    game_over = True

        if 90 <= spike_cycle <= 140 and not player_jumping and abs(player_y + 150) < 45 and abs(player_x) < 150:
            if damage_cooldown == 0:
                lives -= 1
                score = max(0, score - 10)
                camera_shake_frames = 24
                player_x = checkpoint_x
                player_y = checkpoint_y
                player_z = level_floor
                damage_cooldown = 90
                status_message = "The floor spikes caught you."
                status_frames = 120
                if lives <= 0:
                    game_over = True

        if boulder_active and abs(player_x) < 65 and abs(player_y - boulder_y) < 58:
            if damage_cooldown == 0:
                lives -= 1
                camera_shake_frames = 24
                player_x = checkpoint_x
                player_y = checkpoint_y
                player_z = level_floor
                damage_cooldown = 90
                status_message = "Boulder hit. Use the side gap."
                status_frames = 120
                if lives <= 0:
                    game_over = True

        if ghost_health > 0 and abs(player_x - ghost_x) < 48 and abs(player_y - ghost_y) < 48:
            if damage_cooldown == 0:
                lives -= 1
                camera_shake_frames = 24
                player_x = checkpoint_x
                player_y = checkpoint_y
                player_z = level_floor
                damage_cooldown = 90
                status_message = "The ghost touched you."
                status_frames = 120
                if lives <= 0:
                    game_over = True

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
                status_message = "Key 1 of 3 collected."
                status_frames = 120
            elif abs(player_x - block_a_x) < 82 and abs(player_y - block_a_y) < 82:
                if player_angle == 0:
                    block_a_y += 100
                elif player_angle == 90:
                    block_a_x += 100
                elif player_angle == 180:
                    block_a_y -= 100
                else:
                    block_a_x -= 100
                status_message = "Block A pushed one tile."
                status_frames = 90
            elif abs(player_x - block_b_x) < 82 and abs(player_y - block_b_y) < 82:
                if player_angle == 0:
                    block_b_y += 100
                elif player_angle == 90:
                    block_b_x += 100
                elif player_angle == 180:
                    block_b_y -= 100
                else:
                    block_b_x -= 100
                status_message = "Block B pushed one tile."
                status_frames = 90
            elif secret_wall_open and not keys_found[1] and abs(player_x) < 85 and abs(player_y - 355) < 85:
                keys_found[1] = True
                score += 100
                status_message = "Key 2 of 3 collected."
                status_frames = 120
            elif not keys_found[2] and abs(player_x - high_block_x) < 75 and abs(player_y - high_block_y) < 75:
                if standing_surface == 1 or player_z >= level_floor + 65:
                    keys_found[2] = True
                    score += 100
                    status_message = "Key 3 of 3 collected."
                    status_frames = 120
                else:
                    status_message = "Jump onto the high block first."
                    status_frames = 120
            elif keys_found[0] and keys_found[1] and keys_found[2] and abs(player_x) < 120 and player_y < -455:
                game_level = 2
                level_floor = -220
                player_x = -300
                player_y = -430
                player_z = level_floor
                checkpoint_x = player_x
                checkpoint_y = player_y
                door_opening = False
                door_angle = 0
                status_message = "Level 2. Use E at the locked door."
                status_frames = 180
            else:
                # Both blocks on their marked buttons reveal the hidden key.
                if abs(block_a_x + 100) < 15 and abs(block_a_y - 200) < 15 and abs(block_b_x - 100) < 15 and abs(block_b_y - 200) < 15:
                    if not secret_wall_open:
                        secret_wall_open = True
                        status_message = "Puzzle solved. The secret wall is moving."
                        status_frames = 180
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
    if game_level == 1 and abs(block_a_x + 100) < 15 and abs(block_a_y - 200) < 15 and abs(block_b_x - 100) < 15 and abs(block_b_y - 200) < 15:
        if not secret_wall_open:
            secret_wall_open = True
            status_message = "Puzzle solved. The secret wall is moving."
            status_frames = 180

    if game_level == 1 and keys_found[0] and keys_found[1] and keys_found[2] and abs(player_x) < 120 and player_y < -455 and use_request:
        game_level = 2
        level_floor = -220
        player_x = -300
        player_y = -430
        player_z = level_floor
        checkpoint_x = player_x
        checkpoint_y = player_y
        status_message = "Level 2. Use E at the locked door."
        status_frames = 180
        use_request = False

    if game_level == 3 and ghost_health == 0 and player_y > 455 and abs(player_x) < 120 and not falling_to_next_level:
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

    key_total = int(keys_found[0]) + int(keys_found[1]) + int(keys_found[2])
    draw_text(12, 770, "LOST TEMPLE")
    draw_text(12, 744, "Level: " + str(game_level) + "   Lives: " + str(lives) + "   Keys: " + str(key_total) + "/3   Score: " + str(score))
    if game_level == 1:
        draw_text(12, 718, "Find keys: break pot, solve block puzzle, jump onto the high block.")
    elif game_level == 2:
        draw_text(12, 718, "Press E at the big door when all 3 keys are collected.")
    elif game_level == 3:
        draw_text(12, 718, "Dodge blades/spikes/boulder. Left click fireballs at the ghost.")
        draw_text(12, 692, "Ghost health: " + str(ghost_health) + "/10")
    else:
        draw_text(12, 718, "Press E beside the chest to claim the treasure.")

    if status_frames > 0:
        draw_text(12, 668, status_message)
    if key_finder_cooldown > 0:
        draw_text(12, 642, "Key finder recharge: " + str(key_finder_cooldown // 60 + 1) + " sec")
    if map_visible:
        draw_text(700, 770, "MAP")
        draw_text(700, 744, "Explorer: " + str(player_x) + ", " + str(player_y))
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

    draw_text(12, 36, "W/S move  A/D turn  Space jump  C crouch  E use  Q key finder  M map  P pause  V view  R restart")
    draw_text(12, 12, "Arrow keys move camera | Right click changes view | Left click throws fireball in Level 3")
    if paused:
        draw_text(430, 410, "PAUSED")
    if game_over:
        draw_text(385, 430, "GAME OVER - PRESS R")
    if game_won:
        draw_text(350, 430, "YOU FOUND THE TREASURE!")
        draw_text(420, 400, "FINAL SCORE: " + str(score))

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
