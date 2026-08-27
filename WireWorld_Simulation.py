# WireWorld Simulation using Tkinter
from tkinter import *


class WireWorld_Simulation:
    def __init__(self, master):
        # Set the window title
        master.title("WireWorld")

        # Main frame
        self.frame = Frame(master)
        self.frame.pack(fill=BOTH, expand=TRUE)

        # Menu bar setup
        self.menu = Menu(master)
        master.config(menu=self.menu)
        menu = Menu(self.menu)
        self.menu.add_cascade(label="Help", menu=menu)
        menu.add_command(label="WireWorld Rules", command=self.show_rules)
        menu.add_separator()
        menu.add_command(label="Inspiration", command=self.get_inspiration)

        # Frame for buttons (top area)
        self.button_frame = Frame(self.frame)
        self.button_frame.pack(side=TOP, pady=3)

        # Create the simulation control buttons
        self.cycle_button = self.create_button("Cycle", self.cycle)
        self.play_button = self.create_button("Play", self.play)
        self.stop_button = self.create_button("Stop", self.stop)
        self.reset_button = self.create_button("Reset", self.reset)

        # Create the canvas where the grid is drawn
        self.canvas = Canvas(self.frame)
        self.canvas.pack(fill=BOTH, expand=TRUE, side=BOTTOM)

        self.cell_size = 15  # Size of each square (cell) in pixels
        self.cells = {}  # Dictionary to hold current color (state) of each cell
        self.last_cell = None  # Used to avoid redundant events during dragging
        self.cell_positions = {}  # Maps cell ID to (row, col) coordinates
        self.running = False  # Control flag for simulation loop

        # Draw the grid of cells
        for i in range(0, 735, self.cell_size):  # Vertical range
            for j in range(0, 1530, self.cell_size):  # Horizontal range
                cell = self.canvas.create_rectangle(
                    j,
                    i,
                    j + self.cell_size,
                    i + self.cell_size,
                    fill="black",  # Default state = Empty
                    outline="white",
                    width=1.2,
                )
                self.cells[cell] = "#000000"  # Initial color = black (Empty)
                row = i // self.cell_size
                col = j // self.cell_size
                self.cell_positions[cell] = (row, col)

                # Enable interaction with cells (click/drag to change state)
                self.canvas.tag_bind(cell, "<Button-1>", self.change_cell_state)
                self.canvas.tag_bind(cell, "<B1-Motion>", self.change_cell_state)

        # Reverse lookup: from position to cell ID
        self.reverse_cell_positions_dict = {
            v: k for k, v in self.cell_positions.items()
        }

    def show_rules(self):
        # Open a new window showing the WireWorld rules
        rules_window = Toplevel(self.frame)
        rules_window.title("WireWorld Rules")
        rules_text = (
            "-----WireWorld Rules-----\n\n"
            "Cells can be in one of four states:\n"
            "1. Empty (black)\n"
            "2. Electron Head (red)\n"
            "3. Electron Tail (blue)\n"
            "4. Wire Segment (pale yellow)\n\n"
            "The rules for the next state of each cell are as follows:\n"
            "1. Empty cells remain empty.\n"
            "2. Electron heads become electron tails.\n"
            "3. Electron tails become wire segments.\n"
            "4. Wire segments become electron heads if they border one or two electron heads; otherwise, they remain as wire segments."
        )
        Label(rules_window, text=rules_text, font=("Calibri", 16, "italic")).pack()

    def get_inspiration(self):
        # Open an image window for the inspiration sheet
        inspiration_window = Toplevel(self.frame)
        inspiration_window.geometry(f"{2161}x{1107}")
        inspiration_frame = Frame(inspiration_window)
        inspiration_frame.pack(fill=BOTH, expand=TRUE)
        inspiration_frame.img = PhotoImage(file="Inspiration.png")
        inspiration_label = Label(inspiration_frame, image=inspiration_frame.img)
        inspiration_label.pack()
        inspiration_window.title("Inspiration")

    def create_button(self, text, command):
        # Create a button and add it to the button_frame
        btn = Button(
            self.button_frame,
            text=text,
            width=8,
            height=1,
            font=("Calibri", 16, "italic"),
            command=command,
        )
        btn.pack(side=LEFT, padx=5)
        return btn

    def change_cell_state(self, event):
        # Change the state of the clicked cell, cycling through 4 states
        cell = self.canvas.find_closest(event.x, event.y)[0]

        # Avoid repeated toggling while dragging
        if self.last_cell == cell and event.type == "6":  # <B1-Motion>
            return
        self.last_cell = cell
        current_state = self.cells[cell]

        # Cycle through the four states
        if current_state == "#000000":  # Empty
            new_state = "#FFFF95"  # Wire Segment
        elif current_state == "#FFFF95":  # Wire Segment
            new_state = "#FF0000"  # Electron Head
        elif current_state == "#FF0000":  # Electron Head
            new_state = "#0400FF"  # Electron Tail
        elif current_state == "#0400FF":  # Electron Tail
            new_state = "#000000"  # Back to Empty

        self.canvas.itemconfig(cell, fill=new_state)
        self.cells[cell] = new_state

    def cycle(self):
        # Perform one simulation step according to WireWorld rules
        new_cells = {}

        for cell, state in self.cells.items():
            if state == "#FFFF95":  # Wire Segment
                border_cells = self.get_border_cells(cell)
                if len(border_cells) == 1 or len(border_cells) == 2:
                    new_state = "#FF0000"  # Become Electron Head
                else:
                    new_state = "#FFFF95"  # Stay as Wire Segment
            elif state == "#FF0000":  # Electron Head
                new_state = "#0400FF"  # Become Electron Tail
            elif state == "#0400FF":  # Electron Tail
                new_state = "#FFFF95"  # Become Wire segment
            else:
                new_state = state  # Empty remains Empty

            new_cells[cell] = new_state

        # Update all cells with new states
        for cell, state in new_cells.items():
            if self.cells[cell] != state:
                self.canvas.itemconfig(cell, fill=state)
                self.cells[cell] = state

    def play(self):
        # Start continuous simulation (looping cycles)
        if self.running:  # Check if already running
            return  # Prevent multiple timers
        self.running = True
        self.run_cycle()

    def run_cycle(self):
        # Keep running simulation while flag is active
        if self.running:
            self.cycle()
            self.canvas.after(200, self.run_cycle)  # Wait 200 ms and run again

    def stop(self):
        # Stop the simulation
        self.running = False

    def reset(self):
        # Clear the canvas and reset all cells to Empty
        for cell in self.cells.keys():
            self.canvas.itemconfig(cell, fill="#000000")
            self.cells[cell] = "#000000"

    def get_border_cells(self, cell):
        # Return neighbors of given cell that are Electron Heads
        if cell not in self.cell_positions:  # Check if the cell is valid
            return {}

        row, col = self.cell_positions[cell]  # Get the row and column of the cell
        border_cells = {}
        directions = [  # 8 possible neighbors
            (-1, -1),
            (-1, 0),
            (-1, 1),
            (0, -1),
            (0, 1),
            (1, -1),
            (1, 0),
            (1, 1),
        ]
        # Check all 8 neighboring positions
        for dr, dc in directions:
            n_row, n_col = row + dr, col + dc
            border_cell = self.reverse_cell_positions_dict.get(
                (n_row, n_col)
            )  # Get the cell id from the position
            if border_cell and self.cells[border_cell] == "#FF0000":
                border_cells[border_cell] = (
                    "#FF0000"  # Add to border_cells if it's an electron head
                )
        return border_cells


# Main execution (creates the window and runs the program)
root = Tk()
WireWorld = WireWorld_Simulation(root)
root.mainloop()
