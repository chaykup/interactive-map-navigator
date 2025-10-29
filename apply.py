import tkinter as tk
from tkinter import messagebox, simpledialog, Toplevel
import random
from collections import deque

# Graph Implementation

class Node:
    def __init__(self, name, x, y):
        self.name = name
        self.x = x
        self.y = y
        self.neighbors = {}  # {neighbor_node: {'distance': float, 'time': float, 'accessible': bool, 'closed': bool}}


class Graph:
    def __init__(self):
        self.nodes = {}

    def add_node(self, name, x, y):
        if name in self.nodes:
            raise ValueError(f"Building '{name}' already exists.")
        self.nodes[name] = Node(name, x, y)

    def add_edge(self, n1, n2, distance, time, accessible=True):
        if n1 not in self.nodes or n2 not in self.nodes:
            raise ValueError("Both buildings must exist before connecting.")
        node1, node2 = self.nodes[n1], self.nodes[n2]
        props = {'distance': distance, 'time': time, 'accessible': accessible, 'closed': False}
        node1.neighbors[node2] = props
        node2.neighbors[node1] = props

    def toggle_edge(self, n1, n2):
        node1, node2 = self.nodes[n1], self.nodes[n2]
        if node2 in node1.neighbors:
            edge = node1.neighbors[node2]
            edge['closed'] = not edge['closed']
            node2.neighbors[node1]['closed'] = edge['closed']

    def randomize_weights(self):
        for node in self.nodes.values():
            for edge in node.neighbors.values():
                edge['distance'] = round(random.uniform(50, 500), 2)
                edge['time'] = round(random.uniform(2, 45), 2)

# BFS and DFS algorithms

def bfs(graph, start, goal, accessible_only=False):
    """Breadth-first search returning node-name path and visited order."""
    start_node, goal_node = graph.nodes[start], graph.nodes[goal]
    visited = set()
    visited_order = []  # Track the order nodes are visited
    queue = deque([[start_node]])
    visited.add(start_node)  # Mark start as visited immediately
    visited_order.append(start_node)

    while queue:
        path = queue.popleft()
        node = path[-1]
        
        if node == goal_node:
            return [n.name for n in path], [n.name for n in visited_order]
        
        for neighbor, props in node.neighbors.items():
            if props['closed']:
                continue
            if accessible_only and not props['accessible']:
                continue
            if neighbor not in visited:
                visited.add(neighbor)
                visited_order.append(neighbor)
                new_path = list(path)
                new_path.append(neighbor)
                queue.append(new_path)
    return None, [n.name for n in visited_order]


def dfs(graph, start, goal, accessible_only=False):
    """Depth-first search returning node-name path and visited order."""
    start_node, goal_node = graph.nodes[start], graph.nodes[goal]
    visited = set()
    visited_order = []  # Track the order nodes are visited
    stack = [[start_node]]
    visited.add(start_node)  # Mark start as visited immediately
    visited_order.append(start_node)

    while stack:
        path = stack.pop()
        node = path[-1]
        
        if node == goal_node:
            return [n.name for n in path], [n.name for n in visited_order]
        
        for neighbor, props in node.neighbors.items():
            if props['closed']:
                continue
            if accessible_only and not props['accessible']:
                continue
            if neighbor not in visited:
                visited.add(neighbor)
                visited_order.append(neighbor)
                new_path = list(path)
                new_path.append(neighbor)
                stack.append(new_path)
    return None, [n.name for n in visited_order]

# GUI Root Window

