import numpy as np 
import cv2 

WIDTH = 640
HEIGHT = 480
SIZE = 100
FPS = 30
SECONDS = 5
N_FRAMES = FPS * SECONDS
SPEED = 4 #kare başına kayacak pixel sayısı
NOISE_MAX = 40
OUT_PATH = "data/test_video.mp4"

rng = np.random.default_rng(seed=42) # random number generator

fourcc = cv2.VideoWriter_fourcc(*"mp4v") #videonun hangi codec ile sıkıştırılacağını söyleyen 4lü kod
writer = cv2.VideoWriter(OUT_PATH, fourcc, FPS, (WIDTH, HEIGHT))

if not writer.isOpened():
    raise RuntimeError(f"VideoWriter açılamadı: {OUT_PATH}")

# Initial state
x1 = 0
dx = SPEED
y1 = HEIGHT // 2 - SIZE // 2

for i in range(N_FRAMES):
    frame = rng.integers(0, NOISE_MAX, size=(HEIGHT,WIDTH,3), dtype=np.uint8) #noisy backgroudn

    frame[y1:y1 + SIZE, x1:x1 + SIZE] = 255 # beyaz kare B=G=R=255

    cv2.putText(frame, f"Kare {i}", (10,30), 
                cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2) # her framein kare numarasını yazdırır

    writer.write(frame) #videoya ekle

    x1 += dx
    if x1 <= 0 or x1 + SIZE >= WIDTH:
        dx = -dx
        x1 = max(0, min(x1, WIDTH - SIZE))   # overflow/underflow kontrolü


writer.release()
print(f"{N_FRAMES} kare yazıldı: {OUT_PATH}")