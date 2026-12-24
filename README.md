# 酒诡皮肤 · shot-trick-skin

一个会对操作作出反应的 Obsidian 角色皮肤：她站在左侧栏的吧台后面，你打字、完成任务、删文件时表情各不相同。附带一套给 macOS 文件夹和 App 换图标的小脚本。

*A character skin for Obsidian: she lives in the sidebar and reacts to what you do. Runs on top of the [Ultra Lobster](https://github.com/ble-ss/Ultra-Lobster) theme. Code only, bring your own art.*

> 非官方的个人同人作品，灵感来自《酒鬼女神的酒诡》。角色与图像版权归游戏方所有，**本仓库不含任何角色图**，需要自备图片。

## 她会做什么

| 操作 | 反应（帧名） |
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

界面部分：任务框是小酒杯（完成后倒满），二级标题是磨砂半透明的粉色块，分割线是袖口的缝线，背景图压暗后铺在笔记后面，空标签页显示原图。

## 安装

需要桌面版 Obsidian、Ultra Lobster 主题和深色模式。

1. 把 `plugin/` 复制到库里，改名为 `.obsidian/plugins/shot-trick-skin/`。
2. 在这个文件夹里放入图片：
   - `bg.webp`：背景图。
   - `frames/<帧名>.webp`：上表和待机用到的 27 帧，透明底，画布 728 × 440，人物水平居中、底边贴住画布底部。完整帧名：`smile raise offer toast laugh drunk drink pinch wink bang fluster stand chin spill queasy hold dizzy swirl wince shock reel fall legs1 legs2 nod1 nod2 sleep`
3. 在设置 → 第三方插件里启用“酒诡皮肤”。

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
