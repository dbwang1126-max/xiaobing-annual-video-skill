"""Offline end-to-end smoke test. Needs the same environment as scripts/render.py."""
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import struct
from base64 import b64decode

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from render import session  # noqa: E402


def main(browser="auto"):
    with TemporaryDirectory() as td, session(browser) as page:
        errors, external = [], []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("request", lambda req: external.append(req.url) if req.url.startswith(("https:", "http:")) else None)
        assert page.locator("#summary").inner_text() == "3 镜 · 12 秒"
        # Original test images, no network, no people. Use two very different aspect ratios.
        files = []
        for i, (w, h) in enumerate(((90, 160), (256, 90), (160, 160))):
            data = page.evaluate("""([w,h,i])=>{
              const el=document.createElement('canvas');el.width=w;el.height=h
              const c=el.getContext('2d')
              c.fillStyle=['#364e72','#326454','#ba6935'][i];c.fillRect(0,0,w,h)
              c.fillStyle='#ffdfa2';c.fillRect(w*.1,h*.1,w*.8,h*.15)
              return el.toDataURL().split(',')[1]
            }""", [w, h, i])
            f = Path(td) / f"photo-{i}.png"
            f.write_bytes(b64decode(data))
            files.append(f)
        page.set_input_files("#media", files)
        page.locator("#mediaList button:nth-child(3):enabled").wait_for()
        assert "图1" in page.locator("#script").input_value()
        page.fill("#script", (ROOT / "examples" / "三张照片.txt").read_text(encoding="utf-8"))
        page.click("#apply")
        page.locator("#shots").get_by_text("这张开业照里找不到我").wait_for()
        for theme in ["团队通用", "制造实业", "科技创新", "商务品质"]:
            page.get_by_role("button", name=theme, exact=True).click()
            for direction in ["情感故事", "成果汇报", "时间回顾", "品牌宣传", "个人成长"]:
                page.select_option("#mode", label=direction)
                prompt = page.evaluate("brief()")
                assert theme in prompt and direction in prompt and "photo-" not in prompt
        for width in (390, 1280):
            page.set_viewport_size(dict(width=width, height=900))
            assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        for invalid in ["图4｜缺图", "图1｜集结｜到店｜25", "图1｜本期｜｜｜｜99",
                        "图1｜首日｜｜｜｜3｜完整｜0｜80", "字卡｜甲<乙", "图1｜" + "长"*23]:
            page.fill("#script", invalid)
            page.click("#apply")
            page.locator("#script[aria-invalid=true]").wait_for()
            assert page.locator("#status").get_attribute("class") == "error"
        page.fill("#script", (ROOT / "examples" / "成果汇报.txt").read_text(encoding="utf-8"))
        page.click("#apply")
        page.locator("#shots").get_by_text("去年办完一笔业务").wait_for()
        page.click("#short")
        page.locator("#short:enabled").wait_for(timeout=120000)
        assert page.is_visible("#output"), page.locator("#status").inner_text()
        with page.expect_download(timeout=10000) as result:
            page.click("#save")
        raw = result.value.path().read_bytes()
        assert raw[4:8] == b"ftyp" and b"moov" in raw and b"mdat" in raw
        offset = raw.index(b"mvhd") + 16
        scale, ticks = struct.unpack_from(">II", raw, offset)
        assert scale != 0 and ticks / scale == 12
        assert not errors, errors
        assert not external, external
        print("OK: 20 brief combinations, landscape/portrait, narrow and wide screens, "
              "6 invalid plans, 12-second MP4 download. No HTTP requests.")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "auto")
