"""Takes SUMO-GUI screenshots during a TraCI run and saves them as a GIF.
SUMO writes a screenshot during the NEXT simulation step, so each frame is collected one step late."""
import os, shutil, time
from PIL import Image, ImageDraw, ImageFont


class Recorder:
    def __init__(self, traci, bounds=(-110, -110, 110, 110), size=(800, 600), every=1, out_width=560):
        self.traci, self.size, self.every, self.out_width = traci, size, every, out_width
        self.tmp = os.path.abspath("results/_frames")
        shutil.rmtree(self.tmp, ignore_errors=True)
        os.makedirs(self.tmp)
        self.frames, self.pending = [], None
        traci.gui.setBoundary("View #0", *bounds)
        try:
            self.font = ImageFont.load_default(size=22)
        except TypeError:                       # older Pillow
            self.font = ImageFont.load_default()

    def _collect(self):
        if self.pending is None:
            return
        path, label = self.pending
        self.pending = None
        for _ in range(200):                    # wait up to 2 s for the file
            if os.path.exists(path) and os.path.getsize(path) > 0:
                break
            time.sleep(0.01)
        else:
            print(f"warning: no screenshot at {path}")
            return
        for _ in range(20):
            try:
                im = Image.open(path).convert("RGB")
                im.load()
                break
            except Exception:
                time.sleep(0.05)
        else:
            return
        draw = ImageDraw.Draw(im)
        draw.rectangle([0, 0, im.width, 34], fill=(0, 0, 0))
        draw.text((8, 4), label, fill=(255, 255, 255), font=self.font)
        h = round(im.height * self.out_width / im.width)
        im = im.resize((self.out_width, h), Image.LANCZOS)
        self.frames.append(im.convert("P", palette=Image.ADAPTIVE, colors=64))

    def snap(self, step, label):
        """Call right after traci.simulationStep()."""
        self._collect()                         # the frame requested one step ago
        if step % self.every:
            return
        path = os.path.join(self.tmp, f"{step:05d}.png")
        self.traci.gui.screenshot("View #0", path, self.size[0], self.size[1])
        self.pending = (path, label)

    def save(self, out, ms=100):
        self._collect()
        if not self.frames:
            print("no frames were captured, so no GIF was saved")
            return
        self.frames[0].save(out, save_all=True, append_images=self.frames[1:],
                            duration=ms, loop=0, optimize=True)
        shutil.rmtree(self.tmp, ignore_errors=True)
        print(f"saved {out}: {len(self.frames)} frames, {os.path.getsize(out) / 1e6:.1f} MB")
