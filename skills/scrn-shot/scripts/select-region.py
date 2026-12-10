#!/usr/bin/env python3
"""全螢幕橡皮筋框選器：拖曳選取區域，輸出 X,Y,W,H 到 stdout。

- 左鍵拖曳選取、放開確認
- Esc 或右鍵取消（不輸出，exit 1）
- 無 compositor 時以 stipple 淡化背景（不需要透明支援）
"""
import sys
import tkinter as tk


def main() -> int:
    root = tk.Tk()
    root.overrideredirect(True)
    root.attributes("-topmost", True)
    sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
    root.geometry(f"{sw}x{sh}+0+0")

    canvas = tk.Canvas(root, highlightthickness=0, cursor="crosshair", bg="black")
    canvas.pack(fill="both", expand=True)

    state = {"start": None, "rect": None}

    def redraw_dim(_evt=None):
        canvas.delete("dim")
        canvas.create_rectangle(
            0, 0, sw, sh, fill="black", stipple="gray12", outline="", tags="dim")

    def on_press(evt):
        if evt.num != 1:
            root.destroy()
            return
        state["start"] = (evt.x_root, evt.y_root)
        if state["rect"] is not None:
            canvas.delete(state["rect"])
        state["rect"] = canvas.create_rectangle(
            evt.x_root, evt.y_root, evt.x_root, evt.y_root,
            outline="red", width=2)

    def on_motion(evt):
        if state["start"] is None or state["rect"] is None:
            return
        x0, y0 = state["start"]
        canvas.coords(state["rect"], x0, y0, evt.x_root, evt.y_root)

    def on_release(evt):
        if state["start"] is None:
            root.destroy()
            return
        x0, y0 = state["start"]
        x1, y1 = evt.x_root, evt.y_root
        x, y = min(x0, x1), min(y0, y1)
        w, h = abs(x1 - x0), abs(y1 - y0)
        root.destroy()
        if w >= 2 and h >= 2:
            print(f"{x},{y},{w},{h}")

    def on_cancel(evt=None):
        root.destroy()

    canvas.bind("<ButtonPress-1>", on_press)
    canvas.bind("<B1-Motion>", on_motion)
    canvas.bind("<ButtonRelease-1>", on_release)
    canvas.bind("<ButtonPress-3>", on_cancel)
    root.bind("<Escape>", on_cancel)
    root.after(0, redraw_dim)
    root.mainloop()
    return 0


if __name__ == "__main__":
    sys.exit(main())
