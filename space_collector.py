import pygame
import random
import sys
import os

# Inisialisasi Pygame
pygame.init()

# Konstanta layar
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Warna (untuk fallback jika gambar tidak ada)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
GRAY = (128, 128, 128)
BROWN = (139, 69, 19)

# Kelas untuk memuat gambar dengan fallback
class ImageLoader:
    @staticmethod
    def load_image(path, default_surface, size=None):
        """Memuat gambar dari path, jika gagal mengembalikan default_surface"""
        if os.path.exists(path):
            try:
                img = pygame.image.load(path).convert_alpha()
                if size:
                    img = pygame.transform.scale(img, size)
                print(f"✅ Berhasil load: {path}")
                return img
            except Exception as e:
                print(f"⚠️ Gagal load {path}: {e}")
        else:
            print(f"❌ File tidak ditemukan: {path}")
        return default_surface

# Kelas dasar GameObject
class GameObject:
    def __init__(self, x, y, image, width, height):
        self.image = image
        self.rect = self.image.get_rect(topleft=(x, y))
        self.rect.width = width
        self.rect.height = height

    def draw(self, screen):
        screen.blit(self.image, self.rect.topleft)

    def update(self):
        pass

# Kelas Player (pesawat luar angkasa)
class Player(GameObject):
    def __init__(self, x, y, image, speed=6):
        super().__init__(x, y, image, 50, 40)
        self.speed = speed

    def move_left(self):
        self.rect.x -= self.speed
        if self.rect.left < 0:
            self.rect.left = 0

    def move_right(self):
        self.rect.x += self.speed
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH

# Kelas FallingObject (benda jatuh)
class FallingObject(GameObject):
    def __init__(self, x, y, image, width, height, fall_speed):
        super().__init__(x, y, image, width, height)
        self.fall_speed = fall_speed

    def update(self):
        self.rect.y += self.fall_speed

# Kelas Item (serpihan, koin, peti) - bisa diambil
class Item(FallingObject):
    def __init__(self, x, y, image, width, height, fall_speed, points):
        super().__init__(x, y, image, width, height, fall_speed)
        self.points = points

# Kelas Debris (serpihan kapal)
class Debris(Item):
    def __init__(self, x, y, image):
        super().__init__(x, y, image, 20, 20, 3, 10)

# Kelas Coin (koin)
class Coin(Item):
    def __init__(self, x, y, image):
        super().__init__(x, y, image, 18, 18, 3, 15)

# Kelas Chest (peti)
class Chest(Item):
    def __init__(self, x, y, image):
        super().__init__(x, y, image, 24, 24, 3, 25)

# Kelas Asteroid (halangan) - DIPERBAIKI
class Asteroid(FallingObject):
    def __init__(self, x, y, image):
        # Hanya 7 argumen: x, y, image, width, height, fall_speed
        super().__init__(x, y, image, 25, 25, 5)  # ✅ Tidak ada None di akhir
        self.damage = 1

# Kelas Background (latar bergerak)
class Background:
    def __init__(self, image):
        self.image = image
        self.rect = self.image.get_rect()
        self.x1 = 0
        self.x2 = self.rect.width
        self.speed = 1

    def update(self):
        self.x1 -= self.speed
        self.x2 -= self.speed
        if self.x1 <= -self.rect.width:
            self.x1 = self.rect.width
        if self.x2 <= -self.rect.width:
            self.x2 = self.rect.width

    def draw(self, screen):
        screen.blit(self.image, (self.x1, 0))
        screen.blit(self.image, (self.x2, 0))

