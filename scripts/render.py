#!/usr/bin/env python3
"""Render an explicit local shot list through the bundled offline studio.

Python 3.10+ and Playwright with a local Chromium-family browser are required.
The browser context is temporary. No account or local HTTP service is used.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import shutil
import sys
from contextlib import contextmanager

STUDIO = Path(__file__).resolve().parents[1] / "assets" / "studio.html"


def source(path: Path, suffixes: tuple[str, ...]) -> Path:
    path = path.expanduser().resolve(strict=True)
    if not path.is_file() or path.suffix.lower() not in suffixes:
        raise ValueError(f"仅支持本地文件 {', '.join(suffixes)}，请检查 {path.name}")
    return path


@contextmanager
def session(channel: str):
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as exc:
        raise RuntimeError("缺少 playwright。可在独立环境安装，或直接打开 assets/studio.html。") from exc
    with sync_playwright() as engine:
        browser = None
        options = ("chrome", "msedge", "chromium") if channel == "auto" else (channel,)
        for choice in options:
            try:
                browser = engine.chromium.launch(
                    channel=choice, headless=True,
                    args=["--disable-background-networking", "--disable-component-update", "--no-first-run"],
                )
                break
            except Exception:
                continue
        if browser is None:
            raise RuntimeError("未找到可启动的浏览器。请检查 Chrome、Edge 或 Playwright Chromium。")
        try:
            page = browser.new_page(offline=True, accept_downloads=True)
            page.goto(STUDIO.as_uri())
            page.evaluate("window.studioReady")
            yield page
        finally:
            browser.close()


def prepare(page, text, files, music, volume, width):
    # Set the explicit files only. Never read paths named inside an untrusted shot list.
    page.evaluate("() => { $('media').onchange=null; $('music').onchange=null }")
    if files:
        page.set_input_files("#media", files)
        page.evaluate("() => addFiles([...$('media').files])")
    if music:
        page.set_input_files("#music", music)
        page.evaluate("() => setMusic($('music').files[0])")
    page.evaluate("""async ([text, volume, width])=>{
      $('level').value=volume; $('quality').value=width;
      replaceScript(text); await apply()
    }""", [text, volume, width])


def render(opts):
    script = source(opts.plan, (".txt",))
    if script.stat().st_size > 65536:
        raise ValueError("剪辑单需为 64 KB 以内的 UTF-8 文本。")
    text = script.read_text(encoding="utf-8-sig")
    files = [source(p, (".jpg", ".jpeg", ".webp", ".png", ".mp4", ".webm")) for p in opts.media]
    music = source(opts.music, (".mp3", ".wav", ".m4a", ".ogg", ".flac")) if opts.music else None
    if not 0 <= opts.volume <= 100:
        raise ValueError("音乐音量需在 0 到 100 之间。")
    out = opts.out.expanduser().absolute() if opts.out else None
    if out and (out.suffix.lower() != ".mp4" or out.exists() or out.is_symlink()):
        raise ValueError("请给出一个尚不存在的 .mp4 文件名，原文件不会被覆盖。")
    if out and not out.parent.is_dir():
        raise ValueError("请先创建输出目录。")
    width = 1920 if opts.height == 1080 else 1280
    with session(opts.browser) as page:
        prepare(page, text, files, music, opts.volume, width)
        if opts.check:
            return page.evaluate("""()=>({
              shots:plan.takes.length, frames:plan.n, seconds:plan.n/fps,
              layout:themes[plan.style], usesAudio:Boolean(music&&level()||plan.takes.some(t=>t.gain)),
              timing:plan.takes.map(t=>[t.ref,t.at,t.end])
            })""")
        result = page.evaluate("(isPreview)=>exportFilm(isPreview)", not opts.full)
        with page.expect_download(timeout=30000) as event:
            page.locator("#save").click()
        download = event.value
        temp = download.path()
        if not temp or temp.stat().st_size != result["size"]:
            raise RuntimeError("保存前校验失败，导出大小不一致。")
        with temp.open("rb") as src, out.open("xb") as dst:
            shutil.copyfileobj(src, dst)
        result.update(file=out.name, fps=30, seconds=result["frames"] / 30)
        return result


def main():
    parser = argparse.ArgumentParser(description="本机离线导出年会视频。默认只试剪前 12 秒。")
    parser.add_argument("plan", type=Path, help="UTF-8 剪辑单 .txt")
    parser.add_argument("--media", type=Path, nargs="+", default=[], help="按图号依次列出照片或视频")
    parser.add_argument("--music", type=Path, help="可选的本地配乐")
    parser.add_argument("--volume", type=int, default=24, help="配乐音量 0–100，默认 24")
    parser.add_argument("--browser", choices=["auto", "chrome", "msedge", "chromium"], default="auto")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="只检查剪辑单、图号与时长，不写视频")
    mode.add_argument("--full", action="store_true", help="导出整条时间线")
    parser.add_argument("--height", type=int, choices=[720, 1080], default=720, help="全片高度，试剪始终为 720p")
    parser.add_argument("--out", type=Path, help="新的输出文件名 .mp4")
    opts = parser.parse_args()
    if not opts.check and not opts.out:
        parser.error("导出需要 --out 文件名.mp4")
    if opts.check and opts.out:
        parser.error("--check 时不需要 --out")
    if not opts.full and opts.height != 720:
        parser.error("需要 1080p 时请使用 --full --height 1080")
    try:
        result = render(opts)
        print(json.dumps(result, ensure_ascii=False))
    except Exception as exc:
        print("导出未完成。", str(exc).splitlines()[0], file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
