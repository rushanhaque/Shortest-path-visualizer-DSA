import pygame
import math
import heapq
from typing import List, Tuple, Optional
import sys
import datetime

# Initialize pygame
pygame.init()

# Constants
WIDTH, HEIGHT = 1000, 700
CONTROL_PANEL_WIDTH = 200
GRID_WIDTH_PIXELS = WIDTH - CONTROL_PANEL_WIDTH
GRID_SIZE = 20
GRID_WIDTH = GRID_WIDTH_PIXELS // GRID_SIZE
GRID_HEIGHT = HEIGHT // GRID_SIZE
FPS = 60

# Enhanced Colors
WHITE = (255, 255, 255)
LIGHT_GREY = (240, 240, 240)
BLACK = (0, 0, 0)
RED = (255, 100, 100)
BRIGHT_RED = (255, 50, 50)
GREEN = (100, 255, 100)
BRIGHT_GREEN = (50, 255, 50)
BLUE = (100, 100, 255)
BRIGHT_BLUE = (50, 50, 255)
YELLOW = (255, 255, 100)
PURPLE = (180, 100, 255)
BRIGHT_PURPLE = (200, 50, 255)
ORANGE = (255, 165, 0)
BRIGHT_ORANGE = (255, 180, 50)
GREY = (128, 128, 128)
DARK_GREY = (64, 64, 64)
CYAN = (100, 255, 255)
DARK_CYAN = (0, 200, 200)
BACKGROUND = (30, 30, 50)
PANEL_BG = (45, 45, 65)
PANEL_BORDER = (70, 70, 100)
TEXT_COLOR = (220, 220, 255)
BUTTON_COLOR = (80, 80, 120)
BUTTON_HOVER = (100, 100, 150)
BUTTON_TEXT = (240, 240, 255)