# Kelas Game utama
class SpaceCollectorGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Space Collector - Advanced")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)

        # Muat semua gambar
        self.load_images()

        # Buat background
        self.background = Background(self.bg_image)

        # Buat player
        self.player = Player(SCREEN_WIDTH//2 - 25, SCREEN_HEIGHT - 60, self.player_img, 6)

        # Kumpulan objek
        self.items = []
        self.asteroids = []

        self.score = 0
        self.lives = 3
        self.running = True
        self.spawn_timer = 0

    def load_images(self):
        # Buat surface default (fallback)
        default_player = pygame.Surface((50, 40))
        default_player.fill(GREEN)
        default_item = pygame.Surface((20, 20))
        default_item.fill(YELLOW)
        default_asteroid = pygame.Surface((25, 25))
        default_asteroid.fill(RED)
        default_bg = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        default_bg.fill(BLACK)
        for _ in range(100):
            pygame.draw.circle(default_bg, WHITE, (random.randint(0, SCREEN_WIDTH), random.randint(0, SCREEN_HEIGHT)), 1)

        # Debug: cek file yang ada
        print("\n=== CEK FILE GAMBAR ===")
        print(f"Folder saat ini: {os.getcwd()}")
        files = os.listdir('.')
        print(f"Semua file di folder: {files}\n")

        # Load gambar
        self.player_img = ImageLoader.load_image("player_ship.png", default_player, (50, 40))
        self.debris_img = ImageLoader.load_image("debris.png", default_item, (20, 20))
        self.coin_img = ImageLoader.load_image("coin.png", default_item, (18, 18))
        self.chest_img = ImageLoader.load_image("chest.png", default_item, (24, 24))
        self.asteroid_img = ImageLoader.load_image("asteroid.png", default_asteroid, (25, 25))
        self.bg_image = ImageLoader.load_image("space_bg.png", default_bg, (SCREEN_WIDTH, SCREEN_HEIGHT))
        print("=== SELESAI CEK ===\n")

    def spawn_object(self):
        x = random.randint(30, SCREEN_WIDTH - 30)
        if random.randint(1, 100) <= 60:
            choice = random.randint(1, 3)
            if choice == 1:
                item = Debris(x, -20, self.debris_img)
            elif choice == 2:
                item = Coin(x, -20, self.coin_img)
            else:
                item = Chest(x, -20, self.chest_img)
            self.items.append(item)
        else:
            asteroid = Asteroid(x, -20, self.asteroid_img)
            self.asteroids.append(asteroid)

    def handle_collisions(self):
        for item in self.items[:]:
            if self.player.rect.colliderect(item.rect):
                self.score += item.points
                self.items.remove(item)

        for asteroid in self.asteroids[:]:
            if self.player.rect.colliderect(asteroid.rect):
                self.lives -= asteroid.damage
                self.asteroids.remove(asteroid)
                if self.lives <= 0:
                    self.running = False

    def update_objects(self):
        for item in self.items[:]:
            item.update()
            if item.rect.top > SCREEN_HEIGHT:
                self.items.remove(item)

        for asteroid in self.asteroids[:]:
            asteroid.update()
            if asteroid.rect.top > SCREEN_HEIGHT:
                self.asteroids.remove(asteroid)

    def draw(self):
        self.background.update()
        self.background.draw(self.screen)
        self.player.draw(self.screen)
        for item in self.items:
            item.draw(self.screen)
        for asteroid in self.asteroids:
            asteroid.draw(self.screen)

        score_text = self.font.render(f"Score: {self.score}", True, WHITE)
        lives_text = self.font.render(f"Lives: {self.lives}", True, WHITE)
        self.screen.blit(score_text, (10, 10))
        self.screen.blit(lives_text, (10, 50))

        if not self.running:
            game_over_text = self.font.render("GAME OVER", True, RED)
            restart_text = self.small_font.render("Press R to restart or Q to quit", True, WHITE)
            self.screen.blit(game_over_text, (SCREEN_WIDTH//2 - 80, SCREEN_HEIGHT//2 - 30))
            self.screen.blit(restart_text, (SCREEN_WIDTH//2 - 150, SCREEN_HEIGHT//2 + 10))

        pygame.display.flip()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    return False
                if not self.running and event.key == pygame.K_r:
                    self.reset_game()
        if self.running:
            keys = pygame.key.get_pressed()
            if keys[pygame.K_LEFT]:
                self.player.move_left()
            if keys[pygame.K_RIGHT]:
                self.player.move_right()
        return True

    def reset_game(self):
        self.player = Player(SCREEN_WIDTH//2 - 25, SCREEN_HEIGHT - 60, self.player_img, 6)
        self.items.clear()
        self.asteroids.clear()
        self.score = 0
        self.lives = 3
        self.running = True
        self.spawn_timer = 0

    def run(self):
        while True:
            self.clock.tick(FPS)
            if not self.handle_events():
                break

            if self.running:
                self.spawn_timer += 1
                if self.spawn_timer >= 25:
                    self.spawn_object()
                    self.spawn_timer = 0
                self.update_objects()
                self.handle_collisions()

            self.draw()

        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = SpaceCollectorGame()
    game.run()