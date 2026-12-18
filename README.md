# 小柄 · 年会视频编导

把散在工作群里的照片、几段现场视频和一句“今年真不容易”，剪成一条同事愿意看完的年终短片。先从一件具体的事开始，试剪 12 秒。觉得方向对，再做全片。

**[下载离线放映室](https://github.com/dbwang1126-max/xiaobing-annual-video-skill/releases/latest/download/studio.html)**　·　**[下载 Skill 安装包](https://github.com/dbwang1126-max/xiaobing-annual-video-skill/releases/latest/download/xiaobing-annual-video-skill.zip)**　·　[复制采访提示词](prompt.txt)　·　[版本与校验值](https://github.com/dbwang1126-max/xiaobing-annual-video-skill/releases/latest)

![年会放映室界面，示例字幕为“那天，我把笔收了回来”](docs/studio.png)

## 我只想做一条视频

1. **先试一下**　下载上面的 `studio.html` 到电脑，双击或用 Chrome、Edge 打开。点「播放」看虚构示例，再点「试剪前 12 秒」和「保存 MP4」。示例是静音字卡，没放任何企业素材。
2. **让 AI 采访你**　选择自己的照片或视频，核对图号，选一种讲法。点击「复制给 AI 的采访提示词」，粘到常用 AI 对话里。提示词不带照片或文件名。按需提供可以分享的信息，比如“图1是三月开业照，拍照的是我”。AI 如果看不到你的图，给它一句图号说明即可。
3. **换成自己的故事**　把 AI 返回的剪辑单贴到网页，点「更新预览」。大合影用「完整」保留两边的人，想听同事说话可用「原片」加现场声。配乐选自己有权使用的文件。先看片头，满意后再选 720p 审核或 1080p 定稿。
4. **带走成片**　点「导出整片 MP4」，检查声音、字幕和图号，再点「保存 MP4」。保存剪辑单并留好原件。关闭网页后需要重新选择素材，文字文件里不含图片和声音。

工作台可离线运行，不需要账号或 API 密钥。AI 采访在你选择的聊天工具中完成，网页不会把资料发给 AI。请先删去不便公开的人名、财务数据与客户信息，再决定向聊天工具提供什么。

## 给有智能体的朋友

下载 [Skill 压缩包](https://github.com/dbwang1126-max/xiaobing-annual-video-skill/releases/latest/download/xiaobing-annual-video-skill.zip)。支持上传技能包的工具按其界面导入。使用本地技能目录时，把解压后含有 `SKILL.md` 的整个 `xiaobing-annual-video-skill` 文件夹放入工具的技能目录，例如 Codex 的 `~/.codex/skills/`，开启新会话。也可以把下面这句话发给能安装技能的智能体。

```text
请从 https://github.com/dbwang1126-max/xiaobing-annual-video-skill 安装根目录的年会视频 Skill。装好先用虚构的交班示例试剪 12 秒，成片保存在本地，告诉我怎么打开。
```

安装后可以这样开场。

> 用 $xiaobing-annual-video-skill 帮我们部门做一条年会大屏视频。我只有几张照片，想谢谢带新人的师傅。你来问我，先让我看看开头。

> 汇报稿和表格我都给你了。请先讲结果，数据对不上就跳过那项。按三月、六月、十一月的顺序做，黑金画风，不加旁白。

> 只将六月那一镜换成图9。保留其他文字、镜头顺序、时长与配乐。

技能负责采访、梳理信息、核对事实和写剪辑单。模型能否读取文档、理解语音或在电脑上执行程序，取决于所用工具的能力与权限。只能聊天时，也可以用 [同一份提示词](prompt.txt) 配合离线页面。

## 一张照片怎么变成一个故事

下面是一段虚构对话。

> **编导**　这张照片里，有什么是外人看不出来的？
>
> **同事**　照片是我拍的。中间那位，是我带出来的第一个店长。
>
> **编导**　你从哪一刻开始觉得，可以放心让他接手了？
>
> **同事**　他第一次排班，我差点把笔接过来。最后，我让他自己排完了。

开头可以用“这张开业照里找不到我”。先让观众在人群里找，再告诉他们，师傅一直站在镜头后面。最后回到那支收回来的笔。

- 5 种讲法可独立搭配 4 种画风。讲法影响采访和镜头编排，画风决定字体、色彩和版面。详见 [采访与编排](references/directing.md)。
- [交班](examples/交班.txt) 和 [成果汇报](examples/成果汇报.txt) 都可以直接导入，无需照片。[三张照片](examples/三张照片.txt) 需要先选图。例子都是虚构的，请按真实情况改写。
- 支持本地照片、短视频、数字镜头、单行字幕、现场原声与一条配乐。横版 16∶9，30 fps，每镜 2–15 秒，最长 180 秒。没有自动配音。视频和声音需浏览器支持相应编解码。具体格式、素材上限与修改方法见 [剪辑单和本地渲染](references/production.md)。

## 在本机跑一个示例

网页本身无需安装依赖。命令行需要 Python 3.10+、Playwright 和本机能编码 H.264 的浏览器。建议在独立的 Python 环境执行。音频导出另需 AAC 编码支持。

```bash
python -m pip install playwright
python scripts/render.py examples/交班.txt --check
python scripts/render.py examples/交班.txt --out opening.mp4
python scripts/render.py examples/成果汇报.txt --full --height 1080 --out report.mp4
python tests/smoke.py
```

输出文件使用新名字，不覆盖已存在的版本。命令行调用与页面相同的本地渲染器。测试使用临时生成的素材，检查输入、预览、导出与网页网络请求。桌面版 Chrome 和 Edge 在 Windows 上跑过实测，其他系统或移动浏览器需自行试片。

## 许可

代码和文档采用 [MIT 许可](LICENSE)。仓库不打包第三方音乐、字体、企业照片或模型，示例使用本机字体。使用自己的素材时请确认授权，内部版和公开版分别检查。
