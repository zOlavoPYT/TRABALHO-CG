import glfw
from OpenGL.GL import *
import OpenGL.GL.shaders
import glm
import numpy as np
import math
import random
import os
import imgui
from imgui.integrations.glfw import GlfwRenderer

try:
    from PIL import Image
except ImportError:
    print("Aviso: A biblioteca Pillow não está instalada.")

try:
    import trimesh
except ImportError:
    print("Aviso: Instale o trimesh usando: pip install trimesh")

def load_shader(path):
    with open(path, "r") as file:
        return file.read()

class Cube:
    """Classe base para renderizar os blocos do cenário."""
    def __init__(self):
        vertices = np.array([
             0.5, -0.5, -0.5,  0.0,  0.0, -1.0,  0.0, 0.0,
            -0.5, -0.5, -0.5,  0.0,  0.0, -1.0,  1.0, 0.0,
            -0.5,  0.5, -0.5,  0.0,  0.0, -1.0,  1.0, 1.0,
            -0.5,  0.5, -0.5,  0.0,  0.0, -1.0,  1.0, 1.0,
             0.5,  0.5, -0.5,  0.0,  0.0, -1.0,  0.0, 1.0,
             0.5, -0.5, -0.5,  0.0,  0.0, -1.0,  0.0, 0.0,

            -0.5, -0.5,  0.5,  0.0,  0.0,  1.0,  0.0, 0.0,
             0.5, -0.5,  0.5,  0.0,  0.0,  1.0,  1.0, 0.0,
             0.5,  0.5,  0.5,  0.0,  0.0,  1.0,  1.0, 1.0,
             0.5,  0.5,  0.5,  0.0,  0.0,  1.0,  1.0, 1.0,
            -0.5,  0.5,  0.5,  0.0,  0.0,  1.0,  0.0, 1.0,
            -0.5, -0.5,  0.5,  0.0,  0.0,  1.0,  0.0, 0.0,

            -0.5, -0.5, -0.5, -1.0,  0.0,  0.0,  0.0, 0.0,
            -0.5, -0.5,  0.5, -1.0,  0.0,  0.0,  1.0, 0.0,
            -0.5,  0.5,  0.5, -1.0,  0.0,  0.0,  1.0, 1.0,
            -0.5,  0.5,  0.5, -1.0,  0.0,  0.0,  1.0, 1.0,
            -0.5,  0.5, -0.5, -1.0,  0.0,  0.0,  0.0, 1.0,
            -0.5, -0.5, -0.5, -1.0,  0.0,  0.0,  0.0, 0.0,

             0.5, -0.5,  0.5,  1.0,  0.0,  0.0,  0.0, 0.0,
             0.5, -0.5, -0.5,  1.0,  0.0,  0.0,  1.0, 0.0,
             0.5,  0.5, -0.5,  1.0,  0.0,  0.0,  1.0, 1.0,
             0.5,  0.5, -0.5,  1.0,  0.0,  0.0,  1.0, 1.0,
             0.5,  0.5,  0.5,  1.0,  0.0,  0.0,  0.0, 1.0,
             0.5, -0.5,  0.5,  1.0,  0.0,  0.0,  0.0, 0.0,

            -0.5, -0.5, -0.5,  0.0, -1.0,  0.0,  0.0, 0.0,
             0.5, -0.5, -0.5,  0.0, -1.0,  0.0,  1.0, 0.0,
             0.5, -0.5,  0.5,  0.0, -1.0,  0.0,  1.0, 1.0,
             0.5, -0.5,  0.5,  0.0, -1.0,  0.0,  1.0, 1.0,
            -0.5, -0.5,  0.5,  0.0, -1.0,  0.0,  0.0, 1.0,
            -0.5, -0.5, -0.5,  0.0, -1.0,  0.0,  0.0, 0.0,

            -0.5,  0.5,  0.5,  0.0,  1.0,  0.0,  0.0, 0.0,
             0.5,  0.5,  0.5,  0.0,  1.0,  0.0,  1.0, 0.0,
             0.5,  0.5, -0.5,  0.0,  1.0,  0.0,  1.0, 1.0,
             0.5,  0.5, -0.5,  0.0,  1.0,  0.0,  1.0, 1.0,
            -0.5,  0.5, -0.5,  0.0,  1.0,  0.0,  0.0, 1.0,
            -0.5,  0.5,  0.5,  0.0,  1.0,  0.0,  0.0, 0.0
        ], dtype=np.float32)

        self.vao = glGenVertexArrays(1)
        self.vbo = glGenBuffers(1)

        glBindVertexArray(self.vao)
        glBindBuffer(GL_ARRAY_BUFFER, self.vbo)
        glBufferData(GL_ARRAY_BUFFER, vertices.nbytes, vertices, GL_STATIC_DRAW)

        glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 8 * vertices.itemsize, ctypes.c_void_p(0))
        glEnableVertexAttribArray(0)
        glVertexAttribPointer(1, 3, GL_FLOAT, GL_FALSE, 8 * vertices.itemsize, ctypes.c_void_p(3 * vertices.itemsize))
        glEnableVertexAttribArray(1)
        glVertexAttribPointer(2, 2, GL_FLOAT, GL_FALSE, 8 * vertices.itemsize, ctypes.c_void_p(6 * vertices.itemsize))
        glEnableVertexAttribArray(2)

    def draw(self):
        glBindVertexArray(self.vao)
        glDrawArrays(GL_TRIANGLES, 0, 36)

