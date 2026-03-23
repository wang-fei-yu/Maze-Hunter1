import pygame
import sys
import random

pygame.init()#pygame初始化
pygame.font.init()
font = pygame.font.Font(None, 36)
score = 0

MAZE_WIDTH = 21#格子列数
MAZE_HEIGHT = 21#格子行数
CELL_SIZE = 30#单元格大小

#计算窗口尺寸
SCREEN_WIDTH = MAZE_WIDTH * CELL_SIZE
SCREEN_HEIGHT = MAZE_HEIGHT * CELL_SIZE

#颜色配置
BLACK = (0, 0, 0)#墙颜色
WHITE = (255, 255, 255)#路颜色
GRAY = (200,200,200)#网格线颜色

#窗口生成
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption('迷宫')

#角色生成
player_x, player_y = 1, 1
PLAYER_COLOR = (0, 0, 255)

# 宝藏设置
TREASURE_COLOR = (255, 215, 0)# 金色

# 敌人设置
enemy_x, enemy_y = MAZE_WIDTH - 2, MAZE_HEIGHT - 2
ENEMY_COLOR = (255, 0, 0)  # 红色

# 敌人移动计时
ENEMY_MOVE_DELAY = 500  # 毫秒
last_enemy_move = pygame.time.get_ticks()

#DFS算法绘制迷宫
def generate_maze(width, height):
    #创建全是墙的网格
    maze = [[1 for _ in range(width)] for _ in range(height)]
    #从（1，1）开始挖路
    start_x,start_y = 1,1
    maze[start_y][start_x] = 0
    #用栈记录路径
    stack = [(start_x,start_y)]
    #方向（每次走两格)
    directions = [(2,0),(0,2),(-2,0),(0,-2)]
    while stack:
        x,y = stack[-1]#查看当前位置
        #查找可挖邻居
        neighbors = []
        for dx,dy in directions:
            nx,ny = x+dx,y+dy
            if 0 <= nx < width and 0 <= ny < height and maze[ny][nx] == 1:
                neighbors.append((nx,ny,dx,dy))
        if neighbors:
            nx,ny,dx,dy = random.choice(neighbors)
            wall_x,wall_y = x + dx//2, y + dy//2
            maze[wall_y][wall_x] = 0
            maze[ny][nx] = 0
            stack.append((nx,ny))
        else:
            stack.pop()
    return maze


def add_loops(maze, loop_chance=0.3):
    #环路创造
    height = len(maze)
    width = len(maze[0])
    # 遍历所有格子（跳过边界）
    for y in range(1, height - 1):
        for x in range(1, width - 1):
            # 只考虑当前格子是路的情况
            if maze[y][x] != 0:
                continue
            # 检查右方邻居（水平方向）
            if x + 2 < width:
                # 如果当前格子是路，右边隔一个格子也是路，且中间是墙
                if maze[y][x + 2] == 0 and maze[y][x + 1] == 1:
                    if random.random() < loop_chance:
                        maze[y][x + 1] = 0  # 打通中间的墙

            # 检查下方邻居（垂直方向）
            if y + 2 < height:
                if maze[y + 2][x] == 0 and maze[y + 1][x] == 1:
                    if random.random() < loop_chance:
                        maze[y + 1][x] = 0
    return maze
def draw_maze(maze):
    #绘制墙和路
    for y in range(len(maze)):
        for x in range(len(maze[0])):
            rect = pygame.Rect(x * CELL_SIZE,y * CELL_SIZE,CELL_SIZE,CELL_SIZE)
            if maze[y][x] == 1: #墙
                pygame.draw.rect(screen,BLACK,rect)
            else:
                pygame.draw.rect(screen,WHITE,rect)
            pygame.draw.rect(screen,GRAY,rect,1)
#宝藏设置
def random_treasure_position(maze, player_x, player_y):
    # 收集所有路格子坐标
    walkable = []
    for y in range(len(maze)):
        for x in range(len(maze[0])):
            if maze[y][x] == 0:  # 是路
                walkable.append((x, y))
    # 排除玩家位置
    if (player_x, player_y) in walkable:
        walkable.remove((player_x, player_y))
    # 随机选一个
    if walkable:
        return random.choice(walkable)
    else:
        return None
