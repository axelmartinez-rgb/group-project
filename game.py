import tkinter as tk
import random
import os
import winsound
import webbrowser

class MouseChaseGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Mouse Chase: Escape the Cat")
        self.cv_width = 800
        self.cv_height = 400
        self.canvas = tk.Canvas(root, width=self.cv_width, height=self.cv_height, highlightthickness=0)
        self.canvas.pack()

        # --- BACKGROUND MUSIC ---
        # Opens Spotify link in your browser to play in the background
        self.spotify_url = "https://open.spotify.com/track/79S0Gkgw3Z709YAjkKUbd3?si=645dfaa640254000"
        webbrowser.open(self.spotify_url)

        self.menu_widgets = []
        self.setup_game()

    def play_start_sound(self):
        # Sonic-style rising double chime
        winsound.Beep(880, 100)
        winsound.Beep(1200, 150)

    def draw_house_background(self):
        # 1. Main Wall (Beige wallpaper)
        self.canvas.create_rectangle(0, 0, 800, 350, fill="#D2B48C", outline="")
        
        # 2. Wallpaper detail (Stripes)
        for x in range(0, 800, 40):
            self.canvas.create_line(x, 0, x, 350, fill="#C1A376", width=1)

        # 3. The Window
        # Frame
        self.canvas.create_rectangle(300, 50, 500, 200, fill="#8B4513", outline="black", width=3)
        # Glass (Sky Blue)
        self.canvas.create_rectangle(310, 60, 490, 190, fill="#87CEEB", outline="")
        # Window Cross-panes
        self.canvas.create_line(400, 60, 400, 190, fill="white", width=2)
        self.canvas.create_line(310, 125, 490, 125, fill="white", width=2)
        
        # 4. Sunlight hitting the floor
        self.canvas.create_polygon(310, 190, 490, 190, 550, 350, 250, 350, fill="#FFFACD", stipple="gray25")

        # 5. Baseboard Trim
        self.canvas.create_rectangle(0, 340, 800, 350, fill="#5D4037", outline="")

    def setup_game(self):
        self.canvas.delete("all")
        for widget in self.menu_widgets:
            widget.destroy()
        self.menu_widgets = []

        # Draw the custom house background
        self.draw_house_background()
        
        # Trigger the Sonic-style start sound
        self.play_start_sound()

        # Game State & Physics
        self.game_running = True
        self.is_jumping = False
        self.velocity_y = 0
        self.gravity = 1.8
        self.base_mouse_speed = 8
        self.current_mouse_speed = self.base_mouse_speed
        self.cat_speed = 6.2
        self.rooms = ["Living Room", "Bedroom", "Bathroom", "Pipes", "Kitchen", "2nd Floor"]
        self.distance = 0
        self.obstacles = []
        self.fishes = []

        # Characters & Floor
        self.floor = self.canvas.create_rectangle(0, 350, 800, 400, fill="#4E342E", outline="")
        self.mouse = self.canvas.create_oval(250, 320, 290, 345, fill="gray", tags="mouse")
        self.cat = self.canvas.create_rectangle(20, 300, 110, 345, fill="orange", tags="cat")

        # UI (Changed text color to black to be visible on the wall)
        self.room_label = self.canvas.create_text(100, 30, text=f"Room: {self.rooms[0]}", font=("Arial", 14, "bold"), fill="black")
        self.speed_label = self.canvas.create_text(700, 30, text="Speed: Normal", font=("Arial", 12), fill="black")

        self.root.bind("<space>", self.jump)
        self.update_game()

    def jump(self, event):
        if not self.is_jumping and self.game_running:
            self.velocity_y = -22
            self.is_jumping = True

    def spawn_items(self):
        if random.randint(1, 45) == 1:
            h = random.randint(30, 70)
            obs = self.canvas.create_rectangle(800, 350-h, 830, 350, fill="#795548")
            self.obstacles.append(obs)
        if random.randint(1, 150) == 1:
            f = self.canvas.create_oval(800, 240, 830, 260, fill="cyan")
            self.fishes.append(f)

    def update_game(self):
        if not self.game_running:
            return

        # Physics (Mouse)
        self.canvas.move(self.mouse, 0, self.velocity_y)
        m_pos = self.canvas.coords(self.mouse)
        
        # Ground collision logic
        if m_pos[1] < 320: 
            self.velocity_y += self.gravity
        else:
            self.velocity_y = 0
            self.is_jumping = False
            self.canvas.coords(self.mouse, m_pos[0], 320, m_pos[2], 345)

        # Movement of Obstacles/Fish
        self.spawn_items()
        for obs in self.obstacles[:]:
            self.canvas.move(obs, -self.current_mouse_speed, 0)
            if self.canvas.coords(obs)[2] < 0:
                self.canvas.delete(obs)
                self.obstacles.remove(obs)
        
        for f in self.fishes[:]:
            self.canvas.move(f, -self.current_mouse_speed, 0)
            if self.canvas.coords(f)[2] < 0:
                self.canvas.delete(f)
                self.fishes.remove(f)

        # Distance Tracking & Room Progression
        self.distance += 1
        idx = min(self.distance // 200, len(self.rooms)-1)
        self.canvas.itemconfig(self.room_label, text=f"Room: {self.rooms[idx]}")

        # Cat Movement
        cat_rel_speed = self.cat_speed - (self.current_mouse_speed * 0.7)
        self.canvas.move(self.cat, cat_rel_speed, 0)

        # Collisions
        m_bbox = self.canvas.bbox(self.mouse)
        
        for f in self.fishes[:]:
            if self.check_collision(m_bbox, self.canvas.bbox(f)):
                self.eat_fish()
                self.canvas.delete(f)
                self.fishes.remove(f)

        for obs in self.obstacles:
            if self.check_collision(m_bbox, self.canvas.bbox(obs)):
                self.canvas.move(self.mouse, -20, 0) # Knockback effect

        if self.check_collision(m_bbox, self.canvas.bbox(self.cat)):
            self.end_game()
            return

        self.root.after(30, self.update_game)

    def check_collision(self, a, b):
        if not a or not b: return False
        return not (a[2] < b[0] or a[0] > b[2] or a[3] < b[1] or a[1] > b[3])

    def eat_fish(self):
        winsound.Beep(1500, 50) # Power-up sound
        self.current_mouse_speed = self.base_mouse_speed + 5
        self.canvas.itemconfig(self.speed_label, text="Speed: FISH POWER!", fill="blue")
        self.root.after(2500, self.reset_speed)

    def reset_speed(self):
        self.current_mouse_speed = self.base_mouse_speed
        if self.game_running:
            self.canvas.itemconfig(self.speed_label, text="Speed: Normal", fill="black")

    def end_game(self):
        self.game_running = False
        winsound.Beep(200, 500) # Game over sound
        self.canvas.create_rectangle(200, 100, 600, 300, fill="white", outline="red", width=3)
        self.canvas.create_text(400, 150, text="CAUGHT!", font=("Arial", 30, "bold"), fill="red")
        
        # UI Buttons
        restart_btn = tk.Button(self.root, text="Restart", command=self.setup_game, bg="#4CAF50", fg="white", font=("Arial", 12, "bold"))
        self.canvas.create_window(330, 230, window=restart_btn)
        
        leave_btn = tk.Button(self.root, text="Exit", command=self.root.destroy, bg="#f44336", fg="white", font=("Arial", 12, "bold"))
        self.canvas.create_window(470, 230, window=leave_btn)
        self.menu_widgets = [restart_btn, leave_btn]

if __name__ == "__main__":
    root = tk.Tk()
    game = MouseChaseGame(root)
    root.mainloop()
