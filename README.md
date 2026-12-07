# HLS-101

İTÜ Halaskar İHA takımı yazılım ekibi için hazırlanan oryantasyon yol haritasının **1. Modülü (Temel Çalışma Ortamı)** kapsamında yaptığım çalışma.

Modülün bitirme görevi şuydu: bir sanal ortamda OpenCV kurmak, bir videoyu gri tonlamaya çeviren bir Python betiği yazmak ve aynı betiği Docker içinde de çalıştırmak. Ben bu görevi biraz genişletip küçük bir video işleme hattına çevirdim.

## Ne yaptım?

### 1. Çalışma ortamını kurdum
- Windows üzerinde WSL2 + Ubuntu 24.04 kurdum, GPU'nun WSL içinden göründüğünü doğruladım.
- GitHub'a SSH anahtarıyla bağlandım.
- Docker Engine'i doğrudan WSL2 içine kurdum.
- Proje için ayrı bir Python sanal ortamı (`.venv`) oluşturdum ve kütüphane sürümlerini `requirements.txt` dosyasına sabitledim.

### 2. Kendi test videomu ürettim (`src/video_generator.py`)
Elimde bir uçuş videosu olmadığı için test videosunu NumPy ile kendim oluşturdum:
- Her kare `(480, 640, 3)` boyutunda bir `uint8` dizisi
- Arka plan rastgele gürültü 
- Ekranda sağa sola giden 100×100 beyaz bir kare
- Toplam 150 kare (30 FPS, 5 saniye), `cv2.VideoWriter` ile `.mp4` dosyasına yazılıyor
- `seed` sabit olduğu için her çalıştırmada aynı video çıkıyor

Ham videoyu yanlışlıkla ezmemek için `chmod a-w` ile yazma iznini kaldırdım.

### 3. Videoyu işleyen bir sınıf yazdım (`src/video_processor.py`)
`VideoProcessor` sınıfı:
- Videoyu açıyor, her kareyi gri tonlamaya çevirip `gri.mp4` dosyasına yazıyor
- Her karenin istatistiklerini (ortalama, standart sapma, min, max) `stats.csv` dosyasına kaydediyor
- `--show` verilirse videoyu ekranda gösteriyor (`q` ile çıkılıyor)
- Hata durumunda bile `try/finally` sayesinde dosyaları düzgün kapatıyor

### 4. Aynı betiği Docker'da çalıştırdım
- `python:3.12-slim` tabanlı bir `Dockerfile` yazdım. OpenCV'nin ihtiyaç duyduğu sistem kütüphanelerini (`libgl1`, `libglib2.0-0`) ekledim.
- Kodu imajın içine koydum. Veriyi ve çıktıları ise çalışma anında bind mount ile bağladım; veri klasörü salt okunur (`:ro`).
- Konteyneri kendi kullanıcımla (`--user`) çalıştırdım ki çıktı dosyaları `root`'a ait olmasın.
- Sanal ortamdan ve Docker'dan çıkan iki CSV dosyasını `diff` ile karşılaştırdım. **İkisi birebir aynı çıktı.**

## Nasıl çalıştırılır?

**Sanal ortamda:**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python src/video_generator.py
python src/video_isleyici.py data/test_video.mp4 --out_dir cikti/venv
python src/video_isleyici.py data/test_video.mp4 --out_dir cikti/venv --show
```

**Docker'da:**
```bash
docker build -t hls101:0.1 .
mkdir -p cikti/docker

docker run --rm \
  --user "$(id -u):$(id -g)" \
  -v "$PWD/data:/app/data:ro" \
  -v "$PWD/cikti:/app/cikti" \
  hls101:0.1 data/test_video.mp4 --out_dir cikti/docker
```

**İki ortamı karşılaştırma:**
```bash
diff cikti/venv/stats.csv cikti/docker/stats.csv && echo "AYNI"
```

## Klasör yapısı

```
module_1/
├── src/
│   ├── video_generator.py   # test videosu üretir
│   └── video_isleyici.py    # gri video + CSV istatistik
├── data/                    # ham video (git'e eklenmez)
├── cikti/                   # çıktılar (git'e eklenmez)
├── requirements.txt
├── Dockerfile
└── .dockerignore
```

