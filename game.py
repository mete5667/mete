import pygame
import random
import math

WIDTH, HEIGHT = 800, 600
PLAYER_SPEED = 4
ZOMBIE_SPEED = 1

pygame.init()
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
CLOCK = pygame.time.Clock()
pygame.display.set_caption("Zombie Shooter")
FONT = pygame.font.SysFont(None, 24)

# Weapon definitions
WEAPONS = {
    "shotgun": {
        "ammo": 20,
        "max_ammo": 100,
        "fire_delay": 500,
        "damage": 4,
        "pellets": 5,
        "spread": 15,
    },
    "pistol": {
        "ammo": 40,
        "max_ammo": 120,
        "fire_delay": 250,
        "damage": 1,
        "pellets": 1,
        "spread": 0,
    },
}

class Player(pygame.sprite.Sprite):
    def __init__(self, pos):
        super().__init__()
        self.image = pygame.Surface((40, 40))
        self.image.fill((50, 100, 200))
        self.rect = self.image.get_rect(center=pos)
        self.weapon = "shotgun"
        self.money = 0
        self.last_shot = 0

    def update(self, keys):
        dx = (keys[pygame.K_d] - keys[pygame.K_a]) * PLAYER_SPEED
        dy = (keys[pygame.K_s] - keys[pygame.K_w]) * PLAYER_SPEED
        self.rect.x += dx
        self.rect.y += dy
        self.rect.clamp_ip(SCREEN.get_rect())

    def switch_weapon(self):
        self.weapon = "pistol" if self.weapon == "shotgun" else "shotgun"

    def fire(self, target, bullets):
        weapon = WEAPONS[self.weapon]
        if weapon["ammo"] <= 0:
            return
        now = pygame.time.get_ticks()
        if now - self.last_shot < weapon["fire_delay"]:
            return
        self.last_shot = now
        weapon["ammo"] -= 1
        ox, oy = self.rect.center
        tx, ty = target
        angle = math.atan2(ty - oy, tx - ox)
        for _ in range(weapon["pellets"]):
            spread = random.uniform(-weapon["spread"], weapon["spread"])
            ang = angle + math.radians(spread)
            vx = math.cos(ang) * 10
            vy = math.sin(ang) * 10
            bullet = Bullet((ox, oy), (vx, vy), weapon["damage"])
            bullets.add(bullet)

class Bullet(pygame.sprite.Sprite):
    def __init__(self, pos, velocity, damage):
        super().__init__()
        self.image = pygame.Surface((6, 6))
        self.image.fill((250, 250, 0))
        self.rect = self.image.get_rect(center=pos)
        self.velocity = velocity
        self.damage = damage

    def update(self):
        self.rect.x += self.velocity[0]
        self.rect.y += self.velocity[1]
        if not SCREEN.get_rect().collidepoint(self.rect.center):
            self.kill()

class Zombie(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((30, 30))
        self.image.fill((0, 150, 0))
        side = random.choice([
            (random.randrange(WIDTH), random.choice([-20, HEIGHT + 20])),
            (random.choice([-20, WIDTH + 20]), random.randrange(HEIGHT)),
        ])
        self.rect = self.image.get_rect(center=side)
        self.health = 5

    def update(self, player):
        dx = player.rect.centerx - self.rect.centerx
        dy = player.rect.centery - self.rect.centery
        dist = math.hypot(dx, dy)
        if dist:
            self.rect.x += ZOMBIE_SPEED * dx / dist
            self.rect.y += ZOMBIE_SPEED * dy / dist

class AmmoBox(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.amount = random.randint(4, 25)
        self.image = pygame.Surface((20, 20))
        self.image.fill((200, 200, 50))
        self.rect = self.image.get_rect(center=(random.randrange(WIDTH), random.randrange(HEIGHT)))

class Money(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.value = random.randint(1, 5)
        self.image = pygame.Surface((15, 15))
        self.image.fill((255, 215, 0))
        self.rect = self.image.get_rect(center=(random.randrange(WIDTH), random.randrange(HEIGHT)))

class Shop(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface((60, 60))
        self.image.fill((150, 75, 0))
        self.rect = self.image.get_rect(center=(random.randrange(100, WIDTH - 100), random.randrange(100, HEIGHT - 100)))
        self.timer = pygame.time.get_ticks()

    def expired(self):
        return pygame.time.get_ticks() - self.timer > 10000


def draw_status(player):
    weapon = WEAPONS[player.weapon]
    text = f"Weapon: {player.weapon} Ammo: {weapon['ammo']} | Money: {player.money}"
    img = FONT.render(text, True, (255, 255, 255))
    SCREEN.blit(img, (10, 10))


def main():
    player = Player((WIDTH // 2, HEIGHT // 2))
    bullets = pygame.sprite.Group()
    zombies = pygame.sprite.Group()
    items = pygame.sprite.Group()
    shops = pygame.sprite.Group()

    all_sprites = pygame.sprite.Group(player)

    zombie_event = pygame.USEREVENT + 1
    item_event = pygame.USEREVENT + 2
    shop_event = pygame.USEREVENT + 3
    pygame.time.set_timer(zombie_event, 1500)
    pygame.time.set_timer(item_event, 3000)
    pygame.time.set_timer(shop_event, 8000)

    running = True
    while running:
        keys = pygame.key.get_pressed()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                player.fire(pygame.mouse.get_pos(), bullets)
            if event.type == zombie_event:
                z = Zombie()
                zombies.add(z)
                all_sprites.add(z)
            if event.type == item_event:
                if random.random() < 0.5:
                    box = AmmoBox()
                    items.add(box)
                    all_sprites.add(box)
                else:
                    money = Money()
                    items.add(money)
                    all_sprites.add(money)
            if event.type == shop_event:
                shop = Shop()
                shops.add(shop)
                all_sprites.add(shop)

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_f:
                    player.switch_weapon()
                if event.key == pygame.K_e:
                    # pickup items
                    for itm in list(items):
                        if player.rect.colliderect(itm.rect):
                            if isinstance(itm, AmmoBox):
                                WEAPONS[player.weapon]["ammo"] = min(
                                    WEAPONS[player.weapon]["ammo"] + itm.amount,
                                    WEAPONS[player.weapon]["max_ammo"],
                                )
                            elif isinstance(itm, Money):
                                player.money += itm.value
                            items.remove(itm)
                            all_sprites.remove(itm)
                    # interact with shops
                    for shop in list(shops):
                        if player.rect.colliderect(shop.rect):
                            price = 5
                            if player.money >= price:
                                player.money -= price
                                WEAPONS[player.weapon]["ammo"] = min(
                                    WEAPONS[player.weapon]["ammo"] + 10,
                                    WEAPONS[player.weapon]["max_ammo"],
                                )

        player.update(keys)
        bullets.update()
        zombies.update(player)

        # bullet-zombie collisions
        for bullet in bullets:
            hit = pygame.sprite.spritecollideany(bullet, zombies)
            if hit:
                hit.health -= bullet.damage
                bullet.kill()
                if hit.health <= 0:
                    hit.kill()

        for shop in list(shops):
            if shop.expired():
                shop.kill()

        SCREEN.fill((30, 30, 30))
        all_sprites.draw(SCREEN)
        bullets.draw(SCREEN)
        draw_status(player)
        pygame.display.flip()
        CLOCK.tick(60)

    pygame.quit()

if __name__ == "__main__":
    main()
