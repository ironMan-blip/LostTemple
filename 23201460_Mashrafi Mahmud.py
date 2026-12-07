from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *
import math
import random

GRID_LENGTH = 600
CELL = 100
WALL_H = 100
fovY = 120

cam_angle, cam_radius, cam_height = 270, 500, 500
first_person = False

player_x = player_y = gun_angle = view_angle = 0
life = score = missed = 0
bullets = []
enemies = []
cheat = cheat_vision = game_over = False
pulse = 0
cheat_cooldown = 0


def random_enemy():
    while True:
        x = random.uniform(-GRID_LENGTH + 50, GRID_LENGTH - 50)
        y = random.uniform(-GRID_LENGTH + 50, GRID_LENGTH - 50)
        if math.hypot(x - player_x, y - player_y) > 300:
            return [x, y]


def reset():
    global player_x, player_y, gun_angle, view_angle, life, score, missed
    global bullets, enemies, cheat, cheat_vision, game_over
    player_x = player_y = 0
    gun_angle = view_angle = 90
    life, score, missed = 5, 0, 0
    bullets = []
    cheat = cheat_vision = game_over = False
    enemies = [random_enemy() for _ in range(5)]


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


def draw_floor():
    glBegin(GL_QUADS)
    n = 2 * GRID_LENGTH // CELL
    for i in range(n):
        for j in range(n):
            if (i + j) % 2 == 0:
                glColor3f(1, 1, 1)
            else:
                glColor3f(0.7, 0.5, 0.95)
            x = -GRID_LENGTH + i * CELL
            y = -GRID_LENGTH + j * CELL
            glVertex3f(x, y, 0)
            glVertex3f(x + CELL, y, 0)
            glVertex3f(x + CELL, y + CELL, 0)
            glVertex3f(x, y + CELL, 0)

    L, H = GRID_LENGTH, WALL_H
    walls = [((0, 0, 1), (-L, -L), (-L, L)),
             ((0, 1, 0), (L, -L), (L, L)),
             ((0, 1, 1), (-L, L), (L, L)),
             ((1, 1, 1), (-L, -L), (L, -L))]
    for color, (x1, y1), (x2, y2) in walls:
        glColor3f(*color)
        glVertex3f(x1, y1, 0)
        glVertex3f(x2, y2, 0)
        glVertex3f(x2, y2, H)
        glVertex3f(x1, y1, H)
    glEnd()


def draw_player():
    q = gluNewQuadric()
    glPushMatrix()
    glTranslatef(player_x, player_y, 0)
    glRotatef(gun_angle, 0, 0, 1)
    if game_over:
        glRotatef(-90, 0, 1, 0)

    glColor3f(0, 0, 1)
    for side in (-15, 15):
        glPushMatrix()
        glTranslatef(0, side, 0)
        gluCylinder(q, 6, 12, 60, 10, 10)
        glPopMatrix()

    glPushMatrix()
    glColor3f(0.33, 0.42, 0.18)
    glTranslatef(0, 0, 90)
    glScalef(0.6, 1, 1.2)
    glutSolidCube(50)
    glPopMatrix()

    glPushMatrix()
    glTranslatef(0, 0, 105)
    glRotatef(90, 0, 1, 0)
    glColor3f(1, 0.8, 0.6)
    for side in (-25, 25):
        glPushMatrix()
        glTranslatef(0, side, 0)
        gluCylinder(q, 8, 4, 50, 10, 10)
        glPopMatrix()
    glColor3f(0.75, 0.75, 0.75)
    gluCylinder(q, 10, 3, 80, 10, 10)
    glPopMatrix()

    glPushMatrix()
    glColor3f(0, 0, 0)
    glTranslatef(0, 0, 145)
    gluSphere(q, 20, 10, 10)
    glPopMatrix()
    glPopMatrix()


def draw_enemy(x, y):
    q = gluNewQuadric()
    s = 1 + 0.25 * math.sin(pulse)
    glPushMatrix()
    glTranslatef(x, y, 35 * s)
    glColor3f(1, 0, 0)
    gluSphere(q, 35 * s, 15, 15)
    glTranslatef(0, 0, 40 * s)
    glColor3f(0, 0, 0)
    gluSphere(q, 15 * s, 10, 10)
    glPopMatrix()


def draw_bullet(x, y):
    glPushMatrix()
    glTranslatef(x, y, 105)
    glColor3f(1, 0, 0)
    glutSolidCube(10)
    glPopMatrix()


def fire():
    a = math.radians(gun_angle)
    bullets.append([player_x + 80 * math.cos(a), player_y + 80 * math.sin(a), gun_angle])


