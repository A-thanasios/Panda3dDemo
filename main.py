import math
from direct.gui.DirectGui import DirectButton, DirectFrame, DirectLabel
from direct.showbase.ShowBase import ShowBase
from direct.task import Task
from panda3d.core import CardMaker, ClockObject, Point3, Texture, Vec3, WindowProperties, TextureAttrib, GeomNode
from panda3d.core import Geom, GeomVertexData, GeomVertexFormat, GeomTriangles, GeomVertexWriter


class Ball:
    """Represents a projectile ball"""
    def __init__(self, pos, direction, speed=30.0):
        self.pos = Point3(pos)
        self.direction = direction.normalized()
        self.speed = speed
        self.lifetime = 5.0
        self.elapsed_time = 0.0
        self.node = None
        self.is_active = False

    def update(self, delta_time):
        """Update ball position and lifetime"""
        self.elapsed_time += delta_time
        if self.elapsed_time >= self.lifetime:
            return False  # Ball should be deactivated
        
        # Move ball forward in its direction
        self.pos += self.direction * self.speed * delta_time
        
        if self.node:
            self.node.setPos(self.pos)
        
        return True

    def activate(self, pos, direction):
        """Activate ball with new position and direction"""
        self.pos = Point3(pos)
        self.direction = direction.normalized()
        self.elapsed_time = 0.0
        self.is_active = True

    def deactivate(self):
        """Deactivate ball"""
        self.is_active = False
        if self.node:
            self.node.hide()


class BallPool:
    """Manages a pool of reusable balls"""
    def __init__(self, render, pool_size=20):
        self.render = render
        self.pool_size = pool_size
        self.balls = []
        self.active_balls = []
        
        # Create pool of balls
        for i in range(pool_size):
            ball = Ball(Point3(0, 0, 0), Vec3(0, 1, 0))
            
            # Create visual representation (3D sphere)
            ball_node = render.attachNewNode(self._create_sphere(0.15))
            ball_node.setColor(1.0, 0.2, 0.2, 1.0)
            ball.node = ball_node
            ball_node.hide()
            
            self.balls.append(ball)

    def _create_sphere(self, radius, segments=16):
        """Create a 3D sphere geometry"""
        vformat = GeomVertexFormat.getV3()
        vdata = GeomVertexData("sphere", vformat, Geom.UHStatic)
        vertex = GeomVertexWriter(vdata, "vertex")
        
        # Create sphere vertices
        for i in range(segments + 1):
            lat = (i / segments) * math.pi
            for j in range(segments + 1):
                lon = (j / segments) * 2 * math.pi
                x = radius * math.sin(lat) * math.cos(lon)
                y = radius * math.sin(lat) * math.sin(lon)
                z = radius * math.cos(lat)
                vertex.addData3f(x, y, z)
        
        # Create sphere faces
        geom = Geom(vdata)
        faces = GeomTriangles(Geom.UHStatic)
        
        for i in range(segments):
            for j in range(segments):
                v1 = i * (segments + 1) + j
                v2 = v1 + 1
                v3 = v1 + (segments + 1)
                v4 = v3 + 1
                
                faces.addVertices(v1, v2, v3)
                faces.addVertices(v2, v4, v3)
        
        geom.addPrimitive(faces)
        geom_node = GeomNode("sphere")
        geom_node.addGeom(geom)
        return geom_node

    def fire(self, pos, direction):
        """Fire a ball from the pool"""
        # Find an inactive ball
        for ball in self.balls:
            if not ball.is_active:
                ball.activate(pos, direction)
                self.active_balls.append(ball)
                ball.node.show()
                return True
        return False

    def update(self, delta_time):
        """Update all active balls"""
        dead_balls = []
        
        for ball in self.active_balls:
            if not ball.update(delta_time):
                dead_balls.append(ball)
        
        # Deactivate dead balls
        for ball in dead_balls:
            ball.deactivate()
            self.active_balls.remove(ball)


