import ctypes
import signal
from dataclasses import dataclass

import glfw
import numpy as np
from OpenGL.GL import (
    GL_ARRAY_BUFFER,
    GL_BLEND,
    GL_COLOR_BUFFER_BIT,
    GL_COMPILE_STATUS,
    GL_DYNAMIC_DRAW,
    GL_FALSE,
    GL_FLOAT,
    GL_FRAGMENT_SHADER,
    GL_LINK_STATUS,
    GL_ONE_MINUS_SRC_ALPHA,
    GL_SRC_ALPHA,
    GL_STATIC_DRAW,
    GL_TRIANGLES,
    GL_TRUE,
    GL_VERTEX_SHADER,
    glAttachShader,
    glBindBuffer,
    glBindVertexArray,
    glBlendFunc,
    glBufferData,
    glClear,
    glClearColor,
    glCompileShader,
    glCreateProgram,
    glCreateShader,
    glDeleteBuffers,
    glDeleteProgram,
    glDeleteShader,
    glDeleteVertexArrays,
    glDrawArrays,
    glEnable,
    glEnableVertexAttribArray,
    glGenBuffers,
    glGenVertexArrays,
    glGetProgramInfoLog,
    glGetProgramiv,
    glGetShaderInfoLog,
    glGetShaderiv,
    glGetUniformLocation,
    glLinkProgram,
    glShaderSource,
    glUniformMatrix4fv,
    glUseProgram,
    glVertexAttribPointer,
    glViewport,
)

WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
PENDING_POINT_SIZE = 10.0

TRIANGLE_COLORS = [
    np.array([0.93, 0.25, 0.26], dtype=np.float32),
    np.array([0.18, 0.66, 0.38], dtype=np.float32),
    np.array([0.24, 0.49, 0.94], dtype=np.float32),
    np.array([0.95, 0.72, 0.20], dtype=np.float32),
    np.array([0.62, 0.34, 0.87], dtype=np.float32),
    np.array([0.12, 0.76, 0.82], dtype=np.float32),
    np.array([0.95, 0.45, 0.16], dtype=np.float32),
]
PENDING_POINT_COLOR = np.array([1.0, 1.0, 1.0], dtype=np.float32)

VERTEX_SHADER_SRC = """
#version 330 core
layout (location = 0) in vec2 aPos;
layout (location = 1) in vec3 aColor;

uniform mat4 uProj;
out vec3 vColor;

void main() {
    gl_Position = uProj * vec4(aPos, 0.0, 1.0);
    vColor = aColor;
}
"""

FRAGMENT_SHADER_SRC = """
#version 330 core
in vec3 vColor;
out vec4 FragColor;

void main() {
    FragColor = vec4(vColor, 1.0);
}
"""


@dataclass
class Point:
    x: float
    y: float


@dataclass
class Triangle:
    points: tuple[Point, Point, Point]
    color: np.ndarray


class DrawingState:
    def __init__(self) -> None:
        self.triangles: list[Triangle] = []
        self.pending_points: list[Point] = []
        self.next_color_index = 0

    def reset(self) -> None:
        self.triangles = []
        self.pending_points = []
        self.next_color_index = 0

    def add_point(self, x: float, y: float) -> None:
        self.pending_points.append(Point(x, y))
        print(f"Vertice criado: ({x:.1f}, {y:.1f})")

        if len(self.pending_points) == 3:
            color = TRIANGLE_COLORS[self.next_color_index % len(TRIANGLE_COLORS)]
            triangle = Triangle(points=tuple(self.pending_points), color=color.copy())
            self.triangles.append(triangle)
            self.pending_points = []
            self.next_color_index += 1
            print(f"Triangulo {len(self.triangles)} criado com cor {self.next_color_index}.")


def compile_shader(source: str, shader_type: int) -> int:
    shader = glCreateShader(shader_type)
    glShaderSource(shader, source)
    glCompileShader(shader)

    success = glGetShaderiv(shader, GL_COMPILE_STATUS)
    if not success:
        log = glGetShaderInfoLog(shader).decode("utf-8", errors="replace")
        raise RuntimeError(f"Compilacao do shader falhou:\n{log}")
    return shader


def create_program(vertex_src: str, fragment_src: str) -> int:
    vertex_shader = compile_shader(vertex_src, GL_VERTEX_SHADER)
    fragment_shader = compile_shader(fragment_src, GL_FRAGMENT_SHADER)

    program = glCreateProgram()
    glAttachShader(program, vertex_shader)
    glAttachShader(program, fragment_shader)
    glLinkProgram(program)

    success = glGetProgramiv(program, GL_LINK_STATUS)
    if not success:
        log = glGetProgramInfoLog(program).decode("utf-8", errors="replace")
        raise RuntimeError(f"Link do programa falhou:\n{log}")

    glDeleteShader(vertex_shader)
    glDeleteShader(fragment_shader)
    return program


def ortho(left: float, right: float, bottom: float, top: float) -> np.ndarray:
    return np.array(
        [
            [2.0 / (right - left), 0.0, 0.0, -((right + left) / (right - left))],
            [0.0, 2.0 / (top - bottom), 0.0, -((top + bottom) / (top - bottom))],
            [0.0, 0.0, -1.0, 0.0],
            [0.0, 0.0, 0.0, 1.0],
        ],
        dtype=np.float32,
    )


def add_colored_vertex(vertices: list[float], point: Point, color: np.ndarray) -> None:
    vertices.extend(
        [
            point.x,
            point.y,
            float(color[0]),
            float(color[1]),
            float(color[2]),
        ]
    )