class Node:
    def __init__(self, row: int, col: int):
        self.row = row
        self.col = col
        self.x = col * GRID_SIZE
        self.y = row * GRID_SIZE
        self.color = WHITE
        self.neighbors = []
        self.weight = 1
        self.distance = float('inf')
        self.previous = None
        self.visited = False
        
        # For animation effects
        self.animation_timer = 0
        self.is_animated = False
    
    def get_pos(self) -> Tuple[int, int]:
        return self.row, self.col
    
    def is_barrier(self) -> bool:
        return self.color == BLACK
    
    def is_start(self) -> bool:
        return self.color == ORANGE
    
    def is_end(self) -> bool:
        return self.color == RED
    
    def is_open(self) -> bool:
        return self.color == GREEN
    
    def is_closed(self) -> bool:
        return self.color == BRIGHT_RED
    
    def is_path(self) -> bool:
        return self.color == PURPLE
    
    def reset(self):
        self.color = WHITE
        self.is_animated = False
        self.animation_timer = 0
    
    def make_start(self):
        self.color = ORANGE
    
    def make_end(self):
        self.color = RED
    
    def make_barrier(self):
        self.color = BLACK
    
    def make_open(self):
        self.color = GREEN
        self.is_animated = True
        self.animation_timer = 10
    
    def make_closed(self):
        self.color = BRIGHT_RED
        self.is_animated = True
        self.animation_timer = 10
    
    def make_path(self):
        self.color = PURPLE
        self.is_animated = True
        self.animation_timer = 15
    
    def update_animation(self):
        if self.is_animated and self.animation_timer > 0:
            self.animation_timer -= 1
            if self.animation_timer == 0:
                self.is_animated = False
    
    def draw(self, win):
        # Draw base node
        pygame.draw.rect(win, self.color, (self.x, self.y, GRID_SIZE, GRID_SIZE))
        
        # Draw border for better visibility
        if self.is_start():
            pygame.draw.rect(win, BRIGHT_ORANGE, (self.x, self.y, GRID_SIZE, GRID_SIZE), 2)
        elif self.is_end():
            pygame.draw.rect(win, BRIGHT_RED, (self.x, self.y, GRID_SIZE, GRID_SIZE), 2)
        elif self.is_barrier():
            pygame.draw.rect(win, DARK_GREY, (self.x, self.y, GRID_SIZE, GRID_SIZE), 1)
        elif self.is_path():
            pygame.draw.rect(win, BRIGHT_PURPLE, (self.x, self.y, GRID_SIZE, GRID_SIZE), 1)
        elif self.is_open() or self.is_closed():
            pygame.draw.rect(win, DARK_GREY, (self.x, self.y, GRID_SIZE, GRID_SIZE), 1)
        else:
            pygame.draw.rect(win, GREY, (self.x, self.y, GRID_SIZE, GRID_SIZE), 1)
        
        # Draw animation effect if active
        if self.is_animated and self.animation_timer > 0:
            alpha = min(255, self.animation_timer * 25)
            pulse_size = max(0, GRID_SIZE - self.animation_timer)
            pulse_rect = pygame.Rect(
                self.x + (GRID_SIZE - pulse_size) // 2,
                self.y + (GRID_SIZE - pulse_size) // 2,
                pulse_size,
                pulse_size
            )
            s = pygame.Surface((pulse_rect.width, pulse_rect.height))
            s.set_alpha(alpha // 3)
            s.fill(WHITE)
            win.blit(s, pulse_rect)
    
    def update_neighbors(self, grid):
        self.neighbors = []
        # Check up, down, left, right
        if self.row > 0 and not grid[self.row - 1][self.col].is_barrier():  # UP
            self.neighbors.append(grid[self.row - 1][self.col])
        
        if self.row < GRID_HEIGHT - 1 and not grid[self.row + 1][self.col].is_barrier():  # DOWN
            self.neighbors.append(grid[self.row + 1][self.col])
        
        if self.col > 0 and not grid[self.row][self.col - 1].is_barrier():  # LEFT
            self.neighbors.append(grid[self.row][self.col - 1])
        
        if self.col < GRID_WIDTH - 1 and not grid[self.row][self.col + 1].is_barrier():  # RIGHT
            self.neighbors.append(grid[self.row][self.col + 1])

def h(p1: Tuple[int, int], p2: Tuple[int, int]) -> float:
    """Heuristic function for A* algorithm"""
    x1, y1 = p1
    x2, y2 = p2
    return abs(x1 - x2) + abs(y1 - y2)

class Button:
    def __init__(self, x, y, width, height, text, action=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.action = action
        self.hovered = False
        self.clicked = False
    
    def draw(self, win, font):
        color = BUTTON_HOVER if self.hovered else BUTTON_COLOR
        pygame.draw.rect(win, color, self.rect, border_radius=5)
        pygame.draw.rect(win, PANEL_BORDER, self.rect, 2, border_radius=5)
        
        text_surf = font.render(self.text, True, BUTTON_TEXT)
        text_rect = text_surf.get_rect(center=self.rect.center)
        win.blit(text_surf, text_rect)
    
    def check_hover(self, pos):
        self.hovered = self.rect.collidepoint(pos)
        return self.hovered
    
    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.hovered:
                self.clicked = True
                if self.action:
                    self.action()
                return True
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.clicked = False
        return False

def reconstruct_path(end_node: Node, draw_func):
    """Reconstruct the path from end to start"""
    current = end_node
    while current.previous is not None:
        current = current.previous
        if not current.is_start():
            current.make_path()
        draw_func()

def dijkstra(draw_func, grid: List[List[Node]], start: Node, end: Node) -> bool:
    """Dijkstra's algorithm implementation"""
    count = 0
    open_set = [(0, count, start)]
    start.distance = 0
    open_set_hash = {start}
    
    while open_set:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
        
        current_distance, _, current = heapq.heappop(open_set)
        open_set_hash.remove(current)
        
        if current == end:
            reconstruct_path(end, draw_func)
            end.make_end()
            start.make_start()
            return True
        
        if current.distance > current_distance:
            continue
            
        current.visited = True
        if current != start:
            current.make_closed()
            
        for neighbor in current.neighbors:
            temp_distance = current.distance + neighbor.weight
            
            if temp_distance < neighbor.distance:
                neighbor.previous = current
                neighbor.distance = temp_distance
                
                if neighbor not in open_set_hash:
                    count += 1
                    heapq.heappush(open_set, (neighbor.distance, count, neighbor))
                    open_set_hash.add(neighbor)
                    if neighbor != end:
                        neighbor.make_open()
        
        draw_func()
        pygame.time.delay(50)
    
    return False

def a_star(draw_func, grid: List[List[Node]], start: Node, end: Node) -> bool:
    """A* algorithm implementation"""
    count = 0
    open_set = [(0, count, start)]
    start.distance = 0
    open_set_hash = {start}
    
    while open_set:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
        
        current_f, _, current = heapq.heappop(open_set)
        open_set_hash.remove(current)
        
        if current == end:
            reconstruct_path(end, draw_func)
            end.make_end()
            start.make_start()
            return True
        
        current.visited = True
        if current != start:
            current.make_closed()
            
        for neighbor in current.neighbors:
            temp_g_score = current.distance + neighbor.weight
            
            if temp_g_score < neighbor.distance:
                neighbor.previous = current
                neighbor.distance = temp_g_score
                f_score = temp_g_score + h(neighbor.get_pos(), end.get_pos())
                
                if neighbor not in open_set_hash:
                    count += 1
                    heapq.heappush(open_set, (f_score, count, neighbor))
                    open_set_hash.add(neighbor)
                    if neighbor != end:
                        neighbor.make_open()
        
        draw_func()
        pygame.time.delay(50)
    
    return False

def make_grid() -> List[List[Node]]:
    """Create a grid of nodes"""
    grid = []
    for i in range(GRID_HEIGHT):
        grid.append([])
        for j in range(GRID_WIDTH):
            node = Node(i, j)
            grid[i].append(node)
    return grid

def draw_grid(win):
    """Draw grid lines"""
    for i in range(GRID_HEIGHT):
        pygame.draw.line(win, GREY, (0, i * GRID_SIZE), (GRID_WIDTH_PIXELS, i * GRID_SIZE), 1)
    for j in range(GRID_WIDTH):
        pygame.draw.line(win, GREY, (j * GRID_SIZE, 0), (j * GRID_SIZE, HEIGHT), 1)

def draw_control_panel(win, font, algorithm, start, end, path_found=False, path_length=0):
    """Draw the control panel on the right side"""
    # Panel background
    panel_rect = pygame.Rect(GRID_WIDTH_PIXELS, 0, CONTROL_PANEL_WIDTH, HEIGHT)
    pygame.draw.rect(win, PANEL_BG, panel_rect)
    pygame.draw.line(win, PANEL_BORDER, (GRID_WIDTH_PIXELS, 0), (GRID_WIDTH_PIXELS, HEIGHT), 2)
    
    # Title
    title_font = pygame.font.SysFont(None, 36)
    title = title_font.render("PathFinder", True, TEXT_COLOR)
    win.blit(title, (GRID_WIDTH_PIXELS + 20, 20))
    
    # Watermark
    watermark_font = pygame.font.SysFont(None, 20)
    watermark = watermark_font.render("Made by Rushan Haque", True, TEXT_COLOR)
    win.blit(watermark, (GRID_WIDTH_PIXELS + 20, HEIGHT - 30))
    
    # Algorithm info
    algo_y = 80
    algo_title = font.render("Algorithm:", True, TEXT_COLOR)
    win.blit(algo_title, (GRID_WIDTH_PIXELS + 20, algo_y))
    
    algo_name = "Dijkstra" if algorithm == "dijkstra" else "A* Search"
    algo_text = font.render(algo_name, True, CYAN)
    win.blit(algo_text, (GRID_WIDTH_PIXELS + 20, algo_y + 30))
    
    # Legend
    legend_y = 160
    legend_title = font.render("Legend:", True, TEXT_COLOR)
    win.blit(legend_title, (GRID_WIDTH_PIXELS + 20, legend_y))
    
    # Legend items
    legend_items = [
        (ORANGE, "Start Node"),
        (RED, "End Node"),
        (BLACK, "Barrier"),
        (GREEN, "Open Set"),
        (BRIGHT_RED, "Closed Set"),
        (PURPLE, "Path")
    ]
    
    for i, (color, label) in enumerate(legend_items):
        # Draw color box
        pygame.draw.rect(win, color, (GRID_WIDTH_PIXELS + 25, legend_y + 40 + i*30, 20, 20))
        pygame.draw.rect(win, DARK_GREY, (GRID_WIDTH_PIXELS + 25, legend_y + 40 + i*30, 20, 20), 1)
        
        # Draw label
        label_text = font.render(label, True, TEXT_COLOR)
        win.blit(label_text, (GRID_WIDTH_PIXELS + 55, legend_y + 42 + i*30))
    
    # Stats
    stats_y = legend_y + 40 + len(legend_items)*30 + 20
    stats_title = font.render("Statistics:", True, TEXT_COLOR)
    win.blit(stats_title, (GRID_WIDTH_PIXELS + 20, stats_y))
    
    if start and end:
        status_text = font.render("Status: Ready", True, GREEN)
    elif start:
        status_text = font.render("Status: Set end point", True, YELLOW)
    elif end:
        status_text = font.render("Status: Set start point", True, YELLOW)
    else:
        status_text = font.render("Status: Set points", True, TEXT_COLOR)
    
    win.blit(status_text, (GRID_WIDTH_PIXELS + 20, stats_y + 30))
    
    if path_found:
        path_text = font.render(f"Path Length: {path_length}", True, CYAN)
        win.blit(path_text, (GRID_WIDTH_PIXELS + 20, stats_y + 60))

def draw(win, grid: List[List[Node]], algorithm="dijkstra", start=None, end=None, path_found=False, path_length=0):
    """Draw the entire grid and control panel"""
    # Draw background
    win.fill(BACKGROUND)
    
    # Update animations
    for row in grid:
        for node in row:
            node.update_animation()
    
    # Draw grid nodes
    for row in grid:
        for node in row:
            node.draw(win)
    
    # Draw grid lines
    draw_grid(win)
    
    # Draw control panel
    font = pygame.font.SysFont(None, 24)
    draw_control_panel(win, font, algorithm, start, end, path_found, path_length)
    
    pygame.display.update()

def get_clicked_pos(pos) -> Tuple[int, int]:
    """Get the position of the clicked node"""
    x, y = pos
    row = y // GRID_SIZE
    col = x // GRID_SIZE
    return row, col

def main():
    """Main function"""
    win = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Shortest Path Finder Visualizer - Made by Rushan Haque")
    
    grid = make_grid()
    start = [None]  # Using list to avoid nonlocal issues
    end = [None]    # Using list to avoid nonlocal issues
    path_found = [False]
    path_length = [0]
    
    run = True
    started = [False]
    
    algorithm = ["dijkstra"]  # Default algorithm
    
    # Create buttons
    button_width = CONTROL_PANEL_WIDTH - 40
    button_height = 40
    button_x = GRID_WIDTH_PIXELS + 20
    
    def clear_grid():
        start[0] = None
        end[0] = None
        path_found[0] = False
        path_length[0] = 0
        for row in grid:
            for node in row:
                node.reset()
    
    def set_algorithm(algo):
        algorithm[0] = algo
        print(f"Switched to {'Dijkstra\'s' if algo == 'dijkstra' else 'A*'} Algorithm")
    
    def run_algorithm():
        if start[0] and end[0] and not started[0]:
            for row in grid:
                for node in row:
                    node.update_neighbors(grid)
            
            started[0] = True
            path_found[0] = False
            path_length[0] = 0
            
            if algorithm[0] == "dijkstra":
                result = dijkstra(lambda: draw(win, grid, algorithm[0], start[0], end[0], path_found[0], path_length[0]), grid, start[0], end[0])
            elif algorithm[0] == "astar":
                result = a_star(lambda: draw(win, grid, algorithm[0], start[0], end[0], path_found[0], path_length[0]), grid, start[0], end[0])
            
            if result:
                path_found[0] = True
                # Calculate path length
                path_length[0] = 0
                current = end[0]
                while current.previous:
                    path_length[0] += 1
                    current = current.previous
            
            started[0] = False
    
    clear_button = Button(button_x, 400, button_width, button_height, "Clear Grid", clear_grid)
    dijkstra_button = Button(button_x, 450, button_width, button_height, "Dijkstra", 
                            lambda: set_algorithm("dijkstra"))
    astar_button = Button(button_x, 500, button_width, button_height, "A* Search", 
                         lambda: set_algorithm("astar"))
    run_button = Button(button_x, 550, button_width, button_height, "Run Algorithm", run_algorithm)
    
    buttons = [clear_button, dijkstra_button, astar_button, run_button]
    
    clock = pygame.time.Clock()
    
    while run:
        clock.tick(FPS)
        mouse_pos = pygame.mouse.get_pos()
        
        # Update button hover states
        for button in buttons:
            button.check_hover(mouse_pos)
        
        # Handle events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            
            if started[0]:
                continue
                
            # Handle button events
            for button in buttons:
                if button.handle_event(event):
                    break
            
            if pygame.mouse.get_pressed()[0]:  # LEFT CLICK
                if mouse_pos[0] < GRID_WIDTH_PIXELS:  # Only in grid area
                    pos = pygame.mouse.get_pos()
                    row, col = get_clicked_pos(pos)
                    if 0 <= row < GRID_HEIGHT and 0 <= col < GRID_WIDTH:
                        node = grid[row][col]
                        if not start[0] and node != end[0]:
                            start[0] = node
                            start[0].make_start()
                        elif not end[0] and node != start[0]:
                            end[0] = node
                            end[0].make_end()
                        elif node != end[0] and node != start[0]:
                            node.make_barrier()
            
            elif pygame.mouse.get_pressed()[2]:  # RIGHT CLICK
                if mouse_pos[0] < GRID_WIDTH_PIXELS:  # Only in grid area
                    pos = pygame.mouse.get_pos()
                    row, col = get_clicked_pos(pos)
                    if 0 <= row < GRID_HEIGHT and 0 <= col < GRID_WIDTH:
                        node = grid[row][col]
                        node.reset()
                        if node == start[0]:
                            start[0] = None
                        elif node == end[0]:
                            end[0] = None
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and start[0] and end[0] and not started[0]:
                    run_algorithm()
                
                if event.key == pygame.K_c:
                    clear_grid()
                
                if event.key == pygame.K_1:
                    set_algorithm("dijkstra")
                
                if event.key == pygame.K_2:
                    set_algorithm("astar")
        
        draw(win, grid, algorithm[0], start[0], end[0], path_found[0], path_length[0])
    
    pygame.quit()

if __name__ == "__main__":
    main()