状态：candidate_unpublished。DOT-088 八页已创作、排版、逐页实看审图，engine check 通过并已 mark-candidate。抖音未发布；平台手机预览、音乐试听/许可、AI 标识均 pending。本地分支 codex/dot-DOT-088，尚未推送远端（等主对话验证 GitHub 仓库访问后再回传）。

R003（本批，2 次生图，人物参考真实传入，完整提示词与 SHA 见 prompts.json）：
- 第6页返修完成并实看 final/06.png：人物参考 + raw/05.png 场景/锅型参考一并传入；两只长柄小锅在两个灶眼与第5页一致，左锅汤更高更稀、右锅更低更稠，右手勺子只在右锅正上方、汤流垂直滴回右锅，左手放台边。旧图保留 runs/R002-page06.webp 与 runs/R002-page06-before-revision.png，淘汰记录在 prompts.json rejected_attempts。
- 第8页生成并实看 final/08.png：一碗番茄汤在小桌编织隔热垫上，双手从碗侧撤开，合上的青绿笔记本在碗旁，窗边绿植暖光，踏实微笑，符合 plan scene。
- 第3页终审定案：接受左手撒盐图，plan scene 已改写为左手在右碗上方撒盐、右手平放台面左侧，与图一致并记录于 review.json 缺陷 D1。
- prompts.json 的 pages 已整理为第1–8页采用记录（engine check 要求），淘汰尝试移入 rejected_attempts 保留，未删除。
- render 已排版 final/01–08.png + manifest.json；逐页实看 final 大图（文字、脸、手、支撑、相邻页与同物连续性）。第3/5/7页横图为整幅适配、无关键物裁切，下半留白已如实记录于 review.json，未靠裁切遮错。
- review.json 已写真实逐页观察、逐页 SHA、7 组 transitions、8 项 criteria、4 项 defects 关闭证据，绑定当前 plan/manifest SHA。
- engine check 通过（file_and_record_checks_passed），checksums.json 已生成；mark-candidate 成功，总账 DOT-088 与作品状态均为 candidate_unpublished，published=false。

剩余事项：1) 主对话验证 GitHub 访问后推送本分支并确认远端提交；2) 发布前核平台手机预览、音乐试听/许可/music_id、AI 标识与话题；3) 未得到明确指令不发布抖音。