def add_rect(vertices: list[float], x: float, y: float, w: float, h: float, color: np.ndarray) -> None:
    r, g, b = float(color[0]), float(color[1]), float(color[2])
    vertices.extend(
        [
            x,
            y,
            r,
            g,
            b,
            x + w,
            y,
            r,
            g,
            b,
            x + w,
            y + h,
            r,
            g,
            b,
            x,
            y,
            r,
            g,
            b,
            x + w,
            y + h,
            r,
            g,
            b,
            x,
            y + h,
            r,
            g,
            b,
        ]
    )


def build_vertices(state: DrawingState) -> np.ndarray:
    vertices: list[float] = []

    for triangle in state.triangles:
        for point in triangle.points:
            add_colored_vertex(vertices, point, triangle.color)

    for point in state.pending_points:
        half = PENDING_POINT_SIZE * 0.5
        add_rect(
            vertices,
            point.x - half,
            point.y - half,
            PENDING_POINT_SIZE,
            PENDING_POINT_SIZE,
            PENDING_POINT_COLOR,
        )

    return np.array(vertices, dtype=np.float32)


def title_text(state: DrawingState) -> str:
    return (
        "Atividade Vivencial 1 | "
        f"Triangulos: {len(state.triangles)} | "
        f"Vertices pendentes: {len(state.pending_points)}/3 | "
        "Clique cria vertice | R limpa | ESC sai"
    )


def main() -> None:
    if not glfw.init():
        raise RuntimeError("Falhou na inicializacao do GLFW")

    glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
    glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
    glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)

    window = glfw.create_window(WINDOW_WIDTH, WINDOW_HEIGHT, "Atividade Vivencial 1", None, None)
    if not window:
        glfw.terminate()
        raise RuntimeError("Nao foi possivel criar a janela GLFW")

    glfw.make_context_current(window)
    glViewport(0, 0, WINDOW_WIDTH, WINDOW_HEIGHT)

    program = create_program(VERTEX_SHADER_SRC, FRAGMENT_SHADER_SRC)
    proj_location = glGetUniformLocation(program, "uProj")

    vao = glGenVertexArrays(1)
    vbo = glGenBuffers(1)

    glBindVertexArray(vao)
    glBindBuffer(GL_ARRAY_BUFFER, vbo)
    glBufferData(GL_ARRAY_BUFFER, 0, None, GL_DYNAMIC_DRAW)

    stride = 5 * ctypes.sizeof(ctypes.c_float)
    glVertexAttribPointer(0, 2, GL_FLOAT, GL_FALSE, stride, ctypes.c_void_p(0))
    glEnableVertexAttribArray(0)
    glVertexAttribPointer(
        1,
        3,
        GL_FLOAT,
        GL_FALSE,
        stride,
        ctypes.c_void_p(2 * ctypes.sizeof(ctypes.c_float)),
    )
    glEnableVertexAttribArray(1)

    glBindBuffer(GL_ARRAY_BUFFER, 0)
    glBindVertexArray(0)

    glEnable(GL_BLEND)
    glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

    state = DrawingState()
    shutdown_requested = False

    def update_title() -> None:
        glfw.set_window_title(window, title_text(state))

    def key_callback(_window: object, key: int, _scancode: int, action: int, _mods: int) -> None:
        if action != glfw.PRESS:
            return

        if key == glfw.KEY_ESCAPE:
            glfw.set_window_should_close(window, True)
        elif key == glfw.KEY_R:
            state.reset()
            print("Cena limpa.")
            update_title()

    def mouse_button_callback(_window: object, button: int, action: int, _mods: int) -> None:
        if button != glfw.MOUSE_BUTTON_LEFT or action != glfw.PRESS:
            return

        x, y = glfw.get_cursor_pos(window)
        state.add_point(float(x), float(y))
        update_title()

    def sigint_handler(_signum: int, _frame: object) -> None:
        nonlocal shutdown_requested
        shutdown_requested = True
        print("\nCtrl+C detectado. Encerrando a janela...")

    glfw.set_key_callback(window, key_callback)
    glfw.set_mouse_button_callback(window, mouse_button_callback)
    signal.signal(signal.SIGINT, sigint_handler)

    projection = ortho(0.0, float(WINDOW_WIDTH), float(WINDOW_HEIGHT), 0.0)
    update_title()

    print("Controles: clique esquerdo cria vertice, R limpa a cena, ESC sai.")

    try:
        while not glfw.window_should_close(window):
            glfw.poll_events()

            if shutdown_requested:
                glfw.set_window_should_close(window, True)
                continue

            glClearColor(0.08, 0.09, 0.11, 1.0)
            glClear(GL_COLOR_BUFFER_BIT)

            vertex_data = build_vertices(state)

            glUseProgram(program)
            glUniformMatrix4fv(proj_location, 1, GL_TRUE, projection)

            glBindVertexArray(vao)
            glBindBuffer(GL_ARRAY_BUFFER, vbo)
            glBufferData(GL_ARRAY_BUFFER, vertex_data.nbytes, vertex_data, GL_STATIC_DRAW)

            vertex_count = len(vertex_data) // 5
            if vertex_count > 0:
                glDrawArrays(GL_TRIANGLES, 0, vertex_count)

            glBindBuffer(GL_ARRAY_BUFFER, 0)
            glBindVertexArray(0)

            glfw.swap_buffers(window)
    except KeyboardInterrupt:
        print("\nKeyboardInterrupt recebido. Encerrando sem travar...")

    glDeleteBuffers(1, [vbo])
    glDeleteVertexArrays(1, [vao])
    glDeleteProgram(program)

    glfw.destroy_window(window)
    glfw.terminate()


if __name__ == "__main__":
    main()