class Gun:
    """Represents the gun attached to the camera"""
    def __init__(self, camera, render):
        self.camera = camera
        self.render = render
        self.gun_node = camera.attachNewNode("gun")
        
        # Position gun in front of camera (lower right area) - moved further right
        self.gun_node.setPos(0.6, 0.8, -0.3)
        
        # Create gun barrel (long thin cylinder)
        barrel = self._create_cylinder(0.08, 0.6)
        barrel_node = self.gun_node.attachNewNode(barrel)
        barrel_node.setColor(0.3, 0.3, 0.3, 1.0)
        barrel_node.setPos(0, 0.5, 0)
        
        # Store barrel tip position for firing (from barrel end)
        self.barrel_tip_offset = Vec3(0, 0.8, 0)  # End of barrel relative to gun_node
        
        # Create gun receiver (main body)
        receiver = self._create_box(0.15, 0.25, 0.12)
        receiver_node = self.gun_node.attachNewNode(receiver)
        receiver_node.setColor(0.2, 0.2, 0.2, 1.0)
        receiver_node.setPos(0, 0.15, 0)
        
        # Create gun grip
        grip = self._create_box(0.1, 0.3, 0.08)
        grip_node = self.gun_node.attachNewNode(grip)
        grip_node.setColor(0.4, 0.2, 0.1, 1.0)
        grip_node.setPos(-0.08, -0.05, 0)

    def _create_cylinder(self, radius, height):
        """Create a cylinder geometry"""
        vformat = GeomVertexFormat.getV3()
        vdata = GeomVertexData("cylinder", vformat, Geom.UHStatic)
        vertex = GeomVertexWriter(vdata, "vertex")
        
        segments = 12
        half_height = height / 2
        
        # Add top and bottom center vertices
        vertex.addData3f(0, half_height, 0)  # top center
        vertex.addData3f(0, -half_height, 0)  # bottom center
        
        # Add rim vertices
        for i in range(segments):
            angle = (i / segments) * 2 * math.pi
            x = radius * math.cos(angle)
            z = radius * math.sin(angle)
            vertex.addData3f(x, half_height, z)
            vertex.addData3f(x, -half_height, z)
        
        geom = Geom(vdata)
        faces = GeomTriangles(Geom.UHStatic)
        
        # Top and bottom caps
        for i in range(segments):
            next_i = (i + 1) % segments
            # Top
            faces.addVertices(0, 2 + i * 2, 2 + next_i * 2)
            # Bottom
            faces.addVertices(1, 3 + next_i * 2, 3 + i * 2)
        
        # Side faces
        for i in range(segments):
            next_i = (i + 1) % segments
            v1 = 2 + i * 2
            v2 = v1 + 1
            v3 = 2 + next_i * 2
            v4 = v3 + 1
            faces.addVertices(v1, v3, v2)
            faces.addVertices(v3, v4, v2)
        
        geom.addPrimitive(faces)
        geom_node = GeomNode("cylinder")
        geom_node.addGeom(geom)
        return geom_node

    def _create_box(self, width, height, depth):
        """Create a box geometry"""
        vformat = GeomVertexFormat.getV3()
        vdata = GeomVertexData("box", vformat, Geom.UHStatic)
        vertex = GeomVertexWriter(vdata, "vertex")
        
        hw, hh, hd = width / 2, height / 2, depth / 2
        
        # Define vertices for a box
        vertices = [
            (-hw, -hh, -hd), (hw, -hh, -hd), (hw, hh, -hd), (-hw, hh, -hd),  # front
            (-hw, -hh, hd), (hw, -hh, hd), (hw, hh, hd), (-hw, hh, hd),      # back
        ]
        
        for v in vertices:
            vertex.addData3f(v)
        
        geom = Geom(vdata)
        faces = GeomTriangles(Geom.UHStatic)
        
        # Define triangles for each face
        # Front, Back, Left, Right, Top, Bottom
        faces.addVertices(0, 1, 2)
        faces.addVertices(0, 2, 3)
        faces.addVertices(5, 4, 7)
        faces.addVertices(5, 7, 6)
        faces.addVertices(4, 0, 3)
        faces.addVertices(4, 3, 7)
        faces.addVertices(1, 5, 6)
        faces.addVertices(1, 6, 2)
        faces.addVertices(3, 2, 6)
        faces.addVertices(3, 6, 7)
        faces.addVertices(4, 5, 1)
        faces.addVertices(4, 1, 0)
        
        geom.addPrimitive(faces)
        geom_node = GeomNode("box")
        geom_node.addGeom(geom)
        return geom_node

    def get_barrel_tip(self):
        """Get the world position of the gun barrel tip"""
        # Get gun position in world space
        gun_world_pos = self.gun_node.getPos(self.render)
        
        # Transform barrel offset through gun node's rotation matrix
        gun_mat = self.gun_node.getMat(self.render)
        barrel_tip_world = gun_mat.xformPoint(self.barrel_tip_offset)
        
        return barrel_tip_world


