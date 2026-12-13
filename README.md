# Workout Log

[打开公开看板](https://jusing50a.github.io/workouts/) · [查看同步记录](https://github.com/jusing50a/workouts/actions/workflows/pages.yml)

任何人都能通过链接查看，手机和电脑均无需登录。基于 [zhaohongxuan/workouts](https://github.com/zhaohongxuan/workouts) 和 [running_page](https://github.com/yihong0618/running_page)。

看板显示活动日期、运动类型、运动统计和经过处理的路线。发布前会替换自定义标题、移除心率和精确开始时间、隐藏起终点附近约 500 米的轨迹点，并将其余坐标保留至小数点后三位。部分短路线不会显示。公开数据可供下载，仍能反映常去区域。

完整活动快照在仓库中加密保存。GitHub Actions 在构建时使用仓库密钥解密，只有分享版活动摘要进入 Pages。管理仓库或修改工作流的权限只应交给可信任的协作者。

GitHub Actions 计划在北京时间每天 08:17 和 20:17 增量同步。手动执行 Garmin and Pages 并取消勾选 sync 可仅重新部署。第三方 Garmin 客户端可能遇到限流或交互验证，失败时保留上次发布的看板。
