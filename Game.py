import cv2
import mediapipe as mp
import numpy as np
import random
import pygame
from pygame.locals import QUIT, MOUSEBUTTONDOWN
import time

class ZombieShooter:
    def __init__(self):
        pygame.init()
        pygame.mixer.init()

        self.screen_w, self.screen_h = 1400, 800
        self.screen = pygame.display.set_mode((self.screen_w, self.screen_h))
        pygame.display.set_caption("僵尸灵符")
        
        self.font = pygame.font.SysFont("JetBrains Mono NL", 20)
        self.game_over_font = pygame.font.SysFont("JetBrains Mono NL", 45)
        
        self.green_dot = pygame.image.load('/home/c/Game/fuzhou.png')
        self.green_dot = pygame.transform.scale(self.green_dot, (50, 50))
        self.red_dot = pygame.image.load('/home/c/Game/ww1.png')
        self.red_dot = pygame.transform.scale(self.red_dot, (100, 100))
        self.red_dot2 = pygame.image.load('/home/c/Game/ww2.png')
        self.red_dot2 = pygame.transform.scale(self.red_dot2, (100, 100))
        self.female_zombie = pygame.image.load('/home/c/Game/nvgui.png')
        self.female_zombie = pygame.transform.scale(self.female_zombie, (100, 100))
        self.hit_effect = pygame.image.load('/home/c/Game/fuzhou2.png')
        self.hit_effect = pygame.transform.scale(self.hit_effect, (200, 200))
        self.bomb_item = pygame.image.load('/home/c/Game/baozha.png')
        self.bomb_item = pygame.transform.scale(self.bomb_item, (50, 50))
        self.freeze_item = pygame.image.load('/home/c/Game/dingsheng.png')
        self.freeze_item = pygame.transform.scale(self.freeze_item, (50, 50))
        self.health_item = pygame.image.load('/home/c/Game/shengyi.png')
        self.health_item = pygame.transform.scale(self.health_item, (100, 100))
        self.baiwuchang_item = pygame.image.load('/home/c/Game/baiwuchang.png')
        self.baiwuchang_item = pygame.transform.scale(self.baiwuchang_item, (100, 100))
        self.heiwuchang_item = pygame.image.load('/home/c/Game/heiwuchang.png')
        self.heiwuchang_item = pygame.transform.scale(self.heiwuchang_item, (100, 100))
        self.daoshi_item = pygame.image.load('/home/c/Game/daoshi.png')  # 新增道士
        self.daoshi_item = pygame.transform.scale(self.daoshi_item, (70, 80))

        self.hit_sound = pygame.mixer.Sound('/home/c/Game/xiaochu.wav')
        pygame.mixer.music.load('/home/c/Game/jiangshi.wav')
        pygame.mixer.music.set_volume(0.9)
        pygame.mixer.music.play(-1)
        
        self.hit_effect_timer = 0
        self.hit_position = None
        self.freeze_timer = 0
        self.move_timer = 0  # 横向移动计时器
        self.move_direction = 0  # 横向移动方向：1 为右，-1 为左，0 为无移动
        self.upward_timer = 0  # 向上移动计时器

        self.cap = cv2.VideoCapture(0)
        if not self.cap.isOpened():
            raise RuntimeError("Failed to open webcam")
        
        self.cap.set(cv2.CAP_PROP_FPS, 120)
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
        
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.7,
            max_num_hands=1
        )
        self.mp_draw = mp.solutions.drawing_utils
        
        self.reset_game()

    def reset_game(self):
        self.zombies = []
        self.freeze_items = []
        self.health_items = []
        self.baiwuchang_items = []
        self.heiwuchang_items = []
        self.daoshi_items = []  # 道士物品列表
        self.score = 0
        self.health = 3
        self.combo = 0
        self.combo_timer = 0
        self.difficulty_level = 1
        self.score_multiplier = 1.0
        self.last_shot_time = time.time()
        self.last_spawn_time = time.time()
        self.game_over = False
        self.freeze_timer = 0
        self.move_timer = 0
        self.move_direction = 0
        self.upward_timer = 0

        pygame.mixer.music.play(-1)
        
        self.zombie_types = {
            "ww1": {"points": 1, "speed_range": (1, 3)},
            "ww2": {"points": 4, "speed_range": (2, 4)},
            "nvgui": {"points": 3, "speed_range": (2, 3)},
            "bomb": {"points": 0, "speed_range": (1, 2)},
            "freeze": {"points": 10, "speed_range": (1, 2)},
            "health": {"points": 0, "speed_range": (1, 2)},
            "baiwuchang": {"points": 0, "speed_range": (1, 2)},
            "heiwuchang": {"points": 0, "speed_range": (1, 2)},
            "daoshi": {"points": 0, "speed_range": (1, 2)}  # 道士属性
        }
        
        self.spawn_rate = 0.05
        self.spawn_interval = 1

    def spawn_zombie(self):
        zombie_x = random.randint(50, self.screen_w - 50)
        zombie_y = -50
        rand = random.random()
        if rand < 0.1:  # 10% 概率生成炸弹
            zombie_type = "bomb"
        elif rand < 0.2:  # 10% 概率生成冻结物品
            zombie_type = "freeze"
            self.freeze_items.append([zombie_x, zombie_y, random.randint(1, 2)])
            return
        elif rand < 0.3:  # 10% 概率生成生命物品
            zombie_type = "health"
            self.health_items.append([zombie_x, zombie_y, random.randint(1, 2)])
            return
        elif rand < 0.4:  # 10% 概率生成白无常
            zombie_type = "baiwuchang"
            self.baiwuchang_items.append([zombie_x, zombie_y, random.randint(1, 2)])
            return
        elif rand < 0.5:  # 10% 概率生成黑无常
            zombie_type = "heiwuchang"
            self.heiwuchang_items.append([zombie_x, zombie_y, random.randint(1, 2)])
            return
        elif rand < 0.6:  # 10% 概率生成道士
            zombie_type = "daoshi"
            self.daoshi_items.append([zombie_x, zombie_y, random.randint(1, 2)])
            return
        elif rand < 0.85:  # 25% 概率生成女僵尸
            zombie_type = "nvgui"
        else:  # 15% 概率生成普通僵尸
            zombie_type = "ww2" if random.randint(1, 6) == 1 else "ww1"
        
        speed = random.randint(
            self.zombie_types[zombie_type]["speed_range"][0],
            self.zombie_types[zombie_type]["speed_range"][1]
        ) * self.difficulty_level
        
        if zombie_type not in ["freeze", "health", "baiwuchang", "heiwuchang", "daoshi"]:
            self.zombies.append([zombie_x, zombie_y, speed, zombie_type])

    def move_zombies(self):
        # 纵向移动（受冻结和道士效果控制）
        upward_speed = -3 if (self.upward_timer and time.time() - self.upward_timer < 5.0) else 0  # 向上速度（负值）
        if not self.freeze_timer or time.time() - self.freeze_timer >= 3.0:
            for zombie in self.zombies:
                zombie[1] += zombie[2] + upward_speed  # 正常下落速度加上向上速度
                zombie[1] = max(-50, min(self.screen_h, zombie[1]))  # 限制不超出屏幕
            for freeze_item in self.freeze_items:
                freeze_item[1] += freeze_item[2]
            for health_item in self.health_items:
                health_item[1] += health_item[2]
            for baiwuchang_item in self.baiwuchang_items:
                baiwuchang_item[1] += baiwuchang_item[2]
            for heiwuchang_item in self.heiwuchang_items:
                heiwuchang_item[1] += heiwuchang_item[2]
            for daoshi_item in self.daoshi_items:
                daoshi_item[1] += daoshi_item[2]
        
        # 横向移动（受白/黑无常效果控制）
        if self.move_timer and time.time() - self.move_timer < 5.0:
            move_speed = 3  # 横向移动速度
            for zombie in self.zombies:
                zombie[0] += move_speed * self.move_direction
                zombie[0] = max(50, min(self.screen_w - 50, zombie[0]))

    def check_collision(self, target_x, target_y):
        hit = False
        zombies_to_remove = []
        freeze_items_to_remove = []
        health_items_to_remove = []
        baiwuchang_items_to_remove = []
        heiwuchang_items_to_remove = []
        daoshi_items_to_remove = []
        
        for zombie in self.zombies:
            zombie_x, zombie_y = zombie[0], zombie[1]
            if abs(zombie_x - target_x) < 50 and abs(zombie_y - target_y) < 50:
                if zombie[3] == "bomb":
                    self.zombies.clear()
                    self.score += 50
                    self.hit_effect_timer = time.time()
                    self.hit_position = (zombie_x, zombie_y)
                    self.hit_sound.play()
                    return True
                else:
                    base_points = self.zombie_types[zombie[3]]["points"]
                    combo_bonus = self.combo * 2
                    total_points = int((base_points + combo_bonus) * self.score_multiplier)
                    self.score += total_points
                    self.combo += 1
                    self.combo_timer = time.time()
                    self.hit_effect_timer = time.time()
                    self.hit_position = (zombie_x, zombie_y)
                    self.hit_sound.play()
                    self.update_difficulty()
                zombies_to_remove.append(zombie)
                hit = True
        
        for freeze_item in self.freeze_items:
            freeze_x, freeze_y = freeze_item[0], freeze_item[1]
            if abs(freeze_x - target_x) < 50 and abs(freeze_y - target_y) < 50:
                self.score += 10
                self.freeze_timer = time.time()
                self.hit_effect_timer = time.time()
                self.hit_position = (freeze_x, freeze_y)
                self.hit_sound.play()
                freeze_items_to_remove.append(freeze_item)
                hit = True
        
        for health_item in self.health_items:
            health_x, health_y = health_item[0], health_item[1]
            if abs(health_x - target_x) < 50 and abs(health_y - target_y) < 50:
                self.health += 1
                self.hit_effect_timer = time.time()
                self.hit_position = (health_x, health_y)
                self.hit_sound.play()
                health_items_to_remove.append(health_item)
                hit = True
        
        for baiwuchang_item in self.baiwuchang_items:
            bai_x, bai_y = baiwuchang_item[0], baiwuchang_item[1]
            if abs(bai_x - target_x) < 50 and abs(bai_y - target_y) < 50:
                self.move_timer = time.time()
                self.move_direction = 1
                self.hit_effect_timer = time.time()
                self.hit_position = (bai_x, bai_y)
                self.hit_sound.play()
                baiwuchang_items_to_remove.append(baiwuchang_item)
                hit = True
        
        for heiwuchang_item in self.heiwuchang_items:
            hei_x, hei_y = heiwuchang_item[0], heiwuchang_item[1]
            if abs(hei_x - target_x) < 50 and abs(hei_y - target_y) < 50:
                self.move_timer = time.time()
                self.move_direction = -1
                self.hit_effect_timer = time.time()
                self.hit_position = (hei_x, hei_y)
                self.hit_sound.play()
                heiwuchang_items_to_remove.append(heiwuchang_item)
                hit = True
        
        for daoshi_item in self.daoshi_items:
            dao_x, dao_y = daoshi_item[0], daoshi_item[1]
            if abs(dao_x - target_x) < 50 and abs(dao_y - target_y) < 50:
                self.upward_timer = time.time()  # 启动向上移动
                self.hit_effect_timer = time.time()
                self.hit_position = (dao_x, dao_y)
                self.hit_sound.play()
                daoshi_items_to_remove.append(daoshi_item)
                hit = True
        
        for zombie in zombies_to_remove:
            if zombie in self.zombies:
                self.zombies.remove(zombie)
        for freeze_item in freeze_items_to_remove:
            if freeze_item in self.freeze_items:
                self.freeze_items.remove(freeze_item)
        for health_item in health_items_to_remove:
            if health_item in self.health_items:
                self.health_items.remove(health_item)
        for baiwuchang_item in baiwuchang_items_to_remove:
            if baiwuchang_item in self.baiwuchang_items:
                self.baiwuchang_items.remove(baiwuchang_item)
        for heiwuchang_item in heiwuchang_items_to_remove:
            if heiwuchang_item in self.heiwuchang_items:
                self.heiwuchang_items.remove(heiwuchang_item)
        for daoshi_item in daoshi_items_to_remove:
            if daoshi_item in self.daoshi_items:
                self.daoshi_items.remove(daoshi_item)
        
        return hit

    def update_difficulty(self):
        new_difficulty = 1 + (self.score // 100)
        if new_difficulty != self.difficulty_level:
            self.difficulty_level = min(new_difficulty, 5)
            self.spawn_rate = min(0.05 + (self.difficulty_level - 1) * 0.02, 0.15)
            self.score_multiplier = 1.0 + (self.difficulty_level - 1) * 0.2

    def update_combo(self):
        if time.time() - self.combo_timer > 2.0 and self.combo > 0:
            self.combo = 0

    def draw_game_over(self):
        overlay = pygame.Surface((self.screen_w, self.screen_h))
        overlay.set_alpha(128)
        overlay.fill((0, 0, 0))
        self.screen.blit(overlay, (0, 0))
        
        game_over_text = self.game_over_font.render("Game Over!!", True, (255, 0, 0))
        score_text = self.font.render(f"Final Score: {self.score}", True, (255, 255, 255))
        restart_text = self.font.render("Click to Restart", True, (0, 255, 0))
        
        self.screen.blit(game_over_text, (self.screen_w//2 - 150, self.screen_h//2 - 100))
        self.screen.blit(score_text, (self.screen_w//2 - 100, self.screen_h//2))
        self.screen.blit(restart_text, (self.screen_w//2 - 100, self.screen_h//2 + 50))

    def run(self):
        clock = pygame.time.Clock()
        while True:
            if not self.game_over:
                ret, frame = self.cap.read()
                if not ret:
                    print("Camera Error")
                    continue
                
                frame = cv2.flip(frame, 1)
                rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                results = self.hands.process(rgb_frame)
                
                target_x, target_y = self.screen_w // 2, self.screen_h // 2
                
                if results.multi_hand_landmarks:
                    for hand_landmarks in results.multi_hand_landmarks:
                        thumb_tip = hand_landmarks.landmark[self.mp_hands.HandLandmark.THUMB_TIP]
                        target_x = int(thumb_tip.x * self.screen_w)
                        target_y = int(thumb_tip.y * self.screen_h)
                        
                        index_tip = hand_landmarks.landmark[self.mp_hands.HandLandmark.INDEX_FINGER_TIP]
                        thumb_tip_x = thumb_tip.x * self.screen_w
                        thumb_tip_y = thumb_tip.y * self.screen_h
                        index_tip_x = index_tip.x * self.screen_w
                        index_tip_y = index_tip.y * self.screen_h
                        pinch_distance = np.sqrt((thumb_tip_x - index_tip_x)**2 + (thumb_tip_y - index_tip_y)**2)
                        
                        if pinch_distance < 50:
                            if self.check_collision(target_x, target_y):
                                self.last_shot_time = time.time()
                
                self.move_zombies()
                self.update_combo()
                
                zombies_to_remove = []
                freeze_items_to_remove = []
                health_items_to_remove = []
                baiwuchang_items_to_remove = []
                heiwuchang_items_to_remove = []
                daoshi_items_to_remove = []
                for zombie in self.zombies:
                    if zombie[1] > self.screen_h:
                        if zombie[3] != "bomb":
                            self.health -= 1
                            self.combo = 0
                        zombies_to_remove.append(zombie)
                        if self.health <= 0:
                            self.game_over = True
                for freeze_item in self.freeze_items:
                    if freeze_item[1] > self.screen_h:
                        freeze_items_to_remove.append(freeze_item)
                for health_item in self.health_items:
                    if health_item[1] > self.screen_h:
                        health_items_to_remove.append(health_item)
                for baiwuchang_item in self.baiwuchang_items:
                    if baiwuchang_item[1] > self.screen_h:
                        baiwuchang_items_to_remove.append(baiwuchang_item)
                for heiwuchang_item in self.heiwuchang_items:
                    if heiwuchang_item[1] > self.screen_h:
                        heiwuchang_items_to_remove.append(heiwuchang_item)
                for daoshi_item in self.daoshi_items:
                    if daoshi_item[1] > self.screen_h:
                        daoshi_items_to_remove.append(daoshi_item)
                
                for zombie in zombies_to_remove:
                    if zombie in self.zombies:
                        self.zombies.remove(zombie)
                for freeze_item in freeze_items_to_remove:
                    if freeze_item in self.freeze_items:
                        self.freeze_items.remove(freeze_item)
                for health_item in health_items_to_remove:
                    if health_item in self.health_items:
                        self.health_items.remove(health_item)
                for baiwuchang_item in baiwuchang_items_to_remove:
                    if baiwuchang_item in self.baiwuchang_items:
                        self.baiwuchang_items.remove(baiwuchang_item)
                for heiwuchang_item in heiwuchang_items_to_remove:
                    if heiwuchang_item in self.heiwuchang_items:
                        self.heiwuchang_items.remove(heiwuchang_item)
                for daoshi_item in daoshi_items_to_remove:
                    if daoshi_item in self.daoshi_items:
                        self.daoshi_items.remove(daoshi_item)
                
                self.screen.fill((103, 130, 95))
                
                for zombie in self.zombies:
                    if zombie[3] == "ww2":
                        self.screen.blit(self.red_dot2, (zombie[0] - 20, zombie[1] - 20))
                    elif zombie[3] == "ww1":
                        self.screen.blit(self.red_dot, (zombie[0] - 20, zombie[1] - 20))
                    elif zombie[3] == "nvgui":
                        self.screen.blit(self.female_zombie, (zombie[0] - 20, zombie[1] - 20))
                    elif zombie[3] == "bomb":
                        self.screen.blit(self.bomb_item, (zombie[0] - 25, zombie[1] - 25))
                
                for freeze_item in self.freeze_items:
                    self.screen.blit(self.freeze_item, (freeze_item[0] - 25, freeze_item[1] - 25))
                
                for health_item in self.health_items:
                    self.screen.blit(self.health_item, (health_item[0] - 25, health_item[1] - 25))
                
                for baiwuchang_item in self.baiwuchang_items:
                    self.screen.blit(self.baiwuchang_item, (baiwuchang_item[0] - 25, baiwuchang_item[1] - 25))
                
                for heiwuchang_item in self.heiwuchang_items:
                    self.screen.blit(self.heiwuchang_item, (heiwuchang_item[0] - 25, heiwuchang_item[1] - 25))
                
                for daoshi_item in self.daoshi_items:
                    self.screen.blit(self.daoshi_item, (daoshi_item[0] - 25, daoshi_item[1] - 25))
                
                self.screen.blit(self.green_dot, (target_x - 15, target_y - 15))
                
                if self.hit_position and time.time() - self.hit_effect_timer < 0.3:
                    self.screen.blit(self.hit_effect, (self.hit_position[0] - 50, self.hit_position[1] - 50))
                
                scoreboard_rect = pygame.Rect(10, 15, 200, 125)
                pygame.draw.rect(self.screen, (115, 100, 100), scoreboard_rect, border_radius=12)
                
                score_text = self.font.render(f"Score: {self.score}", True, (255, 255, 255))
                diff_text = self.font.render(f"Level: {self.difficulty_level}", True, (255, 255, 255))
                combo_text = self.font.render(f"Combo: {self.combo}x", True, (255, 255, 255))
                health_text = self.font.render(f"Health: {self.health}", True, (240, 50, 50))
                
                self.screen.blit(score_text, (20, 20))
                self.screen.blit(diff_text, (20, 50))
                self.screen.blit(combo_text, (20, 80))
                self.screen.blit(health_text, (20, 110))
                
                if time.time() - self.last_spawn_time > self.spawn_interval:
                    if random.random() < self.spawn_rate:
                        self.spawn_zombie()
                        self.last_spawn_time = time.time()
            
            if self.game_over:
                pygame.mixer.music.pause()
                self.draw_game_over()

            for event in pygame.event.get():
                if event.type == QUIT:
                    self.cap.release()
                    pygame.mixer.music.stop()
                    pygame.quit()
                    return
                if event.type == MOUSEBUTTONDOWN and self.game_over:
                    self.reset_game()
            
            pygame.display.flip()
            clock.tick(60)

if __name__ == "__main__":
    try:
        game = ZombieShooter()
        game.run()
    except Exception as e:
        print(f"Error: {e}")