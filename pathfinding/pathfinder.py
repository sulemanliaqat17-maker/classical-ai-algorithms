import tkinter as tk
from tkinter import ttk
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import collections
import heapq
import random
import threading
import time


# =====================================================
# PATHFINDER CLASS
# =====================================================

class Pathfinder:

    def __init__(self, grid, start, target):

        self.grid = grid
        self.start = start
        self.target = target
        self.rows = len(grid)
        self.cols = len(grid[0])

        self.directions = [
            (-1, 0), (0, 1), (1, 0),
            (1, 1), (0, -1), (-1, -1),
            (-1, 1), (1, -1)
        ]

    def is_safe(self, r, c):
        return 0 <= r < self.rows and 0 <= c < self.cols and self.grid[r][c] == 0

    def get_neighbors(self, node):

        r, c = node
        neighbors = []

        for dr, dc in self.directions:
            nr, nc = r + dr, c + dc
            if self.is_safe(nr, nc):
                neighbors.append((nr, nc))

        return neighbors

    def build_path(self, came_from, current):

        path = []
        while current is not None:
            path.append(current)
            current = came_from.get(current)

        return path[::-1]

    # ---------------- BFS ----------------

    def bfs(self):

        queue = collections.deque([self.start])
        came_from = {self.start: None}
        visited = {self.start}

        while queue:

            current = queue.popleft()

            if current == self.target:
                return self.build_path(came_from, current), visited

            for neighbor in self.get_neighbors(current):

                if neighbor not in visited:
                    visited.add(neighbor)
                    came_from[neighbor] = current
                    queue.append(neighbor)

        return None, visited

    # ---------------- DFS ----------------

    def dfs(self):

        stack = [self.start]
        came_from = {self.start: None}
        visited = {self.start}

        while stack:

            current = stack.pop()

            if current == self.target:
                return self.build_path(came_from, current), visited

            for neighbor in reversed(self.get_neighbors(current)):

                if neighbor not in visited:
                    visited.add(neighbor)
                    came_from[neighbor] = current
                    stack.append(neighbor)

        return None, visited

    # ---------------- UCS ----------------

    def ucs(self):

        pq = [(0, self.start)]
        came_from = {self.start: None}
        cost_so_far = {self.start: 0}
        visited = set()

        while pq:

            cost, current = heapq.heappop(pq)

            if current in visited:
                continue

            visited.add(current)

            if current == self.target:
                return self.build_path(came_from, current), visited

            for neighbor in self.get_neighbors(current):

                move_cost = 1.414 if neighbor[0] != current[0] and neighbor[1] != current[1] else 1
                new_cost = cost_so_far[current] + move_cost

                if neighbor not in cost_so_far or new_cost < cost_so_far[neighbor]:
                    cost_so_far[neighbor] = new_cost
                    came_from[neighbor] = current
                    heapq.heappush(pq, (new_cost, neighbor))

        return None, visited

    # ---------------- DLS (FIXED) ----------------

    def dls(self, limit):

        visited = set()

        def recursive_dls(node, depth):

            if depth > limit:
                return None

            visited.add(node)

            if node == self.target:
                return [node]

            for neighbor in self.get_neighbors(node):
                if neighbor not in visited:
                    result = recursive_dls(neighbor, depth + 1)
                    if result:
                        return [node] + result

            return None

        path = recursive_dls(self.start, 0)
        return path, visited

    # ---------------- IDDFS ----------------

    def iddfs(self):

        for depth in range(1, 50):
            path, visited = self.dls(depth)
            if path:
                return path, visited

        return None, visited

    # ---------------- Bidirectional ----------------

    def bidirectional(self):

        q_start = collections.deque([self.start])
        q_end = collections.deque([self.target])

        parent_start = {self.start: None}
        parent_end = {self.target: None}

        visited_start = {self.start}
        visited_end = {self.target}

        while q_start and q_end:

            current = q_start.popleft()

            for neighbor in self.get_neighbors(current):

                if neighbor not in visited_start:
                    visited_start.add(neighbor)
                    parent_start[neighbor] = current
                    q_start.append(neighbor)

                    if neighbor in visited_end:
                        return self.merge(parent_start, parent_end, neighbor), visited_start | visited_end

            current = q_end.popleft()

            for neighbor in self.get_neighbors(current):

                if neighbor not in visited_end:
                    visited_end.add(neighbor)
                    parent_end[neighbor] = current
                    q_end.append(neighbor)

                    if neighbor in visited_start:
                        return self.merge(parent_start, parent_end, neighbor), visited_start | visited_end

        return None, visited_start | visited_end

    def merge(self, p1, p2, meet):

        path1 = self.build_path(p1, meet)

        path2 = []
        node = p2[meet]

        while node:
            path2.append(node)
            node = p2[node]

        return path1 + path2


# =====================================================
# TKINTER GUI
# =====================================================

