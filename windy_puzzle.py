import heapq
from enum import Enum
from typing import Any, Optional, List

class WindDirection(Enum):
    FROM_EAST = "From East"
    FROM_WEST = "From West"
    FROM_NORTH = "From North"
    FROM_SOUTH = "From South"

class Node:
    def __init__(self, config: List[List[Any]], g: int, h: int, expansion: int):
        self.config = config
        self.expansion = expansion
        self.f = None
        self.g = g # Total Accumulated Wind Cost
        self.h = h # Wind Cost + Number of Misplaced
        self.left: Optional[Node] = None
        self.right: Optional[Node] = None
        self.parent: Optional[Node] = None

def f_cost(node: Node) -> Any:
    return node.g + node.h

def swap(config: List[List[Any]], value: int):
    # Locate the value on the array
    height, width = findIndex(config, value)
    _height, _width = findIndex(config, '-')
    # Find the '-' and replace it with the value
    findAndReplace(config, value)
    # Replace the old placement with '-'
    config[height][width] = '-'
    
    # Determine movement direction and wind cost based on WIND_DIRECTION
    if WIND_DIRECTION == WindDirection.FROM_EAST:
        # Wind blows from east
        if width < _width: # Moving East (Against wind)
            return 3
        elif width > _width: # Moving West (With wind)
            return 1
        else: # Moving North/South (perpendicular to wind)
            return 2
    
    elif WIND_DIRECTION == WindDirection.FROM_WEST:
        # Wind blows from west 
        if width > _width: # Moving West (Against wind)
            return 3
        elif width < _width: # Moving East (With wind)
            return 1
        else: # Moving North/South (perpendicular to wind)
            return 2
    
    elif WIND_DIRECTION == WindDirection.FROM_NORTH:
        # Wind blows from north
        if height < _height: # Moving North (Against wind)
            return 3
        elif height > _height: # Moving South (With wind)
            return 1
        else: # Moving East/West (perpendicular to wind)
            return 2
    
    elif WIND_DIRECTION == WindDirection.FROM_SOUTH:
        # Wind blows from south
        if height > _height: # Moving South (Against wind)
            return 3
        elif height < _height: # Moving North (With wind)
            return 1
        else: # Moving East/West (perpendicular to wind)
            return 2
    
# Helper Function
def findIndex(grid, target):
    for i in range(len(grid)):
        for j in range(len(grid[i])):
            if grid[i][j] == target:
                return i, j
    print("findIndex failed")

# Helper Function
def findAndReplace(grid, value):
    for i in range(len(grid)):
        for j in range(len(grid[i])):
            if grid[i][j] == '-':
                grid[i][j] = value

def calcModifyManhanttan(config):
    windAccumulation = 0
    for i in range(len(config)):
        for j in range(len(config[i])):
            value = config[i][j]
            if value == '-':
                continue
            y1, x1 = findIndex(config, value)
            y2, x2 = findIndex(GOAL_CONFIG, value)
            y = y1 - y2   # row difference (up / down)
            x = x1 - x2   # column difference (left / right)
            while x or y: 
                if WIND_DIRECTION == WindDirection.FROM_NORTH:
                    # Moving down (with the wind)
                    if y > 0:
                        windAccumulation = windAccumulation + 1
                        y = y - 1
                    # Moving up (against the wind)
                    if y < 0:
                        windAccumulation = windAccumulation + 3
                        y = y + 1
                    # Left / right is side wind
                    if x > 0:
                        windAccumulation = windAccumulation + 2
                        x = x - 1
                    if x < 0:
                        windAccumulation = windAccumulation + 2
                        x = x + 1
                if WIND_DIRECTION == WindDirection.FROM_SOUTH:
                    # Moving up (with the wind)
                    if y < 0:
                        windAccumulation = windAccumulation + 1
                        y = y + 1
                    # Moving down (against the wind)
                    if y > 0:
                        windAccumulation = windAccumulation + 3
                        y = y - 1
                    # Left / right is side wind
                    if x > 0:
                        windAccumulation = windAccumulation + 2
                        x = x - 1
                    if x < 0:
                        windAccumulation = windAccumulation + 2
                        x = x + 1
                if WIND_DIRECTION == WindDirection.FROM_EAST:
                    # Moving left (with the wind)
                    if x < 0:
                        windAccumulation = windAccumulation + 1
                        x = x + 1
                    # Moving right (against the wind)
                    if x > 0:
                        windAccumulation = windAccumulation + 3
                        x = x - 1
                    # Up / down is side wind
                    if y > 0:
                        windAccumulation = windAccumulation + 2
                        y = y - 1
                    if y < 0:
                        windAccumulation = windAccumulation + 2
                        y = y + 1
                if WIND_DIRECTION == WindDirection.FROM_WEST:
                    # Moving right (with the wind)
                    if x > 0:
                        windAccumulation = windAccumulation + 1
                        x = x - 1
                    # Moving left (against the wind)
                    if x < 0:
                        windAccumulation = windAccumulation + 3
                        x = x + 1
                    # Up / down is side wind
                    if y > 0:
                        windAccumulation = windAccumulation + 2
                        y = y - 1
                    if y < 0:
                        windAccumulation = windAccumulation + 2
                        y = y + 1
    return windAccumulation

