import tkinter as tk
import random

def start_game(parent):
    # Create Toplevel window
    game_window = tk.Toplevel(parent)
    game_window.title("Mini Ball Game")
    game_window.geometry("400x400")
    game_window.resizable(False, False)

    canvas = tk.Canvas(game_window, width=400, height=400, bg="black")
    canvas.pack()

    # Ball object
    ball = canvas.create_oval(190, 190, 210, 210, fill="red")

    # Obstacle object
    obstacle = canvas.create_rectangle(random.randint(50, 350), 0, random.randint(100, 350), 20, fill="green")

    ball_speed_x = 0
    ball_speed_y = 0
    obstacle_speed = 5

    def move_ball(event):
        nonlocal ball_speed_x, ball_speed_y
        if event.keysym == "Left":
            ball_speed_x = -5
        elif event.keysym == "Right":
            ball_speed_x = 5
        elif event.keysym == "Up":
            ball_speed_y = -5
        elif event.keysym == "Down":
            ball_speed_y = 5

    def stop_ball(event):
        nonlocal ball_speed_x, ball_speed_y
        ball_speed_x = 0
        ball_speed_y = 0

    canvas.bind_all("<KeyPress>", move_ball)
    canvas.bind_all("<KeyRelease>", stop_ball)

    def game_loop():
        # Move ball
        canvas.move(ball, ball_speed_x, ball_speed_y)
        ball_pos = canvas.coords(ball)

        # Move obstacle
        canvas.move(obstacle, 0, obstacle_speed)
        obs_pos = canvas.coords(obstacle)
        if obs_pos[3] >= 400:
            canvas.coords(obstacle, random.randint(50, 350), 0, random.randint(100, 350), 20)

        # Collision detection
        if (ball_pos[2] > obs_pos[0] and ball_pos[0] < obs_pos[2]) and (ball_pos[3] > obs_pos[1] and ball_pos[1] < obs_pos[3]):
            canvas.create_text(200, 200, text="GAME OVER!", fill="white", font=("Arial", 24))
            return

        game_window.after(20, game_loop)

    game_loop()
