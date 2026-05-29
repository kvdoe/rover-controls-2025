import rclpy
from rclpy.node import Node
from std_msgs.msg import Int32MultiArray
import numpy as np
import matplotlib.pyplot as plt
import heapq

class MapVisualizer(Node):
    def __init__(self):
        super().__init__('map_visualizer')
        self.subscription = self.create_subscription(
            Int32MultiArray,
            '/latest_map',
            self.map_callback,
            10)
        
        self.fig, self.ax = plt.subplots()
        self.map_size = 50  # Should match the publisher's map size
        self.start = (self.map_size//2, self.map_size//2)  # Start position (center of the map)
        self.goal = (25, 0)  # Example goal position
        self.get_logger().info("MapVisualizer node started.")

    def astar(self, grid, start, goal):
        start = (start[1], start[0])
        goal = (goal[1],goal[0])
        """A* path planning algorithm."""
        def heuristic(a, b):
            return abs(a[0] - b[0]) + abs(a[1] - b[1])
        
        neighbors = [(0, 1), (0, -1), (1, 0), (-1, 0)]
        #neighbors = [(0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)]
        #neighbors = [(0, 1), (0, -1), (1, 0), (-1, 0), 
        #            (1, 1), (-1, -1), (1, -1), (-1, 1), 
        #            (2, 1), (-2, -1), (2, -1), (-2, 1), 
        #            (1, 2), (-1, -2), (1, -2), (-1, 2)]

        open_set = []
        heapq.heappush(open_set, (0, start))
        came_from = {}
        g_score = {start: 0}
        f_score = {start: heuristic(start, goal)}
        
        while open_set:
            _, current = heapq.heappop(open_set)
            
            if current == goal:
                path = []
                while current in came_from:
                    path.append(current)
                    current = came_from[current]
                path.append(start)
                return path[::-1]  # Reverse the path
            
            for dx, dy in neighbors:
                neighbor = (current[0] + dx, current[1] + dy)
                if 0 <= neighbor[0] < self.map_size and 0 <= neighbor[1] < self.map_size:
                    if grid[neighbor[0], neighbor[1]] > 0:  # Obstacle
                        continue
                    tentative_g_score = g_score[current] + 1
                    if neighbor not in g_score or tentative_g_score < g_score[neighbor]:
                        came_from[neighbor] = current
                        g_score[neighbor] = tentative_g_score
                        f_score[neighbor] = tentative_g_score + heuristic(neighbor, goal)
                        heapq.heappush(open_set, (f_score[neighbor], neighbor))
        
        return []  # No path found

    def map_callback(self, msg):
        """Callback to process and visualize the map with path planning."""
        grid = np.array(msg.data).reshape((self.map_size, self.map_size))

        path = self.astar(grid, self.start, self.goal)
        
        self.ax.clear()
        extent = [0, self.map_size, 0, self.map_size]
        self.ax.imshow(np.flipud(grid), cmap='gray_r', extent=extent)
        
        if path:
            path_x, path_y = zip(*path)
            self.ax.plot(np.array(path_y), np.array(path_x), 'b-', linewidth=2, label='Planned Path')
        
        self.ax.scatter(self.start[0], self.start[1], color='red', s=50, label="Origin")
        self.ax.scatter(self.goal[0], self.goal[1], color='green', s=50, label="Goal")
        
        self.ax.set_title("Laser Scan Map with Path Planning")
        self.ax.set_xlabel("X-axis")
        self.ax.set_ylabel("Y-axis")
        self.ax.legend()
        
        plt.pause(0.1)


def main(args=None):
    rclpy.init(args=args)
    node = MapVisualizer()
    plt.ion()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()


