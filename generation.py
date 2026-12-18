import random


ASTEROID_NAMES = [
    "Аврора", "Аэлита", "Альциона", "Амальтея", "Андромеда",
    "Антарес", "Аполлон", "Арабелла", "Ариадна", "Аркадия",
    "Астрея", "Атлантида", "Аэро", "Беллона", "Береника",
    "Вега", "Венера", "Веста", "Виктория", "Вирджиния",
    "Галатея", "Гармония", "Геба", "Гелиос", "Гемма",
    "Гесперия", "Гиацинт", "Гидра", "Гиперион", "Глория",
    "Даная", "Дельта", "Диана", "Диона", "Дорида",
    "Европа", "Елена", "Зефир", "Злата", "Изида",
    "Икарус", "Илион", "Ио", "Ирида", "Исида",
    "Каллиопа", "Кассандра", "Кассиопея", "Кирка", "Клеопатра",
    "Клио", "Кора", "Корона", "Кристалл", "Лада",
    "Латона", "Лев", "Леда", "Лидия", "Лилия",
    "Лира", "Люцифер", "Магна", "Майя", "Маргарита",
    "Медея", "Мельпомена", "Меропа", "Метида", "Минерва",
    "Мира", "Мнемозина", "Небула", "Нефела", "Нимфа",
    "Ниобея", "Нова", "Океан", "Олимпия", "Орион",
    "Паллада", "Пандора", "Парфенопа", "Пегас", "Пенелопа",
    "Персефона", "Пифия", "Плеяда", "Полигимния", "Прозерпина",
    "Психея", "Рея", "Роза", "Рубин", "Сапфо",
    "Селена", "Семирамида", "Сирена", "Стелла", "Талия",
]

"""
        for i in range(planets):
            cx = random.randint(-world_size, world_size)
            cy = random.randint(-world_size, world_size)
            name=random.choice(generation.ASTEROID_NAMES)
            body = Body(cx ,cy ,name=name)
            body.text_label = arcade.Text(name, 0, 0, font_size=16, font_name="Consolas", anchor_x="center", anchor_y="center", batch=self.text_batch)

            self.bodies_list.append(body)
"""

planets_types = ["peace", "enemy", "carlic-lifeless", "lifeless"]

def circles_collide(x1, y1, r1, x2, y2, r2):
    dx = x2 - x1
    dy = y2 - y1
    return dx * dx + dy * dy <= (r1 + r2) ** 2

def generate_world(seed = 0, bodies = 10, world_size = 2000):
    world = [[0, 0, 100, "void", -1, "Точка спавна"]] # добавлена точка спавна игрока, чтобы игрок не появлялся в планете или на ней
    i = 0
    while len(world) - 1 < bodies or i < bodies * 2: # len(world) -1 для того, чтобы не учитывался круг вокруг точки спавна игрока
        i += 10
        random.seed(seed + i)
        cx = random.randint(-world_size, world_size)
        random.seed(seed + i + 1)
        cy = random.randint(-world_size, world_size)
        planet_type = random.choice(planets_types)
        if planet_type == "lifeless":
            radius = random.randint(200, 512)
        if planet_type == "carlic-lifeless":
            radius = random.randint(60, 200)
        if planet_type == "enemy":
            radius = random.randint(200, 450)
        if planet_type == "peace":
            radius = random.randint(200, 400)

        flag = False
        for planet in world: # чтобы планеты не касались и не были слишком близко
            if circles_collide(cx, cy, radius, planet[0], planet[1], planet[2] + 50):
                flag = True
        if flag:
            continue

        world.append([cx, cy, radius, planet_type, seed + i, random.choice(ASTEROID_NAMES)])
    world.pop(0)
    random.seed()
    return world
        

