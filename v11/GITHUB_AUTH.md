# 将本地代码接上指定私库
当前证明：公开 Git 能读；目标 HTTPS 非交互请求需要认证，不能据此判断私库有没有创建。CLI 未登录；ChatGPT 应用不可用，Git LFS 本机已检测。未发送远端请求变更或推送。
管理员路径：[OpenAI 官方说明](https://help.openai.com/en/articles/20001497)。网页路径：[GitHub 新建仓库说明](https://docs.github.com/en/repositories/creating-and-managing-repositories/creating-a-new-repository)：若没有目标库，用 xiaoli0412 账号建 mount-fuji-living-world，选 Private，留空初始化，避免一个外部提交和既有本地历史产生冲突。若已存在，等待有权访问再确认分支及可见性。
凭据只走安全的网页登录/授权会话。不要在聊天发 Token，也不要把它写到命令行、工程或日志。
认证后才执行（先核私库与 owner；不要直接强推；下列尚未执行）：
```shell
gh api user --jq .login
gh repo view xiaoli0412/mount-fuji-living-world --json nameWithOwner,isPrivate,defaultBranchRef,url
git remote -v
git remote add origin https://github.com/xiaoli0412/mount-fuji-living-world.git  # 仅在无 origin 时
git fetch origin
git lfs ls-files
git status --short --branch
git push -u origin develop  # 确认远程历史与本地兼容之后
git ls-remote --heads origin
git log -1 --oneline develop
```
先推仅元数据与源码，不传全 .blend、原始照片、限制地理数据、缓存、整段视频。LFS 配额待账户确认。渲染/预览和工程另存不代表仓库发布。