class MyApp(ShowBase):
    def __init__(self):
        ShowBase.__init__(self)

        self.disableMouse()
        self.setBackgroundColor(0.05, 0.05, 0.07)

        self.start_pos = Point3(0, 0, 2.5)
        self.start_hpr = Vec3(45, 0, 0)
        self.camera.setPos(self.start_pos)
        self.camera.setHpr(self.start_hpr)

        self.menu_open = False
        self.move_speed = 20

        properties = WindowProperties()
        properties.setFullscreen(True)
        properties.setOrigin(0, 0)
        display_width = self.pipe.getDisplayWidth()
        display_height = self.pipe.getDisplayHeight()
        properties.setSize(display_width, display_height)
        properties.setCursorHidden(True)
        self.win.requestProperties(properties)
        self.center_x = display_width // 2
        self.center_y = display_height // 2
        self.win.movePointer(0, self.center_x, self.center_y)

        self.key_map = {
            "forward": False,
            "backward": False,
            "left": False,
            "right": False,
        }

        self.accept("w", self.set_key, ["forward", True])
        self.accept("w-up", self.set_key, ["forward", False])
        self.accept("s", self.set_key, ["backward", True])
        self.accept("s-up", self.set_key, ["backward", False])
        self.accept("a", self.set_key, ["left", True])
        self.accept("a-up", self.set_key, ["left", False])
        self.accept("d", self.set_key, ["right", True])
        self.accept("d-up", self.set_key, ["right", False])
        self.accept("escape", self.toggle_menu)
        self.accept("mouse1", self.fire_ball)

        self.room = self.render.attachNewNode("room")
        self.build_room()
        self.build_ui()
        
        # Initialize ball pool
        self.ball_pool = BallPool(self.render, pool_size=20)
        
        # Initialize gun attached to camera
        self.gun = Gun(self.camera, self.render)

        self.taskMgr.add(self.move_camera_task, "move_camera_task")

    def set_key(self, key, value):
        if self.menu_open:
            return
        self.key_map[key] = value

    def toggle_menu(self):
        self.menu_open = not self.menu_open
        if self.menu_open:
            self.show_menu()
        else:
            self.hide_menu()

    def show_menu(self):
        self.menu_frame.show()
        props = WindowProperties()
        props.setCursorHidden(False)
        self.win.requestProperties(props)

    def hide_menu(self):
        self.menu_frame.hide()
        props = WindowProperties()
        props.setCursorHidden(True)
        self.win.requestProperties(props)
        self.win.movePointer(0, self.center_x, self.center_y)

    def reset_position(self):
        self.camera.setPos(self.start_pos)
        self.camera.setHpr(self.start_hpr)

    def quit_game(self):
        self.userExit()

    def fire_ball(self):
        """Fire a ball from the gun"""
        if self.menu_open:
            return
        
        # Calculate firing direction from camera
        heading_rad = math.radians(self.camera.getH())
        pitch_rad = math.radians(self.camera.getP())
        
        # Calculate forward direction
        forward_x = -math.sin(heading_rad) * math.cos(pitch_rad)
        forward_y = math.cos(heading_rad) * math.cos(pitch_rad)
        forward_z = math.sin(pitch_rad)
        
        direction = Vec3(forward_x, forward_y, forward_z).normalized()
        
        # Fire from gun barrel tip position
        fire_pos = self.gun.get_barrel_tip()
        
        self.ball_pool.fire(fire_pos, direction)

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

        self.add_plots_to_walls(room_size)

    def add_plots_to_walls(self, room_size):
        """Load and display three plot images on different walls"""
        plot_files = [
            ('plot_bar.png', 'north_wall', Point3(0, room_size - 0.03, 1.5), 0),
            ('plot_heatmap.png', 'east_wall', Point3(room_size - 0.03, 0, 1.5), -90),
            ('plot_boxplot.png', 'west_wall', Point3(-room_size + 0.03, 0, 1.5), 90),
        ]
        
        for plot_file, wall_name, position, heading in plot_files:
            try:
                # Create card for the plot
                chart = CardMaker(wall_name + "_plot")
                chart.setFrame(-2.8, 2.8, 0.6, 3.0)
                plot_node = self.room.attachNewNode(chart.generate())
                plot_node.setPos(position)
                plot_node.setH(heading)
                plot_node.setTwoSided(True)
                
                # Load and apply texture
                texture = self.loader.loadTexture(plot_file)
                texture.setMinfilter(Texture.FT_linear)
                texture.setMagfilter(Texture.FT_linear)
                plot_node.setTexture(texture, 1)
            except Exception as e:
                print(f"Error loading {plot_file}: {e}")

    def build_ui(self):
        self.menu_frame = DirectFrame(frameColor=(0, 0, 0, 0.85), frameSize=(-0.6, 0.6, -0.45, 0.45), pos=(0, 0, 0.1), sortOrder=10)
        DirectLabel(text="Menu", scale=0.12, pos=(0, 0, 0.3), parent=self.menu_frame, frameColor=(0, 0, 0, 0))
        DirectButton(text="Resume (Esc)", scale=0.07, pos=(0, 0, 0.1), parent=self.menu_frame, command=self.toggle_menu)
        DirectButton(text="Reset Position", scale=0.07, pos=(0, 0, -0.05), parent=self.menu_frame, command=self.reset_position)
        DirectButton(text="Exit", scale=0.07, pos=(0, 0, -0.2), parent=self.menu_frame, command=self.quit_game)
        self.menu_frame.hide()

    def move_camera_task(self, task):
        if self.menu_open:
            return Task.cont

        delta_time = ClockObject.getGlobalClock().getDt()
        
        # Update ball pool
        self.ball_pool.update(delta_time)

        if self.mouseWatcherNode.hasMouse():
            pointer = self.win.getPointer(0)
            mouse_x = pointer.getX()
            mouse_y = pointer.getY()
            delta_x = mouse_x - self.center_x
            delta_y = mouse_y - self.center_y
            if delta_x or delta_y:
                self.camera.setH(self.camera.getH() - delta_x * 0.1)
                new_pitch = self.camera.getP() - delta_y * 0.1
                self.camera.setP(max(-60, min(60, new_pitch)))
                self.win.movePointer(0, self.center_x, self.center_y)

        move_vector = Vec3(0, 0, 0)
        if self.key_map["forward"]:
            move_vector.y += 1
        if self.key_map["backward"]:
            move_vector.y -= 1
        if self.key_map["left"]:
            move_vector.x -= 1
        if self.key_map["right"]:
            move_vector.x += 1

        if move_vector.lengthSquared() > 0:
            move_vector.normalize()
            move_vector *= self.move_speed * delta_time
            heading_rad = math.radians(self.camera.getH())
            
            # Calculate world space movement relative to camera heading
            sin_h = math.sin(heading_rad)
            cos_h = math.cos(heading_rad)
            forward_move = Vec3(-move_vector.y * sin_h, move_vector.y * cos_h, 0)
            right_move = Vec3(move_vector.x * cos_h, move_vector.x * sin_h, 0)
            horizontal_move = forward_move + right_move
            
            self.camera.setPos(self.camera.getPos() + horizontal_move)

        return Task.cont


app = MyApp()
app.run()