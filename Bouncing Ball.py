import sys
import pygame as pg
import random as rd


pg.init()


# Statics
screen_size = pg.display.get_desktop_sizes()[0]
surface = pg.display.set_mode(screen_size, pg.SCALED | pg.FULLSCREEN)

clock = pg.time.Clock()
H = surface.get_height()
W = surface.get_width()
CENTER = pg.math.Vector2(surface.get_rect().center)

arena_radius = min(H, W)/2 - 20
text_font = pg.font.Font(None, 100)
speed_cap = 500
avg_speed = 0

draw_graph = False
debug = False
mode = 0  # 0, 1
balls = []
target_fps = 60 # 0 = unlimited
ball_count = 1

# Functions
def invert_color(col):
	r, g, b, a = col
	return (255 - r, 255 - g, 255 - b, a)

# Ball class
class Ball:
	def __init__(self):
		self.pos = pg.math.Vector2(CENTER + (1,0))
		self.vel = pg.math.Vector2(rd.uniform(-10, 10), rd.uniform(-5, 0))
		self.size = arena_radius / 10
		self.color = pg.Color("red")

# Preparing
for i in range(ball_count):
	balls.append(Ball())

# Main Loop
while True:
	for ev in pg.event.get():
		if ev.type == pg.QUIT or (ev.type == pg.KEYDOWN and ev.key == pg.K_ESCAPE):
			exit()

	ball_pop = []
	
	# Logic
	for ball in balls:
		# Color rgb
		match mode:
			case 0:
				ball.color.hsva = ((pg.time.get_ticks() / 32) % 360, 100, 100)
			case 1:
				rd.seed(balls.index(ball))
				ball.color.hsva = ((rd.random()/ 32) % 360, 100, 100)
	
		# Constant increments
		if mode == 0:
			if ball.size <= arena_radius:
				ball.size += 0.05
			if ball.vel.magnitude() <= speed_cap:
				ball.vel *= 1.0015
	
		# Ball physics
		ball.vel.y += 1.12
		ball.pos += ball.vel
		avg_speed = pg.math.lerp(avg_speed, ball.vel.magnitude(), 0.07)
		
		center_dist = CENTER.distance_to(ball.pos)
		random_vector = pg.math.Vector2(rd.uniform(-1, 1), rd.uniform(-1, 1))
		normal = (CENTER - ball.pos + random_vector).normalize()
		if center_dist + ball.size >= arena_radius:
			ball.vel.reflect_ip(normal)
			ball.pos.move_towards_ip(CENTER, (center_dist + ball.size) - arena_radius)
			
			# Add a new ball on bounce
			if mode == 1:
				balls.append(Ball())
		
		# Delete a ball upon collision
		if mode == 1:
			for i, ball2 in enumerate(balls):
				if ball2 is ball:
					continue
				if ball2.pos.distance_to(ball.pos) <= ball2.size + ball.size:
					ball_pop.append(i)
	
	if ball_pop:
		for p in ball_pop[::-1]:
			try:
				balls.pop(p)
			except IndexError:
				pass
	
	# Visuals ---------------------------------
	if mode == 1:
		surface.fill(pg.Color("black"))
		
	pg.draw.circle(surface, "white", CENTER, arena_radius+10, 10)
	
	for ball in balls:
		pg.draw.circle(surface, ball.color, ball.pos, ball.size)
		pg.draw.circle(surface, invert_color(ball.color.grayscale()), ball.pos, ball.size, round(ball.size * 0.05), 0)

		if debug:
			pg.draw.line(surface, "red", ball.pos, (ball.pos + normal * 100), 8)  # Debug
			pg.draw.line(surface, "green", ball.pos, (ball.pos + ball.vel * 5), 8)  # Debug
	
	speed_text = text_font.render(str(int(avg_speed)), True, "white")
	speed_text_rect = speed_text.get_rect(center = (W/2, H/5))
	text_box = pg.Rect((0, 0), (500, 100))
	text_box.center = speed_text_rect.center
	pg.draw.rect(surface, "black", text_box)
	
	if draw_graph:
		speed_graph_height = H / 8
		peak_limit = 60
		speed_ball_size = 10
		speed_ball_pos = pg.math.Vector2(W/2, speed_graph_height)
		# speed_ball_pos.y -= Ball.vel.magnitude()
		speed_ball_pos.y -= avg_speed
		speed_ball_pos.x = (pg.time.get_ticks() * 0.2) % W
		
		wipe_box = pg.Rect(
			(speed_ball_pos.x - speed_ball_size, 0),
			(100, speed_graph_height + peak_limit * 2)
		)
		
		pg.draw.rect(surface, "black", wipe_box)
		pg.draw.circle(
			surface,
			"white",
			speed_ball_pos,
			speed_ball_size * 1.4
		)
		pg.draw.circle(
			surface,
			"red",
			speed_ball_pos,
			speed_ball_size
		)
		pg.draw.line(
			surface,
			"white",
			(0, speed_graph_height),
			(W, speed_graph_height),
			5
		)
	
	#balls.extend([Ball for _ in range(balls_to_add)])
	
	surface.blit(speed_text, speed_text_rect)
	
	pg.display.flip()
	clock.tick(target_fps)
