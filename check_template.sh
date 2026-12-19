#!/bin/sh
# Assignment 3 rule: the game file may use only OpenGL/GLU/GLUT names found in 3D_OpenGL_Intro.py (else 50% penalty).
cd "$(dirname "$0")" || exit 2
game=${1:-normal_lost_temple.py}
[ -f "$game" ] || { echo "Missing $game"; exit 2; }
names() { grep -oE '\b(glu?t?[A-Z][A-Za-z0-9_]*|GLUT?_[A-Z0-9_]+|GL_[A-Z0-9_]+)\b' "$1" | sort -u; }
bad=$(names "$game" | grep -vxF "$(names 3D_OpenGL_Intro.py)")
imp=$(tr -d '\r' < "$game" | grep -nE '^[[:space:]]*(import|from)[[:space:]]' | grep -vE '^[0-9]+:from OpenGL\.(GL|GLUT|GLU) import \*$')
bad=$(printf '%s\n%s\n' "$bad" "$imp" | grep .)
if [ -n "$bad" ]; then echo "Not in template (Assignment 3 violation):"; echo "$bad"; exit 1; fi
echo "OK: only template OpenGL functions used."
