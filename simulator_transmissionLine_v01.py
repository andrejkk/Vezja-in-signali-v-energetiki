import tkinter as tk
from tkinter import ttk
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.animation as animation
import sqlite3
import translations_Engl_Slo

class TransmissionLineApp:
    def __init__(self, root):
        self.root = root
        
        self.lang = tk.StringVar(value="sl")
        self.root.title(self.tr("Transmission Line Voltage Simulation"))

        # Simulation parameters
        self.length = 1.0
        self.f = 10_000_000.0
        self.f_max = 5_000_000_000.0
        self.c = 300_000_000.0
        self.U0 = 1.0
        self.resolution = 200
        self.t = 0.0
        self.interval = 10
        self.time_inc = 0.0001
        self.running = True

        # Variables
        self.f_var = tk.DoubleVar(value=self.f)
        self.length_var = tk.DoubleVar(value=self.length)

        # --- Frames ---
        # Left frame: controls
        left_frame = ttk.Frame(root)
        left_frame.pack(side=tk.LEFT, fill="y", padx=5, pady=5)

        # Right frame: plot
        right_frame = ttk.Frame(root)
        right_frame.pack(side=tk.RIGHT, fill="both", expand=True, padx=5, pady=5)

        # --- Left frame controls ---
        #create_slider(self, frame, label_text, from_, to, var, step, tick_interval)
        self.create_slider(left_frame, self.tr("Frequency f [Hz]"), 1, self.f_max, self.f_var, 10_000_000.0, tick_interval=1_000_000_000)
        self.create_slider(left_frame, self.tr("Line Length [m]"), 0.1, 10.0, self.length_var, 0.1, tick_interval=1.0)

        # Buttons
        #ttk.Button(left_frame, text="Confirm selection", command=self.save_to_db).pack(pady=10)
        self.toggle_button = ttk.Button(left_frame, text=self.tr("Stop time"), command=self.toggle_animation)
        self.toggle_button.pack(pady=5)

        # --- Right frame plot ---
        self.fig, self.ax = plt.subplots(figsize=(6,4))
        self.canvas = FigureCanvasTkAgg(self.fig, master=right_frame)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        self.x = np.linspace(0, self.length_var.get(), self.resolution)
        self.line, = self.ax.plot(self.x, np.zeros_like(self.x))
        self.ax.set_ylim(-1.5 * self.U0, 1.5 * self.U0)
        self.ax.set_xlim(0, self.length_var.get())
        self.ax.grid(True)
        self.ax.set_xlabel(self.tr("Position x [m]"))
        self.ax.set_ylabel(self.tr("Voltage u(x, t) [V]"))

        # Animation
        self.ani = animation.FuncAnimation(self.fig, self.update_plot, interval=self.interval, blit=False)
        plt.close(self.fig)
        

        # Trace variable changes
        self.f_var.trace_add("write", lambda *a: self.update_vars())
        self.length_var.trace_add("write", lambda *a: self.update_vars())

        
    # Language 
    def tr(self, key):
        return translations_Engl_Slo.translations[self.lang.get()].get(key, key)

    def create_slider(self, frame, label_text, from_, to, var, step, tick_interval):
        slider_frame = ttk.LabelFrame(frame, text=label_text, padding=5)
        slider_frame.pack(fill="x", pady=5)

        slider = tk.Scale(
            slider_frame,
            from_=from_,
            to=to,
            orient="horizontal",
            variable=var,
            resolution=step,
            tickinterval=tick_interval,
            length=250
        )
        slider.pack(padx=10, pady=5)
        return slider

    '''
    def update_vars(self):
        # Update simulation variables from sliders
        self.f = self.f_var.get()
        self.length = self.length_var.get()
        self.x = np.linspace(0, self.length, self.resolution)
        self.ax.set_xlim(0, self.length)
    '''

    def update_vars(self):
        self.f = self.f_var.get()
        self.length = self.length_var.get()
        self.x = np.linspace(0, self.length, self.resolution)
        self.ax.set_xlim(0, self.length)

        # Reinitialize line data so animation keeps working
        #self.line.set_data(self.x, np.zeros_like(self.x))
        #self.canvas.draw_idle()
        self.update_plot(None)


    def toggle_animation(self):
        self.running = not self.running
        self.toggle_button.config(text=self.tr("Start time") if not self.running else self.tr("Stop time"))

    '''
    def update_plot(self, frame):
        if self.running:
            self.t += self.time_inc
            u = self.U0 * np.cos(2 * np.pi * self.f * (self.t - self.x / self.c))
            self.line.set_data(self.x, u)
            #self.ax.plot(self.x, u)
            #print (self.t)
        return self.line
    
    
    def update_plot(self, frame):
        if self.running:
            self.t += self.time_inc
            u = self.U0 * np.cos(2 * np.pi * self.f * (self.t - self.x / self.c))
            self.line.set_data(self.x, u)
            self.canvas.draw_idle()
        return [self.line]   # must return iterable
    '''
    
    def update_plot(self, frame):
        if self.running:
            # step time by fraction of a period
            self.t += 1 / (20 * self.f)

        u = self.U0 * np.cos(2 * np.pi * self.f * (self.t - self.x / self.c))
        self.line.set_data(self.x, u)
        self.canvas.draw_idle()
        return [self.line]

    def quit_app(self):
        plt.close(self.fig)
        self.root.destroy()
 