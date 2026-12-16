# Zenodo 预印本上传与审核

请保留此分支用于审核，无需合并进 main。此文件夹不是 Zenodo 在线草稿。

1. 在自己的浏览器登录 [Zenodo](https://zenodo.org/)，检查 Dashboard 是否已有本论文的记录或草稿。若没有，进入 [New upload](https://zenodo.org/uploads/new)，选择 Publication → Preprint。
2. 如果尚无 DOI，在 DOI 栏选择 No, I need one，再点 Get a DOI now，并保存草稿。预留编号只在正式发布后生效。先不要点击 Publish。
3. [元数据](metadata-draft.json) 给出题名、作者、摘要及关键词，也可下载 [本机填写辅助页](Zenodo.html) 后在浏览器中打开逐项复制。请确认实际发表日期和许可证，勿直接采用默认许可。
4. 核定后只需上传 [主论文](../paper/main.pdf)、[独立附录](../paper/certificate.pdf) 和 [源码与计算证书](source-and-certificate.zip)。如需将预留编号写入论文，请先更新 PDF、元数据和文件校验值。
5. [核验包](verification.zip) 含修改报告、源码差异、AI 披露建议、发布前清单、编译及复算日志。仅供作者审核，勿上传至 Zenodo。系统路径已在日志中缩写。附件校验见 [SHA256SUMS.txt](SHA256SUMS.txt)。

由作者本人确认最终元数据、许可、文件和公开范围，再决定是否在 Zenodo 点击 Publish。GitHub 草稿不需要发布。