class App:

    def __init__(self, root):

        self.root = root
        self.root.title("AI Pathfinder - Tkinter")

        self.size = 10
        self.grid = np.zeros((self.size, self.size), dtype=int)
        self.start = (0, 0)
        self.target = (9, 9)
        self.dynamic_obstacles = set()

        self.build_ui()
        self.draw([], [], self.start)

    def build_ui(self):

        frame = ttk.Frame(self.root)
        frame.pack(side=tk.LEFT, padx=10)

        ttk.Label(frame, text="Algorithm").pack()
        self.algo = tk.StringVar(value="BFS")
        ttk.Combobox(frame, textvariable=self.algo,
                     values=["BFS", "DFS", "UCS", "DLS", "IDDFS", "Bidirectional"]).pack(pady=5)

        ttk.Label(frame, text="Depth Limit (DLS)").pack()
        self.depth_limit = tk.IntVar(value=30)
        ttk.Entry(frame, textvariable=self.depth_limit).pack(pady=5)

        self.dynamic = tk.BooleanVar()
        ttk.Checkbutton(frame, text="Enable Dynamic Obstacles",
                        variable=self.dynamic).pack(pady=5)

        ttk.Label(frame, text="Dynamic Probability (0-1)").pack()
        self.prob = tk.DoubleVar(value=0.1)
        ttk.Entry(frame, textvariable=self.prob).pack(pady=5)

        ttk.Button(frame, text="Start",
                   command=self.start_simulation).pack(pady=10)

        ttk.Button(frame, text="Clear",
                   command=self.clear).pack(pady=5)

        self.status = ttk.Label(frame, text="")
        self.status.pack(pady=5)

        self.fig, self.ax = plt.subplots(figsize=(6, 6))
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.root)
        self.canvas.get_tk_widget().pack(side=tk.RIGHT)

    def clear(self):

        self.grid = np.zeros((self.size, self.size), dtype=int)
        self.dynamic_obstacles.clear()
        self.draw([], [], self.start)

    def draw(self, visited, path, agent):

        self.ax.clear()
        colors = np.ones((self.size, self.size, 3))

        colors[self.grid == 1] = [0.5, 0, 0.5]

        for r, c in visited:
            colors[r, c] = [0.85, 0.92, 1]

        for r, c in self.dynamic_obstacles:
            colors[r, c] = [0.6, 0, 0]

        if path:
            for r, c in path:
                colors[r, c] = [1, 0.8, 0]

        colors[self.start] = [0, 0.8, 0]
        colors[self.target] = [0.8, 0, 0]
        colors[agent] = [0, 0, 1]

        self.ax.imshow(colors)
        self.ax.set_xticks(np.arange(-0.5, self.size, 1))
        self.ax.set_yticks(np.arange(-0.5, self.size, 1))
        self.ax.grid(True)
        self.ax.set_xticklabels([])
        self.ax.set_yticklabels([])

        self.canvas.draw()

    def start_simulation(self):
        threading.Thread(target=self.run).start()

    def run(self):

        pf = Pathfinder(self.grid.copy(), self.start, self.target)
        algo = self.algo.get()

        if algo == "BFS":
            path, visited = pf.bfs()
        elif algo == "DFS":
            path, visited = pf.dfs()
        elif algo == "UCS":
            path, visited = pf.ucs()
        elif algo == "DLS":
            limit = self.depth_limit.get()
            path, visited = pf.dls(limit)
            if not path:
                self.draw(visited, [], self.start)
                self.status.config(text=f"No Path Found (Depth Limit = {limit})")
                return
        elif algo == "IDDFS":
            path, visited = pf.iddfs()
        else:
            path, visited = pf.bidirectional()

        if not path:
            self.status.config(text="No Path Found")
            return

        index = 0
        replans = 0

        while index < len(path):

            current = path[index]

            if self.dynamic.get() and random.random() < self.prob.get():

                obstacle = random.choice(path[index:])

                if obstacle != self.start and obstacle != self.target:
                    self.grid[obstacle] = 1
                    self.dynamic_obstacles.add(obstacle)

                    self.status.config(text="Dynamic obstacle! Replanning...")

                    pf = Pathfinder(self.grid.copy(), current, self.target)

                    if algo == "BFS":
                        path, visited2 = pf.bfs()
                    elif algo == "DFS":
                        path, visited2 = pf.dfs()
                    elif algo == "UCS":
                        path, visited2 = pf.ucs()
                    elif algo == "DLS":
                        limit = self.depth_limit.get()
                        path, visited2 = pf.dls(limit)
                        if not path:
                            self.status.config(text="No Path After Replanning")
                            return
                    elif algo == "IDDFS":
                        path, visited2 = pf.iddfs()
                    else:
                        path, visited2 = pf.bidirectional()

                    visited |= visited2
                    index = 0
                    replans += 1
                    continue

            self.draw(visited, path, current)
            time.sleep(0.2)
            index += 1

        self.status.config(text=f"Goal reached. Replans: {replans}")


# =====================================================
# MAIN
# =====================================================

root = tk.Tk()
app = App(root)
root.mainloop()