#敌人追捕(A*算法)
def astar(maze, start, goal):
    open_set = {start}
    came_from = {}
    g = {start: 0}
    f = {start: abs(start[0] - goal[0]) + abs(start[1] - goal[1])}  # 曼哈顿启发
    while open_set:
        # 找到 f 值最小的节点
        current = min(open_set, key=lambda pos: f[pos])
        if current == goal:
            # 重构路径
            path = []
            while current in came_from:
                path.append(current)
                current = came_from[current]
            path.append(start)
            path.reverse()
            return path
        open_set.remove(current)
        # 检查四个邻居
        for dx, dy in [(0, -1), (0, 1), (-1, 0), (1, 0)]:
            nx, ny = current[0] + dx, current[1] + dy
            neighbor = (nx, ny)
            # 边界和碰撞（迷宫必须是路）
            if 0 <= nx < MAZE_WIDTH and 0 <= ny < MAZE_HEIGHT and maze[ny][nx] == 0:
                tentative_g = g[current] + 1
                if neighbor not in g or tentative_g < g[neighbor]:
                    came_from[neighbor] = current
                    g[neighbor] = tentative_g
                    f[neighbor] = tentative_g + abs(nx - goal[0]) + abs(ny - goal[1])
                    if neighbor not in open_set:
                        open_set.add(neighbor)
    return None  # 无路径
#画迷宫
maze = generate_maze(MAZE_WIDTH, MAZE_HEIGHT)
maze = add_loops(maze, loop_chance=0.15)
treasure_x, treasure_y = random_treasure_position(maze, player_x, player_y)
clock = pygame.time.Clock()
running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            # 退出
            if event.key == pygame.K_ESCAPE:
                running = False
            # 移动处理
            new_x, new_y = player_x, player_y
            if event.key in (pygame.K_UP, pygame.K_w):
                new_y -= 1
            elif event.key in (pygame.K_DOWN, pygame.K_s):
                new_y += 1
            elif event.key in (pygame.K_LEFT, pygame.K_a):
                new_x -= 1
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                new_x += 1
            else:
                continue
            # 边界和碰撞检测
            if 0 <= new_x < MAZE_WIDTH and 0 <= new_y < MAZE_HEIGHT:
                if maze[new_y][new_x] == 0:  # 0 表示路
                    player_x, player_y = new_x, new_y
                    # 检查是否吃到宝藏
                    if player_x == treasure_x and player_y == treasure_y:
                        score += 1
                        # 重新生成宝藏
                        treasure_x, treasure_y = random_treasure_position(maze, player_x, player_y)
    screen.fill(BLACK)
    draw_maze(maze)
    # 敌人移动
    now = pygame.time.get_ticks()
    if now - last_enemy_move >= ENEMY_MOVE_DELAY:
        # 计算路径
        path = astar(maze, (enemy_x, enemy_y), (player_x, player_y))
        if path and len(path) > 1:
            # 取路径下一步
            next_x, next_y = path[1]
            # 移动敌人
            enemy_x, enemy_y = next_x, next_y
        last_enemy_move = now
    if enemy_x == player_x and enemy_y == player_y:
        # 游戏c惩罚逻辑
        score = 0
    #绘制宝藏
    if treasure_x is not None and treasure_y is not None:
        treasure_rect = pygame.Rect(treasure_x * CELL_SIZE, treasure_y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
        pygame.draw.rect(screen, TREASURE_COLOR, treasure_rect)
    # 绘制玩家
    player_rect = pygame.Rect(player_x * CELL_SIZE, player_y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
    pygame.draw.rect(screen, PLAYER_COLOR, player_rect)
    # 绘制敌人
    enemy_rect = pygame.Rect(enemy_x * CELL_SIZE, enemy_y * CELL_SIZE, CELL_SIZE, CELL_SIZE)
    pygame.draw.rect(screen, ENEMY_COLOR, enemy_rect)
    #绘制分数
    score_text = font.render(f"Score: {score}", True, (255, 255, 255))  # 白色
    screen.blit(score_text, (10, 10))  # 放在左上角
    pygame.display.flip()
    clock.tick(60)
pygame.quit()
sys.exit()
