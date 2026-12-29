# Global Job Postings · 全球招聘数据集

**104,731,971 条招聘发布记录**，每条保留一个 `job_key`。可以按企业、地点、招聘平台和时间筛选，也可以用按日观测追踪部分岗位何时出现在招聘网站上。

[下载 2026-12-29 版](https://github.com/xiaoyangyyy/global-job-postings/releases/tag/v2026.12.29) · [预览 106 条记录](metadata/postings_sample.csv) · [字段字典](metadata/fields.csv) · [来源与许可](metadata/sources.csv)

主表包含企业招聘系统（ATS）、公共就业服务、招聘网站和历史网页档案。其中 **10,539,082 条**可归入下列 14 个重点 ATS。历史发布和已下架的岗位也会保留。主表行数按广告记录统计，不能解读为当前空缺数或实际招聘人数。

## 从一个平台开始

登录有仓库访问权限的 GitHub 账号，下载 [Greenhouse 主表](https://github.com/xiaoyangyyy/global-job-postings/releases/download/v2026.12.29/postings-ats-greenhouse.zip)（约 41 MB），解压到工作目录。用 [DuckDB](https://duckdb.org/) 直接查询 Parquet 文件。

```sql
SELECT title, company, location, country_code, posted_date, url
FROM read_parquet('postings/ats/greenhouse/*.parquet')
WHERE company IS NOT NULL AND posted_date IS NOT NULL
ORDER BY posted_date DESC, job_key
LIMIT 20;
```

选取研究样本前，可以先看 [各平台的字段完整度](metadata/postings_ats_nonnull.csv) 和 [各平台的国家及地区分布](metadata/postings_ats_by_country.csv)。

## 获取完整数据

主分支存放样本、数据字典、来源记录和下载工具。**完整 Parquet 文件位于 [Releases](https://github.com/xiaoyangyyy/global-job-postings/releases/tag/v2026.12.29)**。GitHub 自动生成的 `Source code` 压缩包仅包含仓库文件。

需要 Python 3.9 以上版本和已登录的 [GitHub CLI](https://cli.github.com/)。下载脚本仅使用 Python 标准库，通过 `gh` 获取当前版本的附件。

```bash
gh repo clone xiaoyangyyy/global-job-postings
cd global-job-postings
python download.py all
```

也可以按需要选择以下任一命令。

| 需要的数据 | 命令 | 解压后大小 |
| --- | --- | ---: |
| 全部三张表和元数据 | `python download.py all` | 8.01 GB |
| 完整岗位主表 | `python download.py postings` | 5.37 GB |
| 仅 14 个重点 ATS 的主表 | `python download.py ats` | 599 MB |
| 仅 Workday 的主表 | `python download.py ats --source workday` | 320 MB |
| 主表中其他来源的记录 | `python download.py other` | 4.77 GB |
| 按日观测 | `python download.py daily` | 1.04 GB |
| 仅 Greenhouse 按日观测 | `python download.py daily --source greenhouse` | 274 MB |
| 历史链接线索 | `python download.py links` | 1.59 GB |

- 默认解压到仓库根目录。可用 `--out data` 指定目录，查询时将下文路径相应加上 `data/`。完整下载建议预留至少 9 GB 空间。
- `--list` 只列出所选文件包。脚本逐包下载，先比对 ZIP 的 SHA-256，再逐文件校验。中断后重跑同一命令即可跳过已校验的文件。若已有文件内容不符，脚本会停止并提示路径。
- 手动下载时，从 [分包清单](packages.csv) 选择所需 ZIP，解压到同一根目录，保留子目录。多包来源的每个 ZIP 均可独立解压，完整读取该来源需要下载所有编号。`metadata.zip` 与仓库的 `metadata/` 内容一致。
- 可用 `python download.py all --verify-only` 离线校验全部 293 个文件。只下载部分时，使用对应的选择参数，例如 `python download.py ats --source greenhouse --verify-only`。另有 [压缩包校验值](SHA256SUMS) 和 [逐文件清单](members.csv)。

## 三张表如何关联

| 表及相对路径 | 行数 | 文件数 | 一行代表什么 |
| --- | ---: | ---: | --- |
| `postings/**/*.parquet` | 104,731,971 | 118 | 一个归并后的招聘发布键 `job_key` |
| `ats_daily/**/*.parquet` | 129,175,320 | 78 | 一个 `job_key` 在一个 `observed_on` 日期的观测 |
| `archive_links/*.parquet` | 41,299,419 | 58 | 一条按 `link_key` 归并的历史招聘链接线索 |

**按日观测和历史链接没有加进主表行数。** 按日表来自 8 个系统，含 4,147,682 个岗位键。2026 年 4 月 17 日至 12 月 27 日之间共有 225 个实际观测日，平台覆盖不同且存在空档。缺少某天的记录不能证明企业已停止招聘。历史链接来自 128 批 Common Crawl 索引，`link_key` 与 `job_key` 没有直接对应关系。

主表提供 `ats_first_observed`、`ats_last_observed` 和 `ats_observed_days`。只需首末观测日时，直接使用这三列即可。需要逐日分析时再查按日表。参见 [DuckDB 查询示例](examples.sql)、[各平台日期覆盖](metadata/ats_coverage.csv) 和 [每日记录数](metadata/ats_days.csv)。

## 14 个重点招聘系统

`postings/ats/` 与 `postings/other/` 共同组成主表。以下每行的下载链接只含该平台的主表记录。按日观测另行下载。

| 平台 | 主表记录 | 按日观测 | 主表 ZIP |
| --- | ---: | ---: | --- |
| Workday | 4,757,462 | 47,358,177 | [第 1 包](https://github.com/xiaoyangyyy/global-job-postings/releases/download/v2026.12.29/postings-ats-workday-01.zip) · [第 2 包](https://github.com/xiaoyangyyy/global-job-postings/releases/download/v2026.12.29/postings-ats-workday-02.zip) · [第 3 包](https://github.com/xiaoyangyyy/global-job-postings/releases/download/v2026.12.29/postings-ats-workday-03.zip) |
| SmartRecruiters | 1,552,655 | 21,414,766 | [下载](https://github.com/xiaoyangyyy/global-job-postings/releases/download/v2026.12.29/postings-ats-smartrecruiters.zip) |
| Greenhouse | 935,117 | 35,278,703 | [下载](https://github.com/xiaoyangyyy/global-job-postings/releases/download/v2026.12.29/postings-ats-greenhouse.zip) |
| iCIMS | 925,856 | — | [下载](https://github.com/xiaoyangyyy/global-job-postings/releases/download/v2026.12.29/postings-ats-icims.zip) |
| SAP SuccessFactors | 604,013 | — | [下载](https://github.com/xiaoyangyyy/global-job-postings/releases/download/v2026.12.29/postings-ats-successfactors.zip) |
| Lever | 339,873 | 10,131,504 | [下载](https://github.com/xiaoyangyyy/global-job-postings/releases/download/v2026.12.29/postings-ats-lever.zip) |
| Teamtailor | 244,931 | — | [下载](https://github.com/xiaoyangyyy/global-job-postings/releases/download/v2026.12.29/postings-ats-teamtailor.zip) |
| Ashby | 243,837 | 13,045,328 | [下载](https://github.com/xiaoyangyyy/global-job-postings/releases/download/v2026.12.29/postings-ats-ashby.zip) |
| BambooHR | 240,250 | — | [下载](https://github.com/xiaoyangyyy/global-job-postings/releases/download/v2026.12.29/postings-ats-bamboohr.zip) |
| Workable | 219,811 | 214,802 | [下载](https://github.com/xiaoyangyyy/global-job-postings/releases/download/v2026.12.29/postings-ats-workable.zip) |
| Recruitee | 157,847 | — | [下载](https://github.com/xiaoyangyyy/global-job-postings/releases/download/v2026.12.29/postings-ats-recruitee.zip) |
| Personio | 131,056 | — | [下载](https://github.com/xiaoyangyyy/global-job-postings/releases/download/v2026.12.29/postings-ats-personio.zip) |
| Oracle Taleo | 103,970 | — | [下载](https://github.com/xiaoyangyyy/global-job-postings/releases/download/v2026.12.29/postings-ats-taleo.zip) |
| Pinpoint | 82,404 | — | [下载](https://github.com/xiaoyangyyy/global-job-postings/releases/download/v2026.12.29/postings-ats-pinpoint.zip) |

其中 10,324,824 条由来源平台标签识别，214,258 条由平台域名或链接域名识别。只看来源明确标注的平台，可筛选 `ats14_basis = 'platform'`。域名识别描述的是公开页面的归属，不能证明企业内部使用了哪个系统。

本次从 9 个系统的 30,900 个招聘板取得了公开职位，其他记录来自档案和公开数据集。Workday、SAP SuccessFactors、Oracle Taleo、iCIMS 和 BambooHR 采用归档来源。按日表还包含 Gem 和 Rippling。表中的“—”表示该平台在本版没有按日档案。

## 字段覆盖与研究限制

主表共 32 个字段，保留职位原文标题、招聘方、工作地点、雇佣类型、工作方式、日期、薪资、网址和来源信息。未收录职位描述正文、简历或投递材料。

| 字段 | 有值的记录数 | 占主表 |
| --- | ---: | ---: |
| 职位标题 | 104,731,971 | 100% |
| 工作地点 | 97,740,427 | 93.32% |
| 招聘方名称或机构代码 | 89,251,002 | 85.22% |
| 国家或地区代码 | 88,222,067 | 84.24% |
| 来源网址 | 77,505,030 | 74.00% |
| 职位日期 | 76,124,933 | 72.69% |
| 至少一个薪资金额 | 17,766,604 | 16.96% |

- **时间**　可用的 `posted_date` 从 1990 年到 2026 年，早期记录很少。日期可能是发布、开放申请、录入或更新日期，含义见 `posted_date_basis`。`web_archive_year` 是网页档案批次年份。两者不宜混用。
- **地域**　有值的记录中出现了 249 个国家或地区代码。其中 60,993,281 条记录的国家码来自来源字段，其他通过地点文字或地名表等推断。请结合 `country_basis` 使用。美国约占主表的 33.6%，各地区的样本量受来源覆盖影响。
- **招聘方与薪资**　招聘方可能是中介、名录匹配结果或机构代码，见 `company_basis`。金额沿用原币种及薪资周期，跨地区比较前应先检查 `salary_currency` 和 `salary_period`。
- **标识与去重**　优先根据平台、企业招聘站范围及职位编号识别同一发布。对相同网址和标题，还核对职位编号、招聘方、地点或日期。缺少稳定编号时按可用字段归并。跨平台转载仍可能分列，同一企业重复发布的同名岗位也可能合并。`posting_id_basis` 区分来源参考号、归档行号和生成的指纹。`job_key` 是无符号 64 位整数，导入电子表格时请按文本读取，避免精度丢失。

## 来源、合并与校验

本版以 162,068,809 条候选记录为起点，筛除 5,082,832 条不符合清洗条件的记录。156,985,977 条候选记录按岗位键归并，合并了 52,254,006 条重叠记录，最终保留 **104,731,971** 条。按日档案已提前按岗位归并，不应再加到候选总数。

主表中 `provider` 表示选中的来源，`sources` 以 `|` 分隔匹配到的来源代码，`source_part` 可追溯到采集批次。主表岗位键已做全量唯一性校验，按日表中的岗位键均可关联到主表。254 个数据分片的行数、字节数与 SHA-256 见 [文件清单](metadata/files.csv)。

[来源目录](metadata/sources.csv) · [平台访问方式与再发布条件](metadata/ats_access.csv) · [分批合并统计](metadata/merge_by_batch.csv) · [跨来源匹配依据](metadata/linked_postings.csv) · [地名及名录来源](metadata/lookup_sources.csv) · [分字段完整度](metadata/postings_nonnull.csv)

此版本保存在私有仓库。`ats_access.csv` 中的本地整理说明记录采集时的状态。各来源有独立的授权和署名条件，未确认整库具有统一再发布许可。对外共享、商业使用或重新刊登前，请逐项核对来源条款。
