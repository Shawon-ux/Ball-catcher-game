import sys
import random
import math
from OpenGL.GL import *
from OpenGL.GLUT import *
from OpenGL.GLU import *

WIN_W, WIN_H = 800, 600
score = 0
high_score = 0
catch_count = 0
state = "PLAYING"
catcher_w = 100
catcher_h = 20
catcher_x = WIN_W / 2.0
catcher_speed = 500.0

class Diamond:
    def __init__(self, speed_multiplier):
        self.size = 30.0
        self.x = random.uniform(self.size / 2, WIN_W - self.size / 2)
        self.y = WIN_H - 10.0
        self.base_speed = 100.0
        self.speed = self.base_speed + speed_multiplier * 30.0
        self.r = random.uniform(0.5, 1.0)
        self.g = random.uniform(0.5, 1.0)
        self.b = random.uniform(0.5, 1.0)
        self.active = True
current_diamond = None

class Rect:
    def __init__(self, x, y, w, h):
        self.x, self.y, self.w, self.h = x, y, w, h

def update_buttons():
    global btn_restart, btn_pause, btn_quit
    margin = 10
    width = 60
    height = 40
    y = WIN_H - margin - height
    btn_restart = Rect(margin, y, width, height)
    btn_pause = Rect(WIN_W // 2 - width // 2, y, width, height)
    btn_quit = Rect(WIN_W - margin - width, y, width, height)
key_left = False
key_right = False
last_time = 0

def draw_point(x, y):
    glBegin(GL_POINTS)
    glVertex2i(int(round(x)), int(round(y)))
    glEnd()

def draw_line(x1, y1, x2, y2):
    x1, y1 = int(round(x1)), int(round(y1))
    x2, y2 = int(round(x2)), int(round(y2))

    dx = x2 - x1
    dy = y2 - y1

    steep = abs(dy) > abs(dx)
    if steep:
        x1, y1 = y1, x1
        x2, y2 = y2, x2
    if x1 > x2:
        x1, x2 = x2, x1
        y1, y2 = y2, y1
    dx = x2 - x1
    dy = y2 - y1
    y_step = 1 if y1 < y2 else -1
    dy = abs(dy)
    d = 2 * dy - dx
    y = y1
    for x in range(x1, x2 + 1):
        if steep:
            draw_point(y, x)
        else:
            draw_point(x, y)

        if d > 0:
            y += y_step
            d -= 2 * dx
        d += 2 * dy

def draw_catcher():
    glColor3f(1.0, 1.0, 1.0)
    left_x = int(catcher_x - catcher_w / 2)
    right_x = int(catcher_x + catcher_w / 2)
    top_y = 50
    bottom_y = top_y - int(catcher_h)
    draw_line(left_x, top_y, right_x, top_y)
    draw_line(left_x + 10, bottom_y, right_x - 10, bottom_y)
    draw_line(left_x, top_y, left_x + 10, bottom_y)
    draw_line(right_x, top_y, right_x - 10, bottom_y)

def draw_diamond(d):
    glColor3f(d.r, d.g, d.b)
    half = int(d.size / 2)
    cx = int(round(d.x))
    cy = int(round(d.y))
    for dy in range(-half, half + 1):
        span = half - abs(dy)
        left = cx - span
        right = cx + span
        draw_line(left, cy + dy, right, cy + dy)

def draw_restart_icon(x, y, size=24):
    glColor3f(0.2, 1.0, 1.0)
    half_shaft = size // 2
    head = size // 2
    tip_x = int(round(x - half_shaft))
    junction_x = int(round(tip_x + head))
    shaft_end_x = int(round(x + half_shaft + 10))
    draw_line(junction_x, int(round(y + head)), tip_x, int(round(y)))
    draw_line(junction_x, int(round(y - head)), tip_x, int(round(y)))
    draw_line(junction_x - 10, int(round(y)), shaft_end_x, int(round(y)))

def draw_pause_icon(x, y, height=28, gap=6):
    glColor3f(1.0, 0.8, 0.0)
    half_h = height / 2
    bar_w = 4
    draw_line(x - gap - bar_w/2, y - half_h, x - gap - bar_w/2, y + half_h)
    draw_line(x + gap + bar_w/2, y - half_h, x + gap + bar_w/2, y + half_h)

def draw_play_icon(x, y, size=24):
    glColor3f(1.0, 0.8, 0.0)
    half_h = size / 2
    w = size * 0.75
    draw_line(x - w/2, y - half_h, x - w/2, y + half_h)
    draw_line(x - w/2, y + half_h, x + w/2, y)
    draw_line(x + w/2, y, x - w/2, y - half_h)

def draw_quit_icon(x, y, size=24):
    glColor3f(1.0, 0.0, 0.0)
    offset = size / 2
    draw_line(x - offset, y - offset, x + offset, y + offset)
    draw_line(x - offset, y + offset, x + offset, y - offset)

def dr_b_fr_icon(r):
    glColor3f(0.0, 0.0, 0.0)
    draw_line(r.x, r.y, r.x + r.w, r.y)
    draw_line(r.x, r.y + r.h, r.x + r.w, r.y + r.h)
    draw_line(r.x, r.y, r.x, r.y + r.h)
    draw_line(r.x + r.w, r.y, r.x + r.w, r.y + r.h)

def check_collision(d):
    half = d.size / 2.0
    minimum = d.x - half
    maximum = d.x + half
    dy_min = d.y - half
    dy_max = d.y + half

    cx_min = catcher_x - catcher_w / 2
    cx_max = catcher_x + catcher_w / 2
    cy_min = 50
    cy_max = 50 + catcher_h

    if maximum < cx_min or minimum > cx_max or dy_max < cy_min or dy_min > cy_max:
        return False
    return True

def new_diamond():
    global current_diamond
    current_diamond = Diamond(catch_count)

def reset_game():
    global score, high_score, catch_count, state, catcher_x, last_time, current_diamond
    score = 0
    catch_count = 0
    state = "PLAYING"
    catcher_x = WIN_W / 2.0
    last_time = glutGet(GLUT_ELAPSED_TIME)
    new_diamond()
    update_buttons()
    print("Starting Over")

def key_down(ch, x, y):
    global state
    if ch == b' ':
        if state == "PLAYING":
            state = "PAUSED"
        elif state == "PAUSED":
            state = "PLAYING"
    elif ch == b'\x1b':
        print("Goodbye")
        glutLeaveMainLoop()

def special_key(key, x, y):
    global key_left, key_right
    if key == GLUT_KEY_LEFT:
        key_left = True
    elif key == GLUT_KEY_RIGHT:
        key_right = True

def special_up(key, x, y):
    global key_left, key_right
    if key == GLUT_KEY_LEFT:
        key_left = False
    elif key == GLUT_KEY_RIGHT:
        key_right = False

def btn_rect(px, py, r):
    return px >= r.x and px <= r.x + r.w and py >= r.y and py <= r.y + r.h

def mouse_click(btn, s, x, y):
    global state
    if s != GLUT_DOWN:
        return
    yy = WIN_H - y
    if btn == GLUT_LEFT_BUTTON:
        if btn_rect(x, yy, btn_restart):
            reset_game()
        elif btn_rect(x, yy, btn_pause):
            if state == "PLAYING":
                state = "PAUSED"
            elif state == "PAUSED":
                state = "PLAYING"
        elif btn_rect(x, yy, btn_quit):
            print("Goodbye")
            glutLeaveMainLoop()

def display():
    global last_time, score, high_score, catcher_x, state, catch_count, current_diamond

    now = glutGet(GLUT_ELAPSED_TIME)
    dt = (now - last_time) / 1000.0
    if dt > 0.1:
        dt = 0.1
    last_time = now

    if state == "PLAYING":
        if key_left:
            catcher_x -= catcher_speed * dt
        if key_right:
            catcher_x += catcher_speed * dt
        if catcher_x - catcher_w / 2 < 0:
            catcher_x = catcher_w / 2
        if catcher_x + catcher_w / 2 > WIN_W:
            catcher_x = WIN_W - catcher_w / 2
        if current_diamond and current_diamond.active:
            current_diamond.y -= current_diamond.speed * dt
            if current_diamond.y + current_diamond.size / 2 < 0:
                current_diamond.active = False
                state = "GAMEOVER"
                print("Game Over")
            elif check_collision(current_diamond):
                current_diamond.active = False
                score += 1
                catch_count += 1
                if score > high_score:
                    high_score = score
                new_diamond()

    glClear(GL_COLOR_BUFFER_BIT)
    glPointSize(1.0)
    draw_catcher()
    if current_diamond and current_diamond.active:
        draw_diamond(current_diamond)
    dr_b_fr_icon(btn_restart)
    dr_b_fr_icon(btn_pause)
    dr_b_fr_icon(btn_quit)
    draw_restart_icon(btn_restart.x + btn_restart.w // 2, btn_restart.y + btn_restart.h // 2, size=24)
    if state == "PLAYING":
        draw_pause_icon(btn_pause.x + btn_pause.w // 2, btn_pause.y + btn_pause.h // 2, height=28, gap=6)
    else:
        draw_play_icon(btn_pause.x + btn_pause.w // 2, btn_pause.y + btn_pause.h // 2, size=24)
    draw_quit_icon(btn_quit.x + btn_quit.w // 2, btn_quit.y + btn_quit.h // 2, size=24)
    glColor3f(1.0, 1.0, 0.0)
    score_str = f"Score: {score}  Highscore: {high_score}"
    glRasterPos2i(10, WIN_H - 80)
    for c in score_str:
        glutBitmapCharacter(GLUT_BITMAP_9_BY_15, ord(c))
    if state == "PAUSED":
        msg = "PAUSED"
        glRasterPos2i(WIN_W // 2 - 40, WIN_H // 2)
        for c in msg:
            glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(c))
    elif state == "GAMEOVER":
        over = "GAME OVER"
        retry = "           Click Restart to Try Again"
        glRasterPos2i(WIN_W // 2 - 60, WIN_H // 2 + 10)
        for c in over:
            glutBitmapCharacter(GLUT_BITMAP_HELVETICA_18, ord(c))
        glRasterPos2i(WIN_W // 2 - 120, WIN_H // 2 - 10)
        for c in retry:
            glutBitmapCharacter(GLUT_BITMAP_HELVETICA_12, ord(c))

    glutSwapBuffers()
    glutPostRedisplay()

def reshape(w, h):
    global WIN_W, WIN_H
    WIN_W, WIN_H = w, h
    glViewport(0, 0, w, h)
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0, WIN_W, 0, WIN_H)
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()
    update_buttons()

def main():
    global last_time
    glutInit(sys.argv)
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(WIN_W, WIN_H)
    glutCreateWindow(b"Catch the Diamonds!")
    glClearColor(0.0, 0.0, 0.0, 1.0)
    last_time = glutGet(GLUT_ELAPSED_TIME)
    reset_game()
    update_buttons()
    glutDisplayFunc(display)
    glutReshapeFunc(reshape)
    glutKeyboardFunc(key_down)
    glutSpecialFunc(special_key)
    glutSpecialUpFunc(special_up)
    glutMouseFunc(mouse_click)
    glutMainLoop()
if __name__ == "__main__":
    main()
