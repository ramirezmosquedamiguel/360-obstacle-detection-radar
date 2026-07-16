import tkinter as tk 
import serial 
import time 
import math 
 
# ------------------ CONFIG SERIAL ------------------ 
PORT = "COM9"   
BAUD = 115200 
# ------------------ Ventana principal ------------------ 
root = tk.Tk() 
root.title("Radar 360° (2x HC-SR04 en 1 servo)") 
 
ancho = 650 
alto = 650 
canvas = tk.Canvas(root, width=ancho, height=alto, bg="black") 
canvas.pack() 
 
info_label = tk.Label( 
    root, 
    text="Esperando datos serial...", 
    font=("Arial", 14), 
    fg="white", 
    bg="black" 
) 
info_label.pack() 
 
# ------------------ Parámetros radar ------------------ 
cx = ancho // 2 
cy = alto // 2 
r_max = 260 
 
RANGO_CM = 300.0 
MIN_CM = 10 
MAX_CM = 300 
 
ultimo_extremo = None  # para borrar puntos al llegar a 0 o 180 (barrido real) 
 
agujaA_id = None 
agujaB_id = None 
puntos = [] 
 
# ------------------ Utilidades ------------------ 
def radio_para_cm(cm: float) -> float: 
    return r_max * (cm / RANGO_CM) 
 
def etiqueta_por_dist(dist_cm: int) -> str: 
    if dist_cm is None or dist_cm < 0: 

        return "OUT" 
    if dist_cm < MIN_CM or dist_cm > MAX_CM: 
        return "OUT" 
 
    if 10 <= dist_cm <= 49: 
        return "<50cm" 
    if 50 <= dist_cm <= 149: 
        return "<150cm" 
    if 150 <= dist_cm <= 249: 
        return "<250cm" 
    return "<300cm"  # 250..300 
 
# ------------------ Fondo del radar ------------------ 
for cm in (50, 150, 250, 300): 
    r = radio_para_cm(cm) 
    canvas.create_oval(cx - r, cy - r, cx + r, cy + r, outline="blue") 
    canvas.create_text(cx + r, cy - 12, text=f"{cm} cm", fill="white", font=("Arial", 
10)) 
 
for ang in range(0, 360, 30): 
    rad = math.radians(ang) 
    x = cx + r_max * math.cos(rad) 
    y = cy - r_max * math.sin(rad) 
    canvas.create_line(cx, cy, x, y, fill="#103a7a") 
 
canvas.create_text(cx,              cy - r_max - 18, text="N", fill="white", font=("Arial", 
14, "bold")) 
canvas.create_text(cx + r_max + 18, cy,              text="E", fill="white", font=("Arial", 
14, "bold")) 
canvas.create_text(cx,              cy + r_max + 18, text="S", fill="white", font=("Arial", 
14, "bold")) 
canvas.create_text(cx - r_max - 18, cy,              text="O", fill="white", font=("Arial", 
14, "bold")) 
 
# ------------------ Serial ------------------ 
ser = serial.Serial(PORT, BAUD, timeout=0.2) 
time.sleep(2) 
ser.reset_input_buffer()  # IMPORTANTÍSIMO 
 
# ------------------ Dibujo ------------------ 

def dibujar_aguja(angulo: int, cual: str): 
    global agujaA_id, agujaB_id 
 
    angulo = max(0, min(359, int(angulo))) 
 
    # borrar anterior 
    if cual == "A" and agujaA_id is not None: 
        canvas.delete(agujaA_id) 
    if cual == "B" and agujaB_id is not None: 
        canvas.delete(agujaB_id) 
 
    rad = math.radians(angulo) 
    x = cx + r_max * math.cos(rad) 
    y = cy - r_max * math.sin(rad) 
 
    color = "cyan" if cual == "A" else "magenta" 
    needle_id = canvas.create_line(cx, cy, x, y, fill=color, width=2) 
 
    if cual == "A": 
        agujaA_id = needle_id 
    else: 
        agujaB_id = needle_id 
 
def dibujar_punto(angulo: int, distancia_cm: int): 
    if distancia_cm is None or distancia_cm < MIN_CM or distancia_cm > MAX_CM: 
        return 
 
    r = radio_para_cm(float(distancia_cm)) 
    r = max(0.0, min(float(r), float(r_max))) 
 
    if 10 <= distancia_cm <= 49: 
        color = "red" 
    elif 50 <= distancia_cm <= 149: 
        color = "yellow" 
    elif 150 <= distancia_cm <= 249: 
        color = "green" 
    else: 
        color = "white" 
 
    rad = math.radians(int(angulo)) 

    x = cx + r * math.cos(rad) 
    y = cy - r * math.sin(rad) 
 
    pid = canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill=color, outline="") 
    puntos.append(pid) 
 
def borrar_puntos(): 
    for p in puntos: 
        canvas.delete(p) 
    puntos.clear() 
 
def parse_linea(linea: str): 
    partes = [p.strip() for p in linea.split(",")] 
    if len(partes) != 4: 
        return None 
    try: 
        angA = int(float(partes[0])) 
        distA = int(float(partes[1])) 
        angB = int(float(partes[2])) 
        distB = int(float(partes[3])) 
        return angA, distA, angB, distB 
    except ValueError: 
        return None 
 
# ------------------ Loop lectura ------------------ 
DEBUG_PRINT = True 
 
def leer_serial(): 
    global ultimo_extremo 
 
    raw = ser.readline().decode("utf-8", errors="ignore").strip() 
    if raw: 
        if DEBUG_PRINT: 
            print("RAW:", raw) 
 
        data = parse_linea(raw) 
        if data is not None: 
            angA, distA, angB, distB = data 
 
            # Borrar en extremos del barrido real del servo (0 y 180) 

            if angA == 0 and ultimo_extremo != 0: 
                borrar_puntos() 
                ultimo_extremo = 0 
            elif angA == 180 and ultimo_extremo != 180: 
                borrar_puntos() 
                ultimo_extremo = 180 
 
            # Agujas 
            dibujar_aguja(angA, "A") 
            dibujar_aguja(angB, "B") 
 
            # Etiquetas 
            labA = etiqueta_por_dist(distA) 
            labB = etiqueta_por_dist(distB) 
            info_label.config(text=f"A({angA}°): {labA}   |   B({angB}°): {labB}") 
 
            # Puntos (distancia real) 
            if distA != -1: 
                dibujar_punto(angA, distA) 
            if distB != -1: 
                dibujar_punto(angB, distB) 
 
    root.after(10, leer_serial) 
 
leer_serial() 
root.mainloop() 