class GLBModel:
    """Carrega malhas complexas a partir de arquivos .glb usando trimesh."""
    def __init__(self, filepath):
        self.vao = glGenVertexArrays(1)
        self.vbo = glGenBuffers(1)
        self.vertex_count = 0

        if not os.path.exists(filepath):
            print(f"Aviso: Arquivo 3D '{filepath}' não encontrado. O modelo não será renderizado.")
            return

        try:
            scene = trimesh.load(filepath, force='mesh')
            vertices = scene.vertices[scene.faces].reshape(-1, 3)
            normals = scene.face_normals.repeat(3, axis=0)
            
            scale_factor = 1.0 / np.max([scene.extents[0], scene.extents[2]]) 
            vertices *= scale_factor
            
            min_y = np.min(vertices[:, 1])
            vertices[:, 1] -= min_y
            uvs = np.zeros((len(vertices), 2))

            vertex_data = np.hstack((vertices, normals, uvs)).astype(np.float32)
            self.vertex_count = len(vertices)

            glBindVertexArray(self.vao)
            glBindBuffer(GL_ARRAY_BUFFER, self.vbo)
            glBufferData(GL_ARRAY_BUFFER, vertex_data.nbytes, vertex_data.flatten(), GL_STATIC_DRAW)

            glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 8 * 4, ctypes.c_void_p(0))
            glEnableVertexAttribArray(0)
            glVertexAttribPointer(1, 3, GL_FLOAT, GL_FALSE, 8 * 4, ctypes.c_void_p(3 * 4))
            glEnableVertexAttribArray(1)
            glVertexAttribPointer(2, 2, GL_FLOAT, GL_FALSE, 8 * 4, ctypes.c_void_p(6 * 4))
            glEnableVertexAttribArray(2)
        except Exception as e:
            print(f"Falha ao processar o modelo {filepath}: {e}")

    def draw(self):
        if self.vertex_count > 0:
            glBindVertexArray(self.vao)
            glDrawArrays(GL_TRIANGLES, 0, self.vertex_count)

