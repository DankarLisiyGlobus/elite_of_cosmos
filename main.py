import arcade
import math
import generation
import random
from pyglet.graphics import Batch


SCREEN_WIDTH, SCREEN_HEIGHT = 800, 600
SCREEN_DIAGONAL = (SCREEN_WIDTH ** 2 + SCREEN_HEIGHT ** 2) ** 0.5

VOID_DRAG = 0.02
VOID_ROTATE_DRAG = 0.8

MAX_FPS = 144


class Body(arcade.Sprite):
    def __init__(self, cx: int, cy: int, name = "Body"):
        super().__init__()
        self.center_x = cx
        self.center_y = cy
        self.texture = arcade.load_texture("assets/Planets/Terran.png")
        self.scale = random.randint(4, 10) / 2
        self.name = name
        self.text_label:arcade.Text = None

class Ship(arcade.Sprite):
    MAX_HEALTH = 1200
    MAX_SPEED = 500
    MAX_ROTATION_SPEED = 50
    KPD_ROTATE = 0.2 #То, на какую долю будет уменьшаться скорость при вращении
    SHOOT_DELAY = 0.2 # Задержка между выстрелами в секундах

    def __init__(self, bullets_list):
        super().__init__()
        self.center_x = 0
        self.center_y = 0
        self.scale = 1.5
        self.ship_name = "1"
        self.textures = []
        for i in range(4):
            self.textures.append(arcade.load_texture(
                f"assets/ship/ship{self.ship_name}_{i}.png"))
        self.texture = self.textures[0]
        self.speed = 0
        self.rotation_speed = 0

        self.offset_x = 0
        self.offset_y = 0

        self.bullets_list: arcade.SpriteList[Bullet] = bullets_list
        #Для задержки стрельбы
        self.shoot_timer = 0
        self.health = self.MAX_HEALTH

    def update(self, delta_time: float):
        self.speed = min(max(self.speed, 0), self.MAX_SPEED) - VOID_DRAG * self.speed * delta_time
        self.rotation_speed = min(max(self.rotation_speed, - self.MAX_ROTATION_SPEED),
                                  self.MAX_ROTATION_SPEED) - VOID_ROTATE_DRAG * self.rotation_speed * delta_time
        #Обновление shoot_timer
        if self.shoot_timer > 0:
            self.shoot_timer -= delta_time
        if self.shoot_timer < 0:
            self.shoot_timer = 0

        self.offset_x = self.speed * math.sin(math.radians(self.angle))
        self.offset_y = self.speed * math.cos(math.radians(self.angle))

        self.change_x = self.offset_x * delta_time
        self.change_y = self.offset_y * delta_time

        self.angle += self.rotation_speed * delta_time

        self.angle %= 360

    def rotate(self, angle: float, delta_time: float):
        self.rotation_speed += angle * delta_time
        self.speed -= self.KPD_ROTATE * delta_time * self.speed

    def shoot(self, damage = 100):
        if self.shoot_timer <= 0:
            cx = self.center_x + math.sin(math.radians(self.angle)) * self.width // 2 + 1
            cy = self.center_y + math.cos(math.radians(self.angle)) * self.width // 2 + 1
            self.bullets_list.append(Bullet(cx, cy, self.angle, damage = damage))
            self.shoot_timer = self.SHOOT_DELAY

    def hit(self, damage: int|float):
        self.health -= damage
        if self.health < 0:
            self.health = 0
        self.cur_texture_index = 3 - round(self.health // (self.MAX_HEALTH // 4))
        self.texture = self.textures[self.cur_texture_index]

class Bullet(arcade.Sprite):
    MAX_SPEED = 10000
    LIFETIME = 0.4 #Время жизни пули

    def __init__(self, x : int|float, y : int|float, angle : int|float, damage = 100):
        super().__init__()
        self.center_x = x
        self.center_y = y
        self.scale = 0.5
        self.texture = arcade.load_texture(":resources:images/space_shooter/laserBlue01.png").rotate_90()
        
        self.speed = 1000

        self.offset_x = 0
        self.offset_y = 0
        self.angle = angle
        self.damage = damage
        self.timer = 0

    def update(self, delta_time: float):
        self.timer += delta_time
        if self.timer >= self.LIFETIME:
            self.remove_from_sprite_lists()
        else:
            self.speed = min(max(self.speed, 0), self.MAX_SPEED) - VOID_DRAG * self.speed * delta_time

            self.offset_x = self.speed * math.sin(math.radians(self.angle))
            self.offset_y = self.speed * math.cos(math.radians(self.angle))

            self.center_x += self.offset_x * delta_time
            self.center_y += self.offset_y * delta_time

class Enemy(Ship):
    def __init__(self, x : int|float, y : int|float, angle : int|float, bullets_list):
        super().__init__(bullets_list)
        self.center_x = x
        self.center_y = y
        self.angle = angle

    def update(self, delta_time:float):
        super().update(delta_time)
        self.shoot()


class Game(arcade.Window):
    ROTATION_A = 50 #Ускорение скорости вращения корабля (градусов в секунду)
    A = 50 #Ускорение корабля(пикселей в секунду)
    SACLE_MOVE_BG = 0.1 # Для эксперементальной функции движения фона

    def __init__(self, width, height, title, bg=None):
        super().__init__(width, height, title, draw_rate=1/MAX_FPS, update_rate=1/MAX_FPS)
        self.bg = bg
        self.bg_filename = f"assets/background/bg{self.bg}.jpg"
        self.SPRITAL_HASH = True
        self.camera = arcade.Camera2D()
        arcade.enable_timings()

    def setup(self):
        self.bullets_list: arcade.SpriteList[Bullet] = arcade.SpriteList(use_spatial_hash=True)
        self.bodies_list: arcade.SpriteList[Body] = arcade.SpriteList(use_spatial_hash=True)
        self.ships_list: arcade.SpriteList[Ship] = arcade.SpriteList(use_spatial_hash=True)
        self.player = Ship(self.bullets_list)
        self.ships_list.append(self.player)

        self.text_batch = Batch()

        self.load_world()

        self.physics_engine = arcade.PhysicsEngineSimple(
            self.player,
            self.bodies_list
        )
        
        #Буффер клавиш, которые зажаты в данный момент
        self.keys = set()

        self.is_debug = True
        self.info_text = arcade.Text(
            "", 10, SCREEN_HEIGHT - 20,
            arcade.color.WHITE, 14,
            anchor_x="left", anchor_y="top",
            multiline=True,
            width=400,
        )

        #Для отрисовки фона
        self.background_texture = arcade.load_texture(self.bg_filename)
        self.background_cx = self.width // 2
        self.background_cy = self.height // 2

    def on_draw(self):
        self.clear()
        #Отрисока заднего фона с поворотом
        #как у игрока для ощущения простраства
        arcade.draw_texture_rect(self.background_texture, arcade.XYWH(self.background_cx, self.background_cy, self.background_texture.width, self.background_texture.height), angle = -self.player.angle)

        #Отрисовка мира
        with self.camera.activate():
            self.bodies_list.draw()
            self.bullets_list.draw()
            self.ships_list.draw()

        #Отрисовка названий космических тел
        for body in arcade.get_sprites_in_rect(arcade.XYWH(self.player.center_x, self.player.center_y, SCREEN_DIAGONAL, SCREEN_DIAGONAL), self.bodies_list):
            screen_pos = self.camera.project(
                    (body.center_x, body.center_y)
            )
            body.text_label.x = screen_pos[0]
            body.text_label.y = screen_pos[1] + body.height // 2 + 10

        self.text_batch.draw()

        self.info_text.draw()

    def on_update(self, delta_time: float):
        #Обновление позиции и угла поворота камеры
        self.camera.position = (self.player.center_x, self.player.center_y)
        self.camera.angle = self.player.angle

        #Управление кораблем
        if arcade.key.A in self.keys or arcade.key.LEFT in self.keys:
            self.player.rotate(-self.ROTATION_A, delta_time)

        if arcade.key.D in self.keys or arcade.key.RIGHT in self.keys:
            self.player.rotate(self.ROTATION_A, delta_time)

        if arcade.key.W in self.keys or arcade.key.UP in self.keys:
            self.player.speed += self.A * delta_time

        if arcade.key.S in self.keys or arcade.key.DOWN in self.keys:
            self.player.speed -= self.A * delta_time

        if arcade.key.SPACE in self.keys:
            self.player.shoot()
        
        #self.background_cx += self.player.offset_x * self.SACLE_MOVE_BG * delta_time
        #self.background_cy -= self.player.offset_y * self.SACLE_MOVE_BG * delta_time

        #Обновление кораблей
        for ship in self.ships_list:
            ship.update(delta_time)
        for bullet in self.bullets_list:
            bullet.update(delta_time)

        self.physics_engine.update()
        #Вывод дебаг - информации
        if self.is_debug:
            self.info_text.text = f"""player_pos({round(self.player.center_x, 2)}, {round(self.player.center_y, 2)})
player_speed({round(self.player.speed, 2)})
player_rotation({round(self.player.rotation_speed, 2)})
player_angle({round(self.player.angle, 2)})
player_health({self.player.health:5.1f})
FPS({arcade.get_fps():5.1f})
            """

    #---Обновление буффера keys---
    def on_key_press(self, key, modifiers):
        self.keys.add(key)

    def on_key_release(self, key, modifiers):
        if key in self.keys:
            self.keys.remove(key)
    #---Обновление буффера keys---

    #В будущем будет загрузка мира
    def load_world(self, seed = 0, planets = 10, world_size = 500):
        #Создание космических тел(будет заменено на загрузку мира)
        for i in range(3):
            cx = random.randint(-500, 500)
            cy = random.randint(-500, 500)
            name=random.choice(generation.ASTEROID_NAMES)
            body = Body(cx ,cy ,name=name)
            body.text_label = arcade.Text(name, 0, 0, font_size=16, font_name="Consolas", anchor_x="center", anchor_y="center", batch=self.text_batch)

            self.bodies_list.append(body)
            
        for i in range(3):
            self.ships_list.append(
                Enemy(random.randint(-500, 500), random.randint(-500, 500), random.randint(0, 360), self.bullets_list))


def setup_game(width=SCREEN_WIDTH, height=SCREEN_HEIGHT, title="Elite of Cosmos", bg=0):
    game = Game(width, height, title, bg)
    game.setup()
    return game

def main():
    setup_game()
    arcade.run()


if __name__ == "__main__":
    main()
