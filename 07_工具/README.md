# 跨平台辅助工具

安装Python与requirements.txt（Pillow）。脚本仅在本仓库写文件，不调用生图模型、GPU、n8n或网络API。dot用自己的内置生图工具，实际能力先自检。

- doctor：检查Pillow和人物、字体文件，不能验证Git授权或生图额度。
- queue：只读50篇状态。
- claim 题号 --worker dot：本地领取，必须提交push才能让别人看见；不自动语义去重。
- new 题号 --worker dot --date YYYY-MM-DD：已领取者建空活稿，不生图。
- render 作品相对目录：读取plan与raw编号PNG，统一排字写final/manifest.json；重排前保留旧版。
- check 作品相对目录：核真实策划与图像观察记录、引用SHA及全部成图，不替代语义/视觉判断。
- mark-candidate 作品相对目录：先check，再将总账标本地候选、未发布。

先把prompts.template.json按真实请求填写并另存prompts.json。review模板的每个criterion改为status/evidence对象且实际审过后才能passed；逐页page/sha256/observation/physical_evidence，逐对from/to/observation。记录plan_sha256与manifest_sha256。完整代码是schema的可执行校验入口。

可运行python 07_工具/test_engine.py检查隔离合成样本；这不代表生成了一期作品或通过了真实审图。