class Game:
    def __init__(self):
        self.window = None
        self.screen_width = 1024
        self.screen_height = 768
        
        # Câmera
        self.camera_pos = glm.vec3(4.0, 6.0, -5.0)
        self.camera_target = glm.vec3(0.0, 0.0, 0.0)
        self.camera_up = glm.vec3(0.0, 1.0, 0.0)
        
        self.projection = glm.mat4(1.0)
        self.view = glm.mat4(1.0)
        
        # Controle de Estado
        self.turn = 'mechs'
        self.hovered_cell = None
        self.selected_unit = None
        self.valid_moves = []
        self.valid_attacks = []

        # Efeitos
        self.shake_duration = 0.0
        self.shake_magnitude = 0.0
        self.reset_game()

    def reset_game(self):
        """Reinicia os dados do tabuleiro (Geração de terreno e tropas)."""
        self.obstacles = []
        self.water = []
        
        def get_valid_pos():
            while True:
                x = random.randint(0, 7)
                y = random.randint(2, 5)
                ocupado = {"x": x, "y": y} in self.obstacles or {"x": x, "y": y} in self.water
                if not ocupado: return {"x": x, "y": y}

        for _ in range(4): self.obstacles.append(get_valid_pos())
        for _ in range(3): self.water.append(get_valid_pos())

        self.mechs = [
            {"x": 2, "y": 0, "type": "energy", "hp": 8, "max_hp": 8, "atk": 0},
            {"x": 5, "y": 0, "type": "energy", "hp": 8, "max_hp": 8, "atk": 0},
            {"x": 2, "y": 1, "type": "tower", "hp": 8, "max_hp": 8, "atk": 3},
            {"x": 3, "y": 1, "type": "tank", "hp": 10, "max_hp": 10, "atk": 3},
            {"x": 5, "y": 1, "type": "snipper", "hp": 6, "max_hp": 6, "atk": 4}
        ]

        self.monsters = [
            {"x": 1, "y": 7, "type": "wolf", "hp": 5, "max_hp": 5, "atk": 3},
            {"x": 2, "y": 7, "type": "wolf", "hp": 5, "max_hp": 5, "atk": 3},
            {"x": 3, "y": 7, "type": "golem", "hp": 8, "max_hp": 8, "atk": 4},
            {"x": 4, "y": 7, "type": "ghost", "hp": 3, "max_hp": 3, "atk": 3},
            {"x": 5, "y": 7, "type": "wolf", "hp": 5, "max_hp": 5, "atk": 3},
            {"x": 6, "y": 7, "type": "wolf", "hp": 5, "max_hp": 5, "atk": 3},
            
            {"x": 0, "y": 6, "type": "cobra", "hp": 4, "max_hp": 4, "atk": 2},
            {"x": 3, "y": 6, "type": "cobra", "hp": 4, "max_hp": 4, "atk": 2},
            {"x": 4, "y": 6, "type": "ghost", "hp": 3, "max_hp": 3, "atk": 3},
            {"x": 7, "y": 6, "type": "cobra", "hp": 4, "max_hp": 4, "atk": 2}
        ]
        
        self.turn = 'mechs'
        self.selected_unit = None
        self.valid_moves = []
        self.valid_attacks = []

    def load_texture(self, filepath, fallback_color=(255, 255, 255)):
        texture = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture)
        glPixelStorei(GL_UNPACK_ALIGNMENT, 1)
        
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_NEAREST)

        if not os.path.exists(filepath):
            tex_data = np.full((1, 1, 3), fallback_color, dtype=np.uint8)
            glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, 1, 1, 0, GL_RGB, GL_UNSIGNED_BYTE, tex_data)
        else:
            try:
                img = Image.open(filepath).convert('RGB')
                img = img.transpose(Image.FLIP_TOP_BOTTOM)
                tex_data = np.array(img, dtype=np.uint8)
                glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, img.width, img.height, 0, GL_RGB, GL_UNSIGNED_BYTE, tex_data)
            except Exception:
                tex_data = np.full((1, 1, 3), fallback_color, dtype=np.uint8)
                glTexImage2D(GL_TEXTURE_2D, 0, GL_RGB, 1, 1, 0, GL_RGB, GL_UNSIGNED_BYTE, tex_data)
        return texture

    def process_input(self):
        if glfw.get_key(self.window, glfw.KEY_ESCAPE) == glfw.PRESS:
            glfw.set_window_should_close(self.window, True)

    def is_walkable(self, x, z):
        if {"x": x, "y": z} in self.water or {"x": x, "y": z} in self.obstacles:
            return False
        for m in self.mechs + self.monsters:
            if m["x"] == x and m["y"] == z: return False
        return True

    def is_line_of_sight_clear(self, x1, z1, x2, z2):
        dx = x2 - x1
        dz = z2 - z1
        steps = max(abs(dx), abs(dz))
        
        if steps <= 1: return True
        
        for i in range(1, steps):
            nx = x1 + round(dx * (i / steps))
            nz = z1 + round(dz * (i / steps))
            
            if {"x": nx, "y": nz} in self.water or {"x": nx, "y": nz} in self.obstacles:
                return False
            for unit in self.mechs + self.monsters:
                if unit['x'] == nx and unit['y'] == nz:
                    return False
        return True

    def calculate_valid_moves(self, unit):
        self.valid_moves = []
        x, z = unit['x'], unit['y']
        unit_type = unit.get('type', 'default')

        if unit_type == 'energy': pass
        elif unit_type == 'tower':
            for dx, dz in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                for dist in range(1, 3):
                    nx, nz = x + dx * dist, z + dz * dist
                    if 0 <= nx < 8 and 0 <= nz < 8:
                        if self.is_walkable(nx, nz): self.valid_moves.append((nx, nz))
                        else: break
        elif unit_type == 'snipper':
            for dx, dz in [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
                for dist in range(1, 3):
                    nx, nz = x + dx * dist, z + dz * dist
                    if 0 <= nx < 8 and 0 <= nz < 8:
                        if self.is_walkable(nx, nz): self.valid_moves.append((nx, nz))
                        else: break
        elif unit_type in ['tank', 'cobra', 'golem']:
            for dx in range(-1, 2):
                for dz in range(-1, 2):
                    if dx == 0 and dz == 0: continue
                    nx, nz = x + dx, z + dz
                    if 0 <= nx < 8 and 0 <= nz < 8 and self.is_walkable(nx, nz):
                        self.valid_moves.append((nx, nz))
        elif unit_type == 'wolf':
            for dx, dz in [(2, 1), (2, -1), (-2, 1), (-2, -1), (1, 2), (1, -2), (-1, 2), (-1, -2)]:
                nx, nz = x + dx, z + dz
                if 0 <= nx < 8 and 0 <= nz < 8 and self.is_walkable(nx, nz):
                    self.valid_moves.append((nx, nz))
        elif unit_type == 'ghost':
            for dx in range(-2, 3):
                for dz in range(-2, 3):
                    if dx == 0 and dz == 0: continue
                    nx, nz = x + dx, z + dz
                    if 0 <= nx < 8 and 0 <= nz < 8 and self.is_walkable(nx, nz):
                        self.valid_moves.append((nx, nz))

    def calculate_valid_attacks(self, unit):
        self.valid_attacks = []
        x, z = unit['x'], unit['y']
        unit_type = unit.get('type', 'default')
        targets = self.monsters if self.turn == 'mechs' else self.mechs

        for t in targets:
            tx, tz = t['x'], t['y']
            dx = abs(tx - x)
            dz = abs(tz - z)
            can_attack = False

            if unit_type in ['golem', 'ghost', 'tank']:
                if max(dx, dz) <= 1 and (dx > 0 or dz > 0): can_attack = True
            elif unit_type == 'wolf':
                if (dx == 2 and dz == 1) or (dx == 1 and dz == 2): can_attack = True
            elif unit_type == 'cobra':
                if max(dx, dz) <= 4 and (dx > 0 or dz > 0):
                    if self.is_line_of_sight_clear(x, z, tx, tz): can_attack = True
            elif unit_type == 'tower':
                if (dx == 0 and 1 <= dz <= 2) or (dz == 0 and 1 <= dx <= 2):
                    if self.is_line_of_sight_clear(x, z, tx, tz): can_attack = True
            elif unit_type == 'snipper':
                if dx == dz and 1 <= dx <= 2:
                    if self.is_line_of_sight_clear(x, z, tx, tz): can_attack = True

            if can_attack: self.valid_attacks.append((tx, tz))

    def mouse_button_callback(self, window, button, action, mods):
        if action == glfw.PRESS and button == glfw.MOUSE_BUTTON_LEFT:
            if imgui.get_io().want_capture_mouse:
                return

            if self.hovered_cell:
                hx, hz = self.hovered_cell

                if self.selected_unit:
                    ux, uz = self.selected_unit
                    active_units = self.mechs if self.turn == 'mechs' else self.monsters
                    attacker = None
                    for u in active_units:
                        if u['x'] == ux and u['y'] == uz:
                            attacker = u
                            break
                    if not attacker:
                        self.selected_unit = None
                        return
                    
                    if (hx, hz) in self.valid_attacks:
                        targets = self.monsters if self.turn == 'mechs' else self.mechs
                        for t in targets:
                            if t['x'] == hx and t['y'] == hz:
                                t['hp'] -= attacker.get('atk', 0)
                                if t['hp'] <= 0:
                                    targets.remove(t)
                                    self.shake_duration = 0.3
                                    self.shake_magnitude = 0.4
                                    
                                    # --- VERIFICAÇÃO DE FINAL DE JOGO ---
                                    # Vitoria dos Monstros (núcleos == 0) ou Vitória dos Mecas (monstros == 0)
                                    energias_restantes = sum(1 for m in self.mechs if m.get('type') == 'energy')
                                    if energias_restantes == 0 or len(self.monsters) == 0:
                                        self.reset_game()
                                        return
                                break
                        self.turn = 'monsters' if self.turn == 'mechs' else 'mechs'
                        self.selected_unit = None
                        self.valid_moves = []
                        self.valid_attacks = []
                        return
                    
                    if (hx, hz) in self.valid_moves:
                        attacker['x'], attacker['y'] = hx, hz
                        self.turn = 'monsters' if self.turn == 'mechs' else 'mechs'
                        self.selected_unit = None
                        self.valid_moves = []
                        self.valid_attacks = []
                        return
                
                unit_found = False
                active_units = self.mechs if self.turn == 'mechs' else self.monsters
                for u in active_units:
                    if u['x'] == hx and u['y'] == hz:
                        if u.get('type') == 'energy': continue # Energias não andam nem atacam
                            
                        self.selected_unit = (hx, hz)
                        self.calculate_valid_moves(u)
                        self.calculate_valid_attacks(u)
                        unit_found = True
                        break
                        
                if not unit_found:
                    self.selected_unit = None
                    self.valid_moves = []
                    self.valid_attacks = []

    def run(self):
        """Loop principal e inicialização gráfica."""
        if not glfw.init(): return

        glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
        glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
        glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)

        self.window = glfw.create_window(self.screen_width, self.screen_height, "Trabalho de CG", None, None)
        glfw.make_context_current(self.window)
        glfw.set_mouse_button_callback(self.window, self.mouse_button_callback)

        # Inicia a UI do ImGui
        imgui.create_context()
        impl = GlfwRenderer(self.window)

        glEnable(GL_DEPTH_TEST)
        glEnable(GL_BLEND) 
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        vertex_shader = load_shader("shaders/shader.vert")
        fragment_shader = load_shader("shaders/shader.frag")

        shader = OpenGL.GL.shaders.compileProgram(
            OpenGL.GL.shaders.compileShader(vertex_shader, GL_VERTEX_SHADER),
            OpenGL.GL.shaders.compileShader(fragment_shader, GL_FRAGMENT_SHADER)
        )

        cube = Cube()
        mountain = GLBModel("models/low_poly_mountain.glb")
        
        tank_model = GLBModel("models/lowpoly_modular_tank.glb")
        tower_model = GLBModel("models/tower.glb")
        snipper_model = GLBModel("models/snipper.glb")
        energy_model = GLBModel("models/energy.glb")
        
        wolf_model = GLBModel("models/low_poly_wolf.glb")
        golem_model = GLBModel("models/golem.glb")
        ghost_model = GLBModel("models/ghost.glb")
        cobra_model = GLBModel("models/cobra.glb")
        
        tex_blank = self.load_texture("vazio_invisivel", (255, 255, 255)) 
        tex_grass_top = self.load_texture("textures/grass_0.png", (100, 180, 75)) 
        tex_grass_side = self.load_texture("textures/grass_1.png", (130, 100, 50)) 
        tex_water = self.load_texture("textures/water.png", (50, 120, 200))

        light_pos = glm.vec3(0.0, 8.0, 5.0)

        glUseProgram(shader)
        glUniform1i(glGetUniformLocation(shader, "tex_top"), 0)
        glUniform1i(glGetUniformLocation(shader, "tex_side"), 1)
        
        last_time = glfw.get_time()

        while not glfw.window_should_close(self.window):
            current_time = glfw.get_time()
            dt = current_time - last_time
            last_time = current_time

            glfw.poll_events()
            impl.process_inputs()
            self.process_input()
            
            if self.turn == 'mechs':
                mecas_combate = sum(1 for m in self.mechs if m.get('type') != 'energy')
                if mecas_combate == 0:
                    self.turn = 'monsters'
                    self.selected_unit = None
                    self.valid_moves = []
                    self.valid_attacks = []
            
            width, height = glfw.get_window_size(self.window)
            if width == 0 or height == 0: continue
            
            aspect_ratio = width / height
            ortho_size = 5.0
            self.projection = glm.ortho(-ortho_size * aspect_ratio, ortho_size * aspect_ratio, -ortho_size, ortho_size, 0.1, 100.0)
            
            shake_offset = glm.vec3(0.0)
            if self.shake_duration > 0.0:
                self.shake_duration -= dt
                if self.shake_duration > 0.0:
                    shake_offset.x = random.uniform(-self.shake_magnitude, self.shake_magnitude)
                    shake_offset.y = random.uniform(-self.shake_magnitude, self.shake_magnitude)
                    shake_offset.z = random.uniform(-self.shake_magnitude, self.shake_magnitude)
                else:
                    self.shake_duration = 0.0

            shaken_pos = self.camera_pos + shake_offset
            shaken_target = self.camera_target + shake_offset
            self.view = glm.lookAt(shaken_pos, shaken_target, self.camera_up)
            
            # --- Raycast Manual ---
            if not imgui.get_io().want_capture_mouse:
                xpos, ypos = glfw.get_cursor_pos(self.window)
                ndc_x = (2.0 * xpos) / width - 1.0
                ndc_y = 1.0 - (2.0 * ypos) / height
                
                proj_view = self.projection * self.view
                inv_proj_view = glm.inverse(proj_view)
                
                near_pt = inv_proj_view * glm.vec4(ndc_x, ndc_y, -1.0, 1.0)
                near_pt = glm.vec3(near_pt) / near_pt.w
                
                far_pt = inv_proj_view * glm.vec4(ndc_x, ndc_y, 1.0, 1.0)
                far_pt = glm.vec3(far_pt) / far_pt.w
                
                ray_dir = glm.normalize(far_pt - near_pt)
                
                if ray_dir.y != 0:
                    t = (0.5 - near_pt.y) / ray_dir.y
                    hit_pos = near_pt + ray_dir * t
                    grid_x = math.floor(hit_pos.x + 4.0)
                    grid_z = math.floor(hit_pos.z + 4.0)
                    if 0 <= grid_x < 8 and 0 <= grid_z < 8:
                        self.hovered_cell = (grid_x, grid_z)
                    else:
                        self.hovered_cell = None
            else:
                self.hovered_cell = None
                
            glViewport(0, 0, width, height)
            glClearColor(0.2, 0.25, 0.3, 1.0)
            glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
            
            imgui.new_frame()
            self.draw_hud_imgui(width, height)

            # --- ImGui: Barras de Vida ---
            def draw_health_bar(x, z, hp, max_hp, is_energy=False):
                draw_list = imgui.get_background_draw_list()
                viewport = glm.vec4(0, 0, width, height)
                
                world_pos = glm.vec3(x - 3.5, 1.2, z - 3.5)
                screen_pos = glm.project(world_pos, self.view, self.projection, viewport)
                screen_y = height - screen_pos.y 
                
                bar_width = 40.0
                bar_height = 6.0
                x0 = screen_pos.x - bar_width / 2.0
                y0 = screen_y
                x1 = x0 + bar_width
                y1 = y0 + bar_height
                
                draw_list.add_rect_filled(x0, y0, x1, y1, imgui.get_color_u32_rgba(0.8, 0.1, 0.1, 1.0))
                
                hp_ratio = max(0.0, min(1.0, hp / max_hp))
                if hp_ratio > 0:
                    r, g, b = (0.7, 0.9, 0.2) if is_energy else (0.1, 0.8, 0.2)
                    draw_list.add_rect_filled(x0, y0, x0 + bar_width * hp_ratio, y1, imgui.get_color_u32_rgba(r, g, b, 1.0))

            for m in self.mechs:
                draw_health_bar(m.get('vis_x', m['x']), m.get('vis_z', m['y']), m.get('hp', 100), m.get('max_hp', 100), m.get('type')=="energy")
            for m in self.monsters:
                draw_health_bar(m.get('vis_x', m['x']), m.get('vis_z', m['y']), m.get('hp', 100), m.get('max_hp', 100), False)

            # --- Renderização 3D ---
            glUseProgram(shader)
            glUniform3f(glGetUniformLocation(shader, "lightPos"), light_pos.x, light_pos.y, light_pos.z)
            glUniform3f(glGetUniformLocation(shader, "viewPos"), self.camera_pos.x, self.camera_pos.y, self.camera_pos.z)
            glUniform3f(glGetUniformLocation(shader, "lightColor"), 1.0, 1.0, 1.0)
            
            glUniformMatrix4fv(glGetUniformLocation(shader, "projection"), 1, GL_FALSE, glm.value_ptr(self.projection))
            glUniformMatrix4fv(glGetUniformLocation(shader, "view"), 1, GL_FALSE, glm.value_ptr(self.view))

            def draw_block(x, z, color, scale_y=1.0, y_offset=0.0, t_top=tex_blank, t_side=tex_blank, alpha=1.0, mesh=cube):
                glActiveTexture(GL_TEXTURE0)
                glBindTexture(GL_TEXTURE_2D, t_top)
                glActiveTexture(GL_TEXTURE1)
                glBindTexture(GL_TEXTURE_2D, t_side)

                model = glm.mat4(1.0)
                final_pos = glm.vec3(x - 3.5, y_offset, z - 3.5)
                model = glm.translate(model, final_pos)
                model = glm.scale(model, glm.vec3(1.0, scale_y, 1.0))
                
                glUniformMatrix4fv(glGetUniformLocation(shader, "model"), 1, GL_FALSE, glm.value_ptr(model))
                glUniform3f(glGetUniformLocation(shader, "objectColor"), *color)
                glUniform1f(glGetUniformLocation(shader, "alpha"), alpha) 
                mesh.draw()

            # Terreno e Água
            for z in range(8):
                for x in range(8):
                    pos_dict = {"x": x, "y": z}
                    if pos_dict not in self.water:
                        draw_block(x, z, (1.0, 1.0, 1.0), t_top=tex_grass_top, t_side=tex_grass_side)
                        if pos_dict in self.obstacles:
                            draw_block(x, z, (0.6, 0.5, 0.4), y_offset=0.5, mesh=mountain)

            # Highlight Casas
            for vx, vz in self.valid_moves:
                draw_block(vx, vz, (0.9, 0.9, 0.2), scale_y=0.1, y_offset=0.55, alpha=0.5)
            for ax, az in self.valid_attacks:
                draw_block(ax, az, (0.9, 0.1, 0.1), scale_y=0.12, y_offset=0.56, alpha=0.45)

            # Renderização: Mecas
            for m in self.mechs:
                if 'vis_x' not in m: m['vis_x'] = float(m['x'])
                if 'vis_z' not in m: m['vis_z'] = float(m['y'])
                
                lerp_speed = 15.0
                m['vis_x'] += (m['x'] - m['vis_x']) * lerp_speed * dt
                m['vis_z'] += (m['y'] - m['vis_z']) * lerp_speed * dt

                if m["type"] == "energy":
                    base_color = (0.4, 0.7, 1.0)
                    hover_color = (0.6, 0.85, 1.0)
                    select_color = (0.8, 0.95, 1.0)
                else:
                    base_color = (0.1, 0.2, 0.9)
                    hover_color = (0.3, 0.5, 1.0)
                    select_color = (0.5, 0.8, 1.0)
                
                color = base_color
                if self.hovered_cell == (m['x'], m['y']): color = hover_color
                if self.selected_unit == (m['x'], m['y']): color = select_color
                
                current_mesh = tank_model
                if m["type"] == "tower": current_mesh = tower_model
                elif m["type"] == "snipper": current_mesh = snipper_model
                elif m["type"] == "energy": current_mesh = energy_model

                draw_block(m['vis_x'], m['vis_z'], color, scale_y=1.0, y_offset=0.5, mesh=current_mesh)

            # Renderização: Monstros
            for m in self.monsters:
                if 'vis_x' not in m: m['vis_x'] = float(m['x'])
                if 'vis_z' not in m: m['vis_z'] = float(m['y'])
                
                lerp_speed = 15.0
                m['vis_x'] += (m['x'] - m['vis_x']) * lerp_speed * dt
                m['vis_z'] += (m['y'] - m['vis_z']) * lerp_speed * dt

                color = (0.8, 0.1, 0.2)
                if self.hovered_cell == (m['x'], m['y']): color = (1.0, 0.3, 0.4)
                if self.selected_unit == (m['x'], m['y']): color = (1.0, 0.6, 0.7)
                
                current_mesh = wolf_model
                if m["type"] == "golem": current_mesh = golem_model
                elif m["type"] == "ghost": current_mesh = ghost_model
                elif m["type"] == "cobra": current_mesh = cobra_model
                
                draw_block(m['vis_x'], m['vis_z'], color, scale_y=1.0, y_offset=0.5, mesh=current_mesh)

            # Renderização: Água
            for w in self.water:
                draw_block(w["x"], w["y"], (1.0, 1.0, 1.0), scale_y=0.8, y_offset=-0.1, t_top=tex_water, t_side=tex_water, alpha=0.75)

            # ImGui Finalização
            imgui.render()
            impl.render(imgui.get_draw_data())
            glfw.swap_buffers(self.window)

        impl.shutdown()
        glfw.terminate()
    
    def draw_hud_imgui(self, width, height):
        imgui.set_next_window_position(10, 10)
        imgui.begin("HUD", closable=False, flags=imgui.WINDOW_NO_TITLE_BAR | imgui.WINDOW_ALWAYS_AUTO_RESIZE | imgui.WINDOW_NO_BACKGROUND | imgui.WINDOW_NO_MOVE)
        
        if self.turn == 'mechs':
            bg_color = (0.05, 0.2, 0.35, 0.9)
            text_color = (0.3, 0.8, 1.0, 1.0)
            message = ">>> TURNO DOS MECAS"
        else:
            bg_color = (0.35, 0.05, 0.05, 0.9)
            text_color = (1.0, 0.3, 0.3, 1.0)
            message = ">>> TURNO DOS MONSTROS"
        
        imgui.push_style_color(imgui.COLOR_CHILD_BACKGROUND, *bg_color)

        imgui.begin_child(
            "turn_panel",
            width=180,
            height=40,
            border=True
        )

        imgui.push_style_color(imgui.COLOR_TEXT, *text_color)

        imgui.set_cursor_pos((15, 12))
        imgui.text(message)

        imgui.pop_style_color()
        imgui.end_child()

        # --- Painel da Unidade Selecionada (canto inferior direito) ---
        selected_entity = None

        if self.hovered_cell:
            sx, sz = self.hovered_cell

            for u in self.mechs + self.monsters:
                if u["x"] == sx and u["y"] == sz:
                    selected_entity = u
                    break

        if selected_entity:
            names = {
                "tank": "TANK MECA",
                "tower": "TORRE DE COMBATE",
                "snipper": "ATIRADOR",
                "energy": "NÚCLEO DE ENERGIA",
                "wolf": "LOBO",
                "golem": "GOLEM",
                "ghost": "FANTASMA",
                "cobra": "COBRA"
            }

            name = names.get(
                selected_entity["type"],
                selected_entity["type"].upper()
            )

            imgui.set_next_window_position(
                width - 220,
                height - 120
            )

            imgui.begin(
                "ENTITY_INFO",
                closable=False,
                flags=
                imgui.WINDOW_NO_TITLE_BAR |
                imgui.WINDOW_ALWAYS_AUTO_RESIZE |
                imgui.WINDOW_NO_MOVE
            )

            imgui.push_style_color(
                imgui.COLOR_CHILD_BACKGROUND,
                *(11/255, 16/255, 22/255, 1.0)
            )

            imgui.begin_child(
                "entity_panel",
                width=180,
                height=80,
                border=True
            )

            imgui.push_style_color(
                imgui.COLOR_TEXT,
                *(0.9, 0.9, 0.9, 1.0)
            )

            imgui.set_cursor_pos((15,10))
            imgui.text(f">>> {name}")

            imgui.separator()

            imgui.text(
                f"HP: {selected_entity['hp']} / {selected_entity['max_hp']}"
            )
            if selected_entity["type"] != "energy":
                imgui.text(
                    f"ATK: {selected_entity['atk']}"
                )

            imgui.pop_style_color()

            imgui.end_child()
            imgui.pop_style_color()

            imgui.end()

        imgui.set_next_window_position(
            width - 210,
            10
        )

        imgui.begin(
            "ENERGY_INFO",
            closable=False,
            flags=imgui.WINDOW_NO_TITLE_BAR | imgui.WINDOW_ALWAYS_AUTO_RESIZE | imgui.WINDOW_NO_BACKGROUND | imgui.WINDOW_NO_MOVE)
        
        imgui.push_style_color(
            imgui.COLOR_CHILD_BACKGROUND,
            *bg_color
        )

        imgui.begin_child(
            "energy_panel",
            width=180,
            height=40,
            border=True
        )

        imgui.push_style_color(
            imgui.COLOR_TEXT,
            *(1.0, 0.9, 0.0, 1.0)
        )

        imgui.set_cursor_pos((15, 12))
        
        energias_restantes_ui = sum(1 for m in self.mechs if m.get('type') == 'energy')
        imgui.text(f"NÚCLEOS DE ENERGIA: {energias_restantes_ui}")

        imgui.pop_style_color()
        imgui.end_child()

        imgui.pop_style_color()
        imgui.end()

        imgui.pop_style_color()
        imgui.end()

if __name__ == "__main__":
    game = Game()
    game.run()