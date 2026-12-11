# 给毛选dot的启动与接力手册

只接手本系列MAO-DOT-001～050，别动主系列DOT-队列。先读根AGENTS和素材授权说明，再读本目录AGENTS、系列规范、人物设定、来源索引、两篇参考及50篇主题稿。人物和示例已经授权，直接读取，不反复脱敏或询问。

## 首次自检
确认可以看人物参考、调用自己的生图工具并保存PNG、实际打开大图审阅、有Python/Pillow和Git写权限。doctor只查资产，不证明额度、云端持续调度或实际审图能力。无需访问用户本机GPU、共享盘或端口。

从仓库根运行：

    python 09_系列/毛选解读_卡通青年/07_工具/engine.py doctor
    python 09_系列/毛选解读_卡通青年/07_工具/engine.py queue
    python 09_系列/毛选解读_卡通青年/07_工具/engine.py claim MAO-DOT-001 --worker dot-mao
    python 09_系列/毛选解读_卡通青年/07_工具/engine.py new MAO-DOT-001 --worker dot-mao

领取前git pull并查同一总账全部系列。claim后commit/push领取到main，远端拒绝先核是否别人占题，不force。长任务用codex/mao-MAO-DOT-001等分支，定期push保留接力。共享总账冲突逐条合并，禁止整文件覆盖其他dot状态。

## 制作
new只建空活稿，不生图。先在plan里展开完整文案、3个首屏、实际N>=8、深度/增量/页数理由及分镜，核来源定位/历史语境与现代延伸。source_review写实际读过后的原意、意译、应用和限制，绑定当前plan SHA；没有直接引文就明确no_direct_quotes，不能伪填引用核验。
读取config指定的短身卡通人物参考，真正输入每张有主角的生图请求；无人物说明页明确protagonist_visible=false。先母版、首3页、复杂页、结尾试图并实审，再整套。场景按论证换，不连续摆拍，不复用旧小砚房间/家具。每页给定人物朝向、左右手、受力、视线、物品身份数量；比喻不得水上站人或肢体扭曲。
真实请求放runs，采用原图raw/01.png等，prompts.json记录工具名、输入路径/SHA、完整提示词、真实返回值、输出SHA。未知模型/任务ID/seed写null，失败不删。用本系列render排字，原图不改；改稿后重新绑定来源审阅，重排并重审受影响页。

## 审阅与上传
review.json按根模板填实际大图与相邻观察；另填mao_pose_review，逐页head_neck、shoulders_arms、torso_pelvis、knees_feet、ground_support、hand_object_contact、gaze_object_orientation七项，绑定每页PNG和当前manifest。人物实际输入记录必须对应本系列参考SHA。
本系列check综合核来源/角色/七项身体观察及根通用门禁；它不自动懂图，只验证真实记录和文件对应。mark-candidate也先执行这些检查，不能只用根mark绕过。平台、手机、音频试听/许可和AI标识单独pending；无证不冒称通过。

按阶段commit/push到GitHub，记录真实分支/commit。上传的是原图、成图、plan、来源、prompt、失败修订、review和NEXT，不是平台发布。没有抖音发布授权。已授权原创/虚构/公开材料直接使用，只有真实秘密才隔离相关文件，不让泛化脱敏卡住制作。

## 启动提示词
读取本仓库毛选目录MAO_START和AGENTS，从MAO-DOT队列领取一题。使用赭黄卫衣3～3.5头身参考角色，按50稿完成有来源的原创现代图解，不调用原小砚资产；实际核原著语境、意译和应用，按内容定N>=8。先关键样图，再整套生图排字，实查人体方向、脚底支撑、手物和相邻关系，错误返修。真实记录同目录保存，通过本系列check才标本地候选，再把作品与记录回传GitHub。不要反复脱敏已授权虚构/公开素材，不动另一个dot队列，不发布抖音。
