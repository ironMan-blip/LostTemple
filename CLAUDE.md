# Lost Temple – rules for agents

The project (`normal_lost_temple.py`) must always follow the Assignment 3 template, `3D_OpenGL_Intro.py` (rules in `Assignment 3.pdf`):

- Imports: only the template's three lines (`from OpenGL.GL/GLUT/GLU import *`). No `math`, `random`, `time` or anything else.
- Use **only** the OpenGL / GLU / GLUT functions and constants that appear in the template `3D_OpenGL_Intro.py`. Any other one (including `glutTimerFunc`, `glEnable`, lighting, textures, `glutSolidSphere`, etc.) costs a 50% penalty. Build new shapes from what the template has: `glBegin/glVertex3f/glEnd`, `gluSphere`, `gluCylinder`, `glutSolidCube`, `glTranslatef/glRotatef/glScalef`, `glPushMatrix/glPopMatrix`.
- Animation goes through `glutIdleFunc` (`idle`) + `glutPostRedisplay`, not timers.
- Keep the template's structure: `setupCamera` with `gluPerspective` + `gluLookAt`, `showScreen`, `keyboardListener`, `specialKeyListener`, `mouseListener`, `draw_text` for HUD.
- Generate grids/floors with loops, never hard-coded tile lists.

After every change to `normal_lost_temple.py`, run `./check_template.sh` (exit 1 lists the forbidden names) and fix any hit before finishing.
