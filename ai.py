import pygame
import time
from heapq import heappush, heappop

class AI:
    def __init__(self, game):
        self.game = game
        self.last_move_time = 0
        self.move_delay = 0.3
        self.moves = None
        self.move_index = 0

    def solve(self):
        current_time = time.time()
        if current_time - self.last_move_time < self.move_delay:
            return

        if self.moves is None or self.move_index >= len(self.moves):
            self.moves = self.a_star_solve()
            self.move_index = 0
            if not self.moves:
                self.game.message_board.add_message("No solution found!")
                return

        if self.move_index < len(self.moves):
            dx, dy = self.moves[self.move_index]
            self.game.move_player(dx, dy)
            self.move_index += 1
            self.last_move_time = current_time

    # def a_star_solve(self):
    #     start_state = (self.game.player.x, self.game.player.y,
    #                   tuple((box.x, box.y) for box in self.game.boxes))
    #     goal_positions = set(self.game.goals)

    #     open_set = []
    #     heappush(open_set, (0, 0, start_state, []))
    #     came_from = {}
    #     g_score = {start_state: 0}
    #     f_score = {start_state: self.heuristic(start_state, goal_positions)}

    #     directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    #     while open_set:
    #         _, current_g, current_state, moves = heappop(open_set)
    #         player_x, player_y, boxes = current_state
    #         boxes = list(boxes)

    #         if self.is_goal_state(boxes, goal_positions):
    #             return moves

    #         for dx, dy in directions:
    #             new_x, new_y = player_x + dx, player_y + dy
    #             new_boxes = boxes[:]

    #             if not (0 <= new_x < len(self.game.grid[0]) and 0 <= new_y < len(self.game.grid)):
    #                 continue
    #             if self.game.grid[new_y][new_x] == "#":
    #                 continue

    #             box_pushed = False
    #             for i, (bx, by) in enumerate(new_boxes):
    #                 if bx == new_x and by == new_y:
    #                     new_box_x, new_box_y = bx + dx, by + dy
    #                     if (not (0 <= new_box_x < len(self.game.grid[0]) and 0 <= new_box_y < len(self.game.grid)) or
    #                         self.game.grid[new_box_y][new_box_x] == "#" or
    #                         (new_box_x, new_box_y) in new_boxes):
    #                         box_pushed = False
    #                         break
    #                     new_boxes[i] = (new_box_x, new_box_y)
    #                     box_pushed = True
    #                     break

    #             new_state = (new_x, new_y, tuple(new_boxes))
    #             new_g = current_g + 1
    #             new_moves = moves + [(dx, dy)]

    #             if new_state not in g_score or new_g < g_score[new_state]:
    #                 g_score[new_state] = new_g
    #                 h = self.heuristic(new_state, goal_positions)
    #                 f = new_g + h
    #                 heappush(open_set, (f, new_g, new_state, new_moves))
    #                 came_from[new_state] = current_state

    #     return []



    def a_star_solve(self):
        start_state = (self.game.player.x, self.game.player.y,
                       tuple((box.x, box.y) for box in self.game.boxes))
        goal_positions = set(self.game.goals)

        # Kiểm tra Deadlock khởi tạo
        if self.is_state_deadlock(start_state[2], goal_positions):
            self.game.message_board.add_message("Initial state is a deadlock! Cannot solve.")
            return []
        
        open_set = []
        heappush(open_set, (0, 0, start_state, []))
        g_score = {start_state: 0}
        
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)] # (dx, dy)

        while open_set:
            _, current_g, current_state, moves = heappop(open_set)
            player_x, player_y, boxes = current_state
            boxes = list(boxes)

            if self.is_goal_state(boxes, goal_positions):
                return moves

            for dx, dy in directions:
                new_x, new_y = player_x + dx, player_y + dy
                new_boxes = boxes[:]
                
                # 1. Kiểm tra giới hạn/tường
                if not (0 <= new_x < len(self.game.grid[0]) and 0 <= new_y < len(self.game.grid)):
                    continue
                if self.game.grid[new_y][new_x] == "#":
                    continue

                box_index = -1
                for i, (bx, by) in enumerate(boxes):
                    if bx == new_x and by == new_y:
                        box_index = i
                        break
                
                box_pushed = False
                
                if box_index != -1: # Trường hợp 2: Có hộp ở vị trí mới của người chơi
                    # Tính toán vị trí mới của hộp
                    new_box_x, new_box_y = new_x + dx, new_y + dy
                    
                    # Kiểm tra xem hộp có thể được đẩy không
                    is_out_of_bounds = not (0 <= new_box_x < len(self.game.grid[0]) and 0 <= new_box_y < len(self.game.grid))
                    is_wall_block = self.game.grid[new_box_y][new_box_x] == "#"
                    is_box_block = (new_box_x, new_box_y) in boxes
                    
                    if is_out_of_bounds or is_wall_block or is_box_block:
                        # Hộp không thể đẩy -> Di chuyển không hợp lệ, BỎ QUA trạng thái này
                        continue
                    
                    # Đẩy hộp thành công
                    new_boxes[box_index] = (new_box_x, new_box_y)
                    box_pushed = True
                    
                # Trường hợp 3: Di chuyển đến ô trống -> new_boxes không đổi, box_pushed = False

                # Tạo trạng thái kế tiếp
                new_state = (new_x, new_y, tuple(new_boxes))
                new_g = current_g + 1
                new_moves = moves + [(dx, dy)]
                
                # *** CẮT TỈA DEADLOCK (Chỉ khi đẩy hộp) ***
                if box_pushed and self.is_state_deadlock(new_state[2], goal_positions):
                    continue
                # ************************

                # 3. CẬP NHẬT G_SCORE
                if new_state not in g_score or new_g < g_score[new_state]:
                    g_score[new_state] = new_g
                    
                    h = self.heuristic(new_state, goal_positions)
                    f = new_g + h
                    
                    heappush(open_set, (f, new_g, new_state, new_moves))

        self.game.message_board.add_message("A* Search exhausted. No solution found.")
        return []

    def heuristic(self, state, goal_positions):
        _, _, boxes = state
        total_dist = 0
        unmatched_goals = goal_positions.copy()

        for box_x, box_y in boxes:
            min_dist = float('inf')
            for goal_x, goal_y in unmatched_goals:
                dist = abs(box_x - goal_x) + abs(box_y - goal_y)
                min_dist = min(min_dist, dist)
            total_dist += min_dist

        return total_dist

    def is_goal_state(self, boxes, goal_positions):
        box_set = set(boxes)
        return box_set.issubset(goal_positions) and len(box_set) == len(goal_positions)
    
    def is_deadlock_position(self, x, y, goal_positions):
        """
        Kiểm tra deadlock cơ bản: Hộp bị đẩy vào góc mà vị trí đó không phải là mục tiêu.
        Đơn giản hóa: Góc (x,y) bị kẹp giữa 2 bức tường.
        """
        if (x, y) in goal_positions:
            return False  # Vị trí mục tiêu không phải deadlock
        
        grid = self.game.grid
        rows = len(grid)
        cols = len(grid[0])
        
        # 1. Kiểm tra 4 góc:
        # Nếu (x, y) kẹp giữa tường theo (Đông-Tây) và (Bắc-Nam)
        
        is_wall_north = y > 0 and grid[y - 1][x] == '#'
        is_wall_south = y < rows - 1 and grid[y + 1][x] == '#'
        is_wall_west = x > 0 and grid[y][x - 1] == '#'
        is_wall_east = x < cols - 1 and grid[y][x + 1] == '#'
        
        # Deadlock: Kẹt góc giữa 2 bức tường (N-W), (N-E), (S-W), (S-E)
        if (is_wall_north and is_wall_west) or \
           (is_wall_north and is_wall_east) or \
           (is_wall_south and is_wall_west) or \
           (is_wall_south and is_wall_east):
            return True

        # 2. Kiểm tra dọc tường (Linear Deadlock - Đơn giản):
        # Hộp nằm sát tường, và cả hai bên của nó đều là hộp khác hoặc tường. 
        # (Phần này phức tạp hơn, tạm thời bỏ qua để giữ cho AI đơn giản)

        return False

    def is_state_deadlock(self, boxes, goal_positions):
        """Kiểm tra xem bất kỳ hộp nào có ở vị trí deadlock không."""
        for box_x, box_y in boxes:
            if self.is_deadlock_position(box_x, box_y, goal_positions):
                return True
        return False
