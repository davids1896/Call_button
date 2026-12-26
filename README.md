# 召唤小狗 · Call Button

一枚放在桌上的 Wi-Fi 按钮。按下椰岛图案的圆盖，把一条短消息送到另一部手机。对方点选回复后，外圈用灯光回应。

**当前阶段为结构打样和交互模拟。** 可以离线试按、查看分解图、打印小样。仓库还没有设备固件，网页不会发送真实通知。灯板尺寸、按键行程和偏心回弹等待实物验证。

![圆形按钮三维预览](hardware/圆形版/外观预览.png)

## 先试一下

下载并解压[项目 ZIP](https://github.com/davids1896/Call_button/archive/refs/heads/main.zip)，或克隆整个仓库。在本地浏览器中打开下列 HTML 文件。GitHub 文件页显示的是源码。

| 入口 | 可以做什么 |
| --- | --- |
| [装配模型](hardware/圆形版/椰岛按钮.html) | 拖动旋转、点按圆盖，切换外观、分解、灯环和底座视图 |
| [按键模拟](demo/按键模拟.html) | 试单击、双击、长按 1.2 秒、回复灯效和断网 |
| [四芯接线](demo/四芯接线.html) | 查看 ATOM Lite 与 Unit Key 的基础接线 |
| [采购与装配](hardware/圆形版/采购与装配.md) | 核对元件型号、淘宝链接、接线、供电和试装顺序 |

## 制作

1. 先按[双模块测试](hardware/双模块测试.md)验证 ATOM Lite 与 Unit Key，用[滑动及透光小样](hardware/圆形版/先试小样/)试导向间隙和白料透光率。
2. 按[接线说明](hardware/圆形版/采购与装配.md#接线)接入 24 位 WS2812 灯环。灯环从主控之前单独分出 5 V 支路，共地。G33 经过 74AHCT125D 和 330 Ω 电阻接灯环 DI。
3. 量实际灯板、青轴键程和插头空间。当前 [STEP 装配草模](hardware/圆形版/Coconut_Isle.step)按灯板外径 86 mm、内径 72 mm 设计，外壳 Ø98 mm、圆盖 Ø78 mm。确认后再打印[五个壳件](hardware/圆形版/试印件/)。
4. 用 [A4 描图纸](hardware/圆形版/先试小样/椰岛描图.html)将椰岛线稿转印到圆盖上。打印时选实际大小，先核对 50 mm 标尺。

![各层装配预览](hardware/圆形版/分解预览.png)

## 从源码生成

已在 Windows、Python 3.12 上验证。预生成文件可直接使用。需要修改尺寸或检查网页时，在仓库根目录的 Python 虚拟环境中运行以下命令。

~~~shell
python -m pip install -r requirements.txt
python -m playwright install chromium
python src/button/round_button.py
python src/button/check.py
python src/check_demo.py
~~~

[参数化建模脚本](src/button/round_button.py)生成 STEP、STL、几何检查记录、3D 网页和描图纸。默认写入 `hardware/圆形版`。用 `--help` 查看参数，首次代入实测值时加 `--out 圆形版-实测` 可保留原版。两项网页测试会更新默认目录的预览图。

## 资料与许可

- [M5Stack 硬件资料](https://github.com/m5stack/M5_Hardware)中的 ATOM Lite、Unit Key 结构 STL 随附 [MIT 许可](hardware/官方尺寸模型/LICENSE-M5Stack.txt)。同目录的两个 STEP 是按标称尺寸建立的占位体。
- 离线查看器内置 [three.js r160](https://github.com/mrdoob/three.js/tree/r160)，附[上游许可](src/button/LICENSE.txt)。
- Wi-Fi 密码、推送令牌和个人配置保存在本地，勿提交到仓库。