def enemy_in_sight():
    for ex, ey in enemies:
        target = math.degrees(math.atan2(ey - player_y, ex - player_x))
        diff = (target - gun_angle + 180) % 360 - 180
        if abs(diff) < 2:
            return True
    return False


def keyboardListener(key, x, y):
    global player_x, player_y, gun_angle, cheat, cheat_vision
    if key == b'r':
        reset()
        return
    if game_over:
        return
    a = math.radians(gun_angle)
    if key in (b'w', b's'):
        step = 10 if key == b'w' else -10
        lim = GRID_LENGTH - 30
        player_x = max(-lim, min(lim, player_x + step * math.cos(a)))
        player_y = max(-lim, min(lim, player_y + step * math.sin(a)))
    if key == b'a':
        gun_angle += 5
    if key == b'd':
        gun_angle -= 5
    if key == b'c':
        cheat = not cheat
    if key == b'v':
        cheat_vision = not cheat_vision


def specialKeyListener(key, x, y):
    global cam_angle, cam_height
    if key == GLUT_KEY_UP:
        cam_height += 10
    if key == GLUT_KEY_DOWN:
        cam_height = max(50, cam_height - 10)
    if key == GLUT_KEY_LEFT:
        cam_angle -= 2
    if key == GLUT_KEY_RIGHT:
        cam_angle += 2


def mouseListener(button, state, x, y):
    global first_person
    if state != GLUT_DOWN:
        return
    if button == GLUT_LEFT_BUTTON and not game_over:
        fire()
    if button == GLUT_RIGHT_BUTTON:
        first_person = not first_person


def setupCamera():
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluPerspective(fovY, 1.25, 0.1, 2000)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    if first_person:
        a = math.radians(view_angle)
        c, s = math.cos(a), math.sin(a)
        gluLookAt(player_x - 20 * c, player_y - 20 * s, 180,
                  player_x + 200 * c, player_y + 200 * s, 120,
                  0, 0, 1)
    else:
        a = math.radians(cam_angle)
        gluLookAt(cam_radius * math.cos(a), cam_radius * math.sin(a), cam_height,
                  0, 0, 0,
                  0, 0, 1)


def update():
    global pulse, life, score, missed, game_over, gun_angle, view_angle, cheat_cooldown
    pulse += 0.05
    if game_over:
        return

    if cheat:
        gun_angle += 1
        cheat_cooldown -= 1
        if cheat_cooldown <= 0 and enemy_in_sight():
            fire()
            cheat_cooldown = 15
    if not cheat or cheat_vision:
        view_angle = gun_angle

    for b in bullets[:]:
        a = math.radians(b[2])
        b[0] += 8 * math.cos(a)
        b[1] += 8 * math.sin(a)
        if abs(b[0]) > GRID_LENGTH or abs(b[1]) > GRID_LENGTH:
            bullets.remove(b)
            missed += 1
            continue
        for i, (ex, ey) in enumerate(enemies):
            if math.hypot(b[0] - ex, b[1] - ey) < 40:
                enemies[i] = random_enemy()
                score += 1
                bullets.remove(b)
                break

    for i, e in enumerate(enemies):
        dx, dy = player_x - e[0], player_y - e[1]
        d = math.hypot(dx, dy)
        if d < 50:
            life -= 1
            enemies[i] = random_enemy()
        else:
            e[0] += 0.3 * dx / d
            e[1] += 0.3 * dy / d

    if life <= 0 or missed >= 10:
        game_over = True
        bullets.clear()


def idle():
    update()
    glutPostRedisplay()


def showScreen():
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glLoadIdentity()
    glViewport(0, 0, 1000, 800)
    setupCamera()

    draw_floor()
    draw_player()
    for ex, ey in enemies:
        draw_enemy(ex, ey)
    for bx, by, _ in bullets:
        draw_bullet(bx, by)

    if game_over:
        draw_text(10, 770, f"Game is Over. Your score is {score}.")
        draw_text(10, 740, 'Press "R" to RESTART the game.')
    else:
        draw_text(10, 770, f"Player Life Remaining: {life}")
        draw_text(10, 740, f"Game Score: {score}")
        draw_text(10, 710, f"Player Bullet Missed: {missed}")

    glutSwapBuffers()


def main():
    reset()
    glutInit()
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB | GLUT_DEPTH)
    glutInitWindowSize(1000, 800)
    glutInitWindowPosition(0, 0)
    glutCreateWindow(b"Assignment 3")
    glutDisplayFunc(showScreen)
    glutKeyboardFunc(keyboardListener)
    glutSpecialFunc(specialKeyListener)
    glutMouseFunc(mouseListener)
    glutIdleFunc(idle)
    glutMainLoop()


if __name__ == "__main__":
    main()
