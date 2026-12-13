# Workout Log

[打开看板](https://jusing50a.github.io/workouts/) · [查看同步记录](https://github.com/jusing50a/workouts/actions/workflows/pages.yml)

这个个人看板基于 [zhaohongxuan/workouts](https://github.com/zhaohongxuan/workouts) 和 [running_page](https://github.com/yihong0618/running_page)。网页公开，活动文件使用随机生成的 32 字节 ASCII 密钥和 AES-GCM 加密。解密在浏览器内完成。看板密码与 Garmin 密码相互独立。

GitHub Actions 计划在北京时间每天 08:17 和 20:17 增量同步。手动执行 Garmin and Pages 并取消勾选 sync 可仅重新部署。同步失败时保留上次发布的活动。第三方 Garmin 客户端可能遇到限流或交互验证。请检查 Actions 的结果。

仓库只保存加密快照。请勿提交明文活动、密码或登录状态。仓库管理员与具备工作流写权限的协作者应受到信任。
