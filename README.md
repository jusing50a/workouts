# Workout Log

[打开公开看板](https://jusing50a.github.io/workouts/) · [查看同步记录](https://github.com/jusing50a/workouts/actions/workflows/pages.yml)

任何人都能通过链接查看，手机和电脑均无需登录。基于 [zhaohongxuan/workouts](https://github.com/zhaohongxuan/workouts) 和 [running_page](https://github.com/yihong0618/running_page)。

看板公开显示原始活动名称、出发时间、平均心率和同步记录中的完整路线。所有访客都能下载活动数据。后续新增活动按相同方式发布。

GitHub Actions 在构建时解密仓库中的活动快照，原样发布到 Pages。Garmin 登录凭据仅用于同步，不会写入网站。

GitHub Actions 计划在北京时间每天 08:17 和 20:17 增量同步。手动执行 Garmin and Pages 并取消勾选 sync 可仅重新部署。第三方 Garmin 客户端可能遇到限流或交互验证，失败时保留上次发布的看板。
