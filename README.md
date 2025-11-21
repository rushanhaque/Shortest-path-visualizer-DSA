# Shortest Path Finder Visualizer

A Python application that visualizes shortest path algorithms (Dijkstra's and A*) using Pygame.

## Features
- Visualize Dijkstra's algorithm and A* algorithm
- Interactive grid where you can place start/end points and barriers
- Real-time visualization of how the algorithms explore the grid
- Color-coded representation of different node states
- Attractive dark theme UI with control panel
- Animated node transitions for better visualization
- Built-in control buttons for easy interaction
- Watermark with creator attribution
- Path length statistics

## Installation

1. Clone or download this repository
2. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

## Usage

Run the application using one of these methods:

### Method 1: Direct execution
```
python pathfinder.py
```

### Method 2: Using the launcher script
```
python run_visualizer.py
```

### Method 3: On Windows, double-click the batch file
```
run_visualizer.bat
```

### Controls
- **Left Click**: Place start point (orange), end point (red), or barriers (black)
- **Right Click**: Remove nodes
- **Spacebar**: Start the pathfinding visualization
- **C Key**: Clear the grid
- **1 Key**: Switch to Dijkstra's algorithm
- **2 Key**: Switch to A* algorithm
- **Buttons**: Use the control panel buttons to run algorithms, switch modes, and clear the grid

### How It Works
1. Place a start node (orange) and end node (red) on the grid
2. Draw barriers (black) if needed
3. Press Spacebar or click the "Run Algorithm" button to start the visualization
4. Watch as the algorithm explores nodes (green) and finds the shortest path (purple)
5. View path statistics in the control panel

## Algorithms

### Dijkstra's Algorithm
Dijkstra's algorithm guarantees the shortest path in weighted graphs with non-negative edge weights. It explores all possible paths uniformly, expanding outward from the start node.

### A* Algorithm
A* is an extension of Dijkstra's algorithm that uses a heuristic to guide the search toward the goal, making it more efficient in many cases.

## Node Colors
- **White**: Empty node
- **Orange**: Start node
- **Red**: End node
- **Black**: Barrier (obstacle)
- **Green**: Open set (nodes to be evaluated)
- **Purple**: Final path

## Requirements
- Python 3.6+
- Pygame 2.5.2