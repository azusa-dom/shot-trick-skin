# 酒诡皮肤 · shot-trick-skin

一个会对操作作出反应的 Obsidian 角色皮肤：她站在左侧栏的吧台后面，你打字、完成任务、删文件时表情各不相同。附带一套给 macOS 文件夹和 App 换图标的小脚本。

*A character skin for Obsidian: she lives in the sidebar and reacts to what you do. Runs on top of the [Ultra Lobster](https://github.com/ble-ss/Ultra-Lobster) theme. Unofficial fan work: the character art belongs to the makers of the game and is not covered by the MIT license.*

> 非官方的个人同人作品，灵感来自《酒鬼女神的酒诡》。角色图取自游戏官方图，经裁切、抠图和加描边，**版权归游戏方所有，不在 MIT 许可范围内**，请勿商用；权利方如有异议，请开 issue，我会移除。

## 她会做什么

| 操作 | 反应（`plugin/frames/` 里的帧名） |
|---|---|
| 打字 | `chin` |
| 打开文件 | `stand` |
| 完成一个任务 | `drink` → `toast`，吧台多一个杯子 |
| 一篇笔记的任务全部完成（至少 3 个） | `drink` → `raise` ↔ `laugh` |
| 取消完成 | `queasy` → `hold`，收回杯子 |
| 新建 / 重命名 / 删除 | `raise` `laugh` / `laugh` / `shock` `reel` `fall` `legs1` `legs2` `swirl` |
| 保存 / 撤销 / 复制 / 粘贴 | `wink` `bang` / `wince` / `pinch` / `wink` |
| 搜索 / 命令面板 / 设置 | `swirl` / `offer` / `fluster` |
| 戳她 / 3 秒内连戳 5 下 | `fluster` `laugh` / `hold` `spill` `swirl` |
| 3 分钟没有操作 | `nod1` `nod2` → `sleep`，一动就 `shock` 惊醒 |

当天完成满 3、6、10 个任务，待机样子依次变成 `toast`、`drunk`、`dizzy`，第二天清零。动作和时长都写在 [`plugin/main.js`](plugin/main.js) 开头的两张表里。

界面部分：吧台有酒架、吊灯和台面（`plugin/bar/` 里的 SVG 是自己画的），任务框是小酒杯，二级标题是半透明的粉色块，分割线是袖口的缝线。其余按钮外框和装饰都收掉了，空标签页显示完整的图。

## 深色 / 浅色

点吧台的吊灯就能切换，也可以用命令面板里的“切换浅色/深色模式”。两套配色都按散光的阅读需要调过：不用纯黑和纯白，深色版文字后面是压暗的背景图，浅色版是纯色底，行距 1.8，笔画不做细化处理。

| 对比度 | 正文 | 行内代码 | 链接 | 文件列表 |
|---|---|---|---|---|
| 深色 | 11.1（最低 8.1） | 11.1（最低 8.0） | 6.7（最低 4.9） | 8.6（最低 6.2） |
| 浅色 | 13 | 10 | 5.9 | 6.2 |

“最低”指文字落在背景图最亮处。字号跟随 Obsidian 自己的设置，推荐 17。

## 安装

需要桌面版 Obsidian 和 Ultra Lobster 主题。

1. 把 `plugin/` 复制到库里，改名为 `.obsidian/plugins/shot-trick-skin/`。
2. 在设置 → 第三方插件里启用“酒诡皮肤”。

想换成别的角色，替换这些图片即可：`frames/` 里的 27 帧（透明底，画布 728 × 440，人物水平居中、底边贴住画布底部），以及 `bg.webp`（深色空标签页）、`bg-dim.webp`（它的压暗版，铺在文字后面）、`bg-day.webp`（浅色空标签页）。

## 声音

仓库不带声音。想让她出声，在插件文件夹里建一个 `sounds/`，放进以动作命名的音频，例如 `poke.mp3`；同一个动作放多个（`poke.mp3`、`poke2.mp3`）会随机播放，没有文件的动作保持安静。改动后重启插件生效。动作名：`hello open type palette search settings save copy paste undo create rename remove done undone allDone poke overpoke sleep wake`。

游戏官方的[二创规范](https://alliance-arts.co.jp/en/news-detail/2794/)不允许原样转发语音和音效，也不允许解包提取，请勿上传或分享这个文件夹。

## 图片脚本

`art/frames.py` 把白底分镜抠成统一比例的帧并加贴纸描边，裁切坐标对应我自己的素材，换图时要改开头的表。`art/icons.py` 用同一批素材画图标。依赖 `numpy opencv-python scipy pillow`。

## macOS 图标

```bash
cd macos
swiftc -O icon.swift -o icon && mkdir -p icons
./icon get folder icons/_folder.png                   # 文件夹底图
./icon get /Applications/Claude.app icons/_app.png    # 取系统图标外形
python ../art/icons.py                                # 画出 icons/*.png
./character-icons.sh                                  # 换上；加 restore 还原
```

App 更新后会变回原图标，重新运行最后一行即可。`pink-folders.sh` 把 macOS 26 的文件夹染成 `#FF7CA2`，它的 `restore` 写回的是我原来的紫色，用之前请改成自己的颜色。

## 致谢

主题：[Ultra Lobster](https://github.com/ble-ss/Ultra-Lobster)（MIT）。本仓库代码采用 [MIT](LICENSE) 许可，不涵盖角色与图像。
