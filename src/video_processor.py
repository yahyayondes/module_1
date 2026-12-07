import argparse
import cv2
from pathlib import Path
import csv

class VideoProcessor:
    """Videoyu gri tonlamaya çevirir ve frame istatistiklerini toplar"""    

    def __init__(self, input_path, out_dir, show=False):
        self.input_path = Path(input_path)
        self.out_dir = Path(out_dir)
        self.show = show
        self.cap = None
        self.writer = None

    def open(self):
        self.cap = cv2.VideoCapture(str(self.input_path))
        if not self.cap.isOpened():
            raise RuntimeError(f"Video açılamadı: {self.input_path}")

        self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 30.0 
        self.width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        self.out_dir.mkdir(parents=True, exist_ok=True)

        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        output_video = self.out_dir / "gri.mp4"
        self.writer = cv2.VideoWriter(
            str(output_video), fourcc, self.fps,
            (self.width, self.height),   
            isColor=False,
        )
        if not self.writer.isOpened():
            raise RuntimeError(f"Çıktı videosu açılamadı: {output_video}")


    def process(self):
        stats = []
        frame_no = 0

        while True:
            success, frame = self.cap.read() # başarılı mı? (True/False) ve square döner
            if not success:
                break

            grey = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            self.writer.write(grey)

            stats.append({
                "frame": frame_no,
                "mean": round(float(grey.mean()), 3),
                "std": round(float(grey.std()), 3),
                "min": int(grey.min()),
                "max": int(grey.max()),
            })

            if self.show:
                cv2.imshow("gri", grey)
                # waitKey hem pencereyi günceller hem tuş bekler.
                # 1000/fps ms bekleyince video gerçek hızında oynar. q → çık.
                if cv2.waitKey(int(1000 / self.fps)) & 0xFF == ord("q"):
                    break

            frame_no += 1

        return stats 

    def write_csv(self, stats):
        path = self.out_dir / "stats.csv"

        with open(path, "w", newline="") as f:
            yazici = csv.DictWriter(f, fieldnames=["frame", "mean", "std", "min", "max"])
            yazici.writeheader()
            yazici.writerows(stats)
        return path

    def close(self):
        # Ne olursa olsun kaynakları serbest bırak
        if self.cap is not None:
            self.cap.release()
        if self.writer is not None:
            self.writer.release()
        if self.show:
            cv2.destroyAllWindows()

def main():
    # Komut satırı argümanları: betiği kodu değiştirmeden farklı ayarlarla çalıştırmak için
    parser = argparse.ArgumentParser(description="Videoyu gri tonlamaya çevirir.")
    parser.add_argument("input_path", help="girdi video yolu")
    parser.add_argument("--out_dir", default="cikti", help="çıktı klasörü")
    parser.add_argument("--show", action="store_true", help="kareleri ekranda göster")
    args = parser.parse_args()

    processor = VideoProcessor(args.input_path, args.out_dir, args.show)
    try:
        processor.open()
        stats = processor.process()
        yol = processor.write_csv(stats)
        print(f"{len(stats)} kare işlendi. CSV: {yol}")
    finally:
        # try/finally: arada hata çıksa bile kapat() mutlaka çalışır.
        # Yoksa yarım kalan video dosyası bozuk kalır.
        processor.close()

if __name__ == "__main__":
    main()