def missedPlacedTiles(config):
    misplaced = 0
    for i in range(len(config)):
        for j in range(len(config[i])):
            if config[i][j] != GOAL_CONFIG[i][j] and config[i][j] != '-':
                misplaced = misplaced + 1
    return misplaced

def expand(node: Node):
    global seniority
    nodeConfig = [row.copy() for row in node.config]
    height, width = findIndex(nodeConfig, '-')
    # West element
    if width - 1 >= 0:
        wind = swap(nodeConfig, nodeConfig[height][width - 1])
        state = tuple(tuple(row) for row in nodeConfig)
        if state not in explored:
            seniority += 1
            childNode = Node([row.copy() for row in nodeConfig], wind + node.g, calcModifyManhanttan(nodeConfig) + missedPlacedTiles(nodeConfig), seniority)
            childNode.f = f_cost(childNode)
            childNode.parent = node
            heapq.heappush(frontier, (childNode.f, seniority, childNode))
            print_config(childNode)
    nodeConfig = [row.copy() for row in node.config]
    # North element
    if height - 1 >= 0:
        wind = swap(nodeConfig, nodeConfig[height - 1][width])
        state = tuple(tuple(row) for row in nodeConfig)
        if state not in explored:
            seniority += 1
            childNode = Node([row.copy() for row in nodeConfig], wind + node.g, calcModifyManhanttan(nodeConfig) + missedPlacedTiles(nodeConfig), seniority)
            childNode.f = f_cost(childNode)
            childNode.parent = node
            heapq.heappush(frontier, (childNode.f, seniority, childNode))
            print_config(childNode)
    nodeConfig = [row.copy() for row in node.config]
    # East element
    if width + 1 < 3:
        wind = swap(nodeConfig, nodeConfig[height][width + 1])
        state = tuple(tuple(row) for row in nodeConfig)
        if state not in explored:
            seniority += 1
            childNode = Node([row.copy() for row in nodeConfig], wind + node.g, calcModifyManhanttan(nodeConfig) + missedPlacedTiles(nodeConfig), seniority)
            childNode.f = f_cost(childNode)
            childNode.parent = node
            heapq.heappush(frontier, (childNode.f, seniority, childNode))
            print_config(childNode)
    nodeConfig = [row.copy() for row in node.config]
    # South element
    if height + 1 < 3:
        wind = swap(nodeConfig, nodeConfig[height + 1][width])
        state = tuple(tuple(row) for row in nodeConfig)
        if state not in explored:
            seniority += 1
            childNode = Node([row.copy() for row in nodeConfig], wind + node.g, calcModifyManhanttan(nodeConfig) + missedPlacedTiles(nodeConfig), seniority)
            childNode.f = f_cost(childNode)
            childNode.parent = node
            heapq.heappush(frontier, (childNode.f, seniority, childNode))
            print_config(childNode)
    nodeConfig = [row.copy() for row in node.config]

def print_config(node: Node):
    for row in node.config:
        print(" ".join(str(cell).rjust(2) for cell in row))
    print(" ", node.g, "|", node.h)
    print("   #" + str(node.expansion))
    print("")

    
# Constants
INITIAL_CONFIG = [
    [1, 6, 2],
    [5, 7, 8],
    ['-', 4, 3]
]
GOAL_CONFIG = [
    [7, 8, 1],
    [6, '-', 2],
    [5, 4, 3]
]    

WIND_DIRECTION = WindDirection.FROM_EAST
frontier = []
explored = set()
seniority = 0

def main():
    global seniority
    seniority += 1
    node = Node([row.copy() for row in INITIAL_CONFIG], 0, calcModifyManhanttan(INITIAL_CONFIG) + missedPlacedTiles(INITIAL_CONFIG), seniority) #config, g, h, expansion
    node.f = f_cost(node)
    heapq.heappush(frontier, (node.f, seniority, node))
    print_config(node)
    while frontier:
        f, position, current_node = heapq.heappop(frontier)
        state = tuple(tuple(row) for row in current_node.config)
        if state in explored:
            continue   # skip this node entirely
        explored.add(state)
        if current_node.config == GOAL_CONFIG:
            print("Solution Path:")
            path = []
            pathNode = current_node

            # Collect path (goal to root)
            while pathNode:
                path.append(pathNode)
                pathNode = pathNode.parent

            for node in reversed(path):
                print_config(node)
                

            print("Goal reached!")
            return
        # Expand the current node
        expand(current_node)
    print("No solution")

if __name__ == "__main__":
    main()