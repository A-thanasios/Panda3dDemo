from direct.showbase.ShowBase import ShowBase
from direct.task import Task
from panda3d.core import CardMaker, ClockObject, PNMImage, Point3, Texture, Vec3


class MyApp(ShowBase):
    def __init__(self):
        ShowBase.__init__(self)

        self.disableMouse()
        self.setBackgroundColor(0.05, 0.05, 0.07)


        self.camera.setPos(0, 0, 2.5)

        self.key_map = {
            "forward": False,
            "backward": False,
            "turn_left": False,
            "turn_right": False,
        }

        self.accept("w", self.set_key, ["forward", True])
        self.accept("w-up", self.set_key, ["forward", False])
        self.accept("s", self.set_key, ["backward", True])
        self.accept("s-up", self.set_key, ["backward", False])
        self.accept("a", self.set_key, ["turn_left", True])
        self.accept("a-up", self.set_key, ["turn_left", False])
        self.accept("d", self.set_key, ["turn_right", True])
        self.accept("d-up", self.set_key, ["turn_right", False])

        self.room = self.render.attachNewNode("room")
        self.build_room()

        self.taskMgr.add(self.move_camera_task, "move_camera_task")

    def set_key(self, key, value):
        self.key_map[key] = value

    def build_room(self):
        wall_color = (0.1, 0.65, 0.1, 1)
        room_size = 12
        wall_height = 4

        floor = CardMaker("floor")
        floor.setFrame(-room_size, room_size, -room_size, room_size)
        floor_node = self.room.attachNewNode(floor.generate())
        floor_node.setP(-90)
        floor_node.setPos(0, 0, 5)
        floor_node.setColor(0.18, 0.18, 0.2, 1)
        floor_node.setTwoSided(True)

        wall_specs = [
            ("north_wall", Point3(0, room_size, wall_height / 2), 180),
            ("south_wall", Point3(0, -room_size, wall_height / 2), 0),
            ("east_wall", Point3(room_size, 0, wall_height / 2), -90),
            ("west_wall", Point3(-room_size, 0, wall_height / 2), 90),
        ]

        for name, position, heading in wall_specs:
            maker = CardMaker(name)
            maker.setFrame(-room_size, room_size, 0, wall_height)
            wall = self.room.attachNewNode(maker.generate())
            wall.setPos(position)
            wall.setH(heading)
            wall.setColor(*wall_color)
            wall.setTwoSided(True)

        self.add_bar_plot_to_wall(room_size)

    def add_bar_plot_to_wall(self, room_size):
        chart = CardMaker("bar_plot")
        chart.setFrame(-2.8, 2.8, 0.6, 3.0)
        chart_node = self.room.attachNewNode(chart.generate())
        chart_node.setPos(0, room_size - 0.03, 0)
        chart_node.setH(180)
        chart_node.setTexture(self.make_bar_plot_texture())
        chart_node.setTwoSided(True)

    def make_bar_plot_texture(self):
        width = 640
        height = 360
        image = PNMImage(width, height, 4)

        # Soft chart background.
        image.fill(0.96, 0.97, 0.99)
        image.alphaFill(1.0)

        # Axes.
        for x in range(60, width - 40):
            image.setXelA(x, 48, 0.2, 0.24, 0.3, 1.0)
        for y in range(48, height - 40):
            image.setXelA(60, y, 0.2, 0.24, 0.3, 1.0)

        bar_heights = [70, 120, 165, 95, 210]
        bar_colors = [
            (0.18, 0.45, 0.95),
            (0.0, 0.68, 0.43),
            (0.95, 0.48, 0.14),
            (0.73, 0.36, 0.92),
            (0.9, 0.16, 0.26),
        ]

        bar_width = 80
        gap = 28
        start_x = 95
        baseline = 52

        for index, value in enumerate(bar_heights):
            left = start_x + index * (bar_width + gap)
            right = left + bar_width
            top = baseline + value
            r, g, b = bar_colors[index]

            for x in range(left, right):
                for y in range(baseline, top):
                    image.setXelA(x, y, r, g, b, 1.0)

        texture = Texture("bar_plot_texture")
        texture.load(image)
        return texture

    def move_camera_task(self, task):
        delta_time = ClockObject.getGlobalClock().getDt()
        move_speed = 8.0
        turn_speed = 90.0

        if self.key_map["turn_left"]:
            self.camera.setH(self.camera.getH() + turn_speed * delta_time)
        if self.key_map["turn_right"]:
            self.camera.setH(self.camera.getH() - turn_speed * delta_time)

        move_vector = Vec3(0, 0, 0)
        if self.key_map["forward"]:
            move_vector.y += 1
        if self.key_map["backward"]:
            move_vector.y -= 1

        if move_vector.lengthSquared() > 0:
            move_vector.normalize()
            move_vector *= move_speed * delta_time
            move_vector = self.camera.getQuat(self.render).xform(move_vector)
            self.camera.setPos(self.camera.getPos() + move_vector)

        return Task.cont


app = MyApp()
app.run()