class CampusNavigator:
    def __init__(self, root):
        self.root = root
        self.root.title("Campus Navigation System (BFS & DFS)")
        self.graph = Graph()
        self.accessible_only = tk.BooleanVar(value=False)

        # Layout
        self.root.rowconfigure(0, weight=1)
        self.root.columnconfigure(0, weight=3)
        self.root.columnconfigure(1, weight=1)

        self.canvas = tk.Canvas(root, bg="white")
        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.canvas.bind("<Configure>", self.on_resize)

        self.controls = tk.Frame(root, padx=10, pady=10)
        self.controls.grid(row=0, column=1, sticky="ns")

        self.build_controls()
        self.bind_events()

    # GUI Side Menu

    def build_controls(self):
        tk.Label(self.controls, text="Campus Controls", font=("Arial", 16, "bold")).pack(pady=8)

        tk.Button(self.controls, text="Add Path", command=self.add_edge).pack(fill="x", pady=4)
        tk.Button(self.controls, text="Toggle Path", command=self.toggle_edge).pack(fill="x", pady=4)
        tk.Button(self.controls, text="Randomize Weights", command=self.randomize_weights).pack(fill="x", pady=4)

        tk.Checkbutton(self.controls, text="Accessible Only", variable=self.accessible_only).pack(fill="x", pady=6)

        tk.Button(self.controls, text="Run BFS", command=lambda: self.run_algorithm("BFS")).pack(fill="x", pady=4)
        tk.Button(self.controls, text="Run DFS", command=lambda: self.run_algorithm("DFS")).pack(fill="x", pady=4)
        tk.Button(self.controls, text="Reset Route", command=self.reset_routes).pack(fill="x", pady=4)
        tk.Button(self.controls, text="Clear Map", command=self.clear_canvas).pack(fill="x", pady=4)

        tk.Label(self.controls, text="\nColor Legend:", font=("Arial", 12, "bold")).pack(pady=(10, 2))
        legend_text = (
            "🟩 Path Found\n\n"
            "🟧 Non-Accessible\n\n"
            "🔴 Closed Path\n\n"
            "⚫ Regular Path"
        )
        tk.Label(self.controls, text=legend_text, justify="left", font=("Arial", 11)).pack(pady=(0, 10))

    def bind_events(self):
        self.canvas.bind("<Button-1>", self.add_node_click)

    # Window Formatting and Error Prompting

    def on_resize(self, event):
        self.canvas.config(width=event.width, height=event.height)

    def center_dialog(self, win):
        root_x, root_y = self.root.winfo_x(), self.root.winfo_y()
        win.geometry(f"+{root_x + 100}+{root_y + 100}")

    def prompt_string(self, title, message):
        dialog = Toplevel(self.root)
        self.center_dialog(dialog)
        dialog.withdraw()
        result = simpledialog.askstring(title, message, parent=self.root)
        dialog.destroy()
        return result

    def show_error(self, msg):
        messagebox.showerror("Error", msg, parent=self.root)

    # Node and Edge Functions

    def add_node_click(self, event):
        name = self.prompt_string("Add Building", "Enter building name:")
        if not name:
            return
        try:
            self.graph.add_node(name, event.x, event.y)
            self.draw_node(name, event.x, event.y)
        except ValueError as e:
            self.show_error(str(e))

    def draw_node(self, name, x, y):
        w, h = 140, 70
        self.canvas.create_rectangle(x - w/2, y - h/2, x + w/2, y + h/2,
                                     fill="lightblue", outline="black", width=2, tags=("node", name))
        self.canvas.create_text(x, y, text=name, font=("Arial", 12, "bold"), tags=("node", name))

    def draw_edge(self, n1, n2, color="black", width=None):
        node1, node2 = self.graph.nodes[n1], self.graph.nodes[n2]
        
        # If width not specified, calculate based on time value
        if width is None:
            edge_props = node1.neighbors[node2]
            time_value = edge_props['time']
            # Map time (2-45) to width (1-8)
            # Minimum width: 1, Maximum width: 8
            width = 1 + ((time_value - 2) / (45 - 2)) * 7
            width = max(1, min(8, width))  # Clamp between 1 and 8
        
        self.canvas.create_line(node1.x, node1.y, node2.x, node2.y,
                                fill=color, width=width, tags=("edge", f"{n1}-{n2}"))
        # Raise nodes above edges so edges don't cover node text
        self.canvas.tag_raise("node")

    def add_edge(self):
        if len(self.graph.nodes) < 2:
            self.show_error("Need at least two buildings.")
            return
        n1 = self.prompt_string("Connect Path", "Enter first building:")
        n2 = self.prompt_string("Connect Path", "Enter second building:")
        try:
            distance = float(self.prompt_string("Distance", "Enter distance (ft):"))
            time = float(self.prompt_string("Time", "Enter time (mins):"))
            accessible = messagebox.askyesno("Accessibility", "Is this path accessible?", parent=self.root)
            self.graph.add_edge(n1, n2, distance, time, accessible)
            color = "orange" if not accessible else "black"
            self.draw_edge(n1, n2, color)
        except Exception as e:
            self.show_error(str(e))

    def toggle_edge(self):
        n1 = self.prompt_string("Toggle Path", "Enter first building:")
        n2 = self.prompt_string("Toggle Path", "Enter second building:")
        try:
            self.graph.toggle_edge(n1, n2)
            edge = self.graph.nodes[n1].neighbors[self.graph.nodes[n2]]
            color = "red" if edge["closed"] else "orange" if not edge["accessible"] else "black"
            self.canvas.delete(f"{n1}-{n2}")
            self.draw_edge(n1, n2, color)
        except Exception as e:
            self.show_error(str(e))

    def randomize_weights(self):
        self.graph.randomize_weights()
        # Redraw all edges to reflect new weights
        self.canvas.delete("edge")
        edges_drawn = set()
        for n1 in self.graph.nodes:
            for n2, props in self.graph.nodes[n1].neighbors.items():
                edge_key = tuple(sorted([n1, n2.name]))
                if edge_key in edges_drawn:
                    continue
                edges_drawn.add(edge_key)
                # Set edge color based on state
                if props['closed']:
                    color = "red"
                elif not props['accessible']:
                    color = "orange"
                else:
                    color = "black"
                self.draw_edge(n1, n2.name, color)

    # Clear canvas or route

    def clear_canvas(self):
        self.canvas.delete("all")
        self.graph = Graph()

    def reset_routes(self):
        """Turn all green/red edges back to their original colors (black/orange/red based on accessible/closed status)."""
        # Delete all edges
        self.canvas.delete("edge")
        
        # Redraw all edges with correct colors
        edges_drawn = set()
        for n1 in self.graph.nodes:
            for n2, props in self.graph.nodes[n1].neighbors.items():
                edge_key = tuple(sorted([n1, n2.name]))
                if edge_key in edges_drawn:
                    continue
                edges_drawn.add(edge_key)
                # Set edge color based on state
                if props['closed']:
                    color = "red"
                elif not props['accessible']:
                    color = "orange"
                else:
                    color = "black"
                self.draw_edge(n1, n2.name, color)

    # Calculate path to destination

    def run_algorithm(self, algo_type):
        if len(self.graph.nodes) < 2:
            self.show_error("You need at least two buildings.")
            return
        start = self.prompt_string(f"{algo_type} Start", "Enter start building:")
        goal = self.prompt_string(f"{algo_type} Goal", "Enter destination building:")
        if start not in self.graph.nodes or goal not in self.graph.nodes:
            self.show_error("Invalid start or goal.")
            return

        path, visited = (bfs if algo_type == "BFS" else dfs)(
            self.graph, start, goal, self.accessible_only.get()
        )
        self.visualize_path(path, visited, algo_type)

    def visualize_path(self, path, visited, algo_type):
        # Clear all existing edges and highlights
        self.canvas.delete("edge")
        self.canvas.delete("highlight")
        
        # Draw base network with 'edge' tag
        edges_drawn = set()
        for n1 in self.graph.nodes:
            for n2, props in self.graph.nodes[n1].neighbors.items():
                edge_key = tuple(sorted([n1, n2.name]))
                if edge_key in edges_drawn:
                    continue
                edges_drawn.add(edge_key)
                color = "red" if props['closed'] else "orange" if not props['accessible'] else "black"
                self.draw_edge(n1, n2.name, color)

        if not path:
            messagebox.showinfo("No Path Found", f"No routes found for {algo_type}", parent=self.root)
            return

        self.animate_path(path, 0)

        self.show_summary_window(algo_type, path, visited)

    # Draw green path found

    def animate_path(self, path, idx):
        if idx >= len(path) - 1:
            return
        n1, n2 = path[idx], path[idx + 1]
        self.draw_edge(n1, n2, color="green", width=5)
        self.root.after(250, lambda: self.animate_path(path, idx + 1))

    # Present summary of Full Path, Traversal Order, and Path Length

    def show_summary_window(self, algo_type, path, visited):
        summary = Toplevel(self.root)
        summary.title(f"{algo_type} Results")
        summary.transient(self.root)
        
        # Create a frame to hold all content
        content_frame = tk.Frame(summary, bg="white", padx=20, pady=20)
        content_frame.pack(fill="both", expand=True)

        # Title
        title = tk.Label(content_frame, text=f"{algo_type} Search Results", 
                        font=("Arial", 16, "bold"), bg="white", fg="black")
        title.pack(pady=(0, 15))
        
        # Full Path
        path_label = tk.Label(content_frame, text="Full Path (Node Sequence):", 
                             font=("Arial", 12, "bold"), bg="white", fg="black")
        path_label.pack(anchor="w", pady=(5,2))
        
        path_text = " → ".join(path)
        path_value = tk.Label(content_frame, text=path_text, font=("Arial", 11), 
                             bg="white", fg="black", wraplength=500, justify="left")
        path_value.pack(anchor="w", padx=20, pady=(0,10))

        # Traversal Order
        visited_label = tk.Label(content_frame, text="Traversal Order (Visited Sequence):", 
                                font=("Arial", 12, "bold"), bg="white", fg="black")
        visited_label.pack(anchor="w", pady=(5,2))
        
        visited_text = " → ".join(visited)
        visited_value = tk.Label(content_frame, text=visited_text, font=("Arial", 11), 
                                bg="white", fg="black", wraplength=500, justify="left")
        visited_value.pack(anchor="w", padx=20, pady=(0,10))

        # Path Length
        length_label = tk.Label(content_frame, text="Path Length (in edges):", 
                               font=("Arial", 12, "bold"), bg="white", fg="black")
        length_label.pack(anchor="w", pady=(5,2))
        
        length_value = tk.Label(content_frame, text=str(len(path) - 1), 
                               font=("Arial", 11), bg="white", fg="black")
        length_value.pack(anchor="w", padx=20, pady=(0,10))
        
        # Update window
        summary.update_idletasks()
        summary.geometry("600x300")
        self.center_dialog(summary)

if __name__ == "__main__":
    root = tk.Tk()
    root.state("zoomed")
    app = CampusNavigator(root)
    root.mainloop()