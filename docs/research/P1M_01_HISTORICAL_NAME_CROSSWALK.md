# P1-M 四地样本的跨期地名对接

核查日期 2026-12-01

接续 [P1-L](P1L_01_RESIDENT_POINT_SAMPLE_FRAME.md)。浦城、简阳、万全、番禺四部旧地名录仍按 [P1-J](P1J_01_HISTORICAL_SETTLEMENT_NAMES.md#一普原册悬置记录) 悬置。本轮固定 2023 年的 32 条村委会样本，向 2018 年 10 月末和 2020 年 6 月末的统计名册回查，以检验名称、代码和地理对象之间的对应关系。 [2018 年度原入口的统计局答复](https://www.stats.gov.cn/hd/lyzx/zxgk/202302/t20230215_1905022.html) · [2020 年度统计局答复](https://www.stats.gov.cn/hd/lyzx/zxgk/202302/t20230215_1905280.html)

## 32 条样本的跨期核对

同一县区内，以完整 12 位统计码和村委会名称并查。比对时只去掉“村委会”“村民委员会”机构后缀，原名、码、乡镇和各同名候选全部保留。2023 年名称采用 P1-L 所存的机构全称。下表反映条目的对接情况。实体范围的前后变化另以区划和地方文献核对。 [64 条逐年对照](../../data/p1m_committee_matches.csv) · [国家统计局编制规则](https://www.stats.gov.cn/sj/tjbz/gjtjbz/202302/t20230213_1902741.html)

| 旧版与 2023 年样本对照 | 同码同名 | 同县唯一同名、代码不同 | 同码、名形不同 | 同县多个同名候选 |
| --- | ---: | ---: | ---: | ---: |
| 2018-10-31 | 24 | 6 | 1 | 1 |
| 2020-06-30 | 30 | 0 | 1 | 1 |

- **简阳。** 2018 年全安、金鸡、互利、火烧店、庙山、岩店六条在县内各有一个同名候选，2023 年使用的代码均已见于 2020 年存档。2019 年成都市批复可解释六例的乡镇层级变化。庙山由平窝乡转入石钟镇，档案代码由 `510185204205` 变为 `510185114218`。2020 年人民银行许可公示也载石钟镇庙山村村民委员会。 [成府函〔2019〕129号全文转载](https://www.waizi.org.cn/rule/125533.html) · [人民银行公示第17页第287项](https://chengdu.pbc.gov.cn/chengdu/129320/129341/129346/5497376/4071978/2020081415532456801.pdf#page=17)
- **同码同名也须校核所指。** 2020 年村级初步方案拟将蒲家村和老虎嘴村合并，以老虎嘴村为名。2018 年蒲家、老虎嘴各有村委会代码，到 2020 年蒲家的独立条目退出，老虎嘴继续使用 `510185003203`，上级十里坝街道已称新市街道。同份方案还拟将南河与裕丰合设为裕丰，将炮楼与庙山合设为庙山，将互利与长山合设为互利。四个并入候选的独立名称在 2018 年简阳表中均可定位，在 2020 年表中均未再按村委会独立列载。各村的最终批复和边界仍待查。 [2020 年简阳初步方案转录与统计表](https://www.xzqh.org/html/show/sc/42504.html) · [成府函〔2019〕129号转载](https://www.waizi.org.cn/rule/125533.html)
- **万全。** 2018、2019、2020 年的统计存档把北新屯乡和洗马林镇的两处均记为“庙儿沟村”。2021 年 10 月，北新屯乡 `130708201217` 登记作“东庙儿沟村”，洗马林镇 `130708102215` 登记作“西庙儿沟村”。2023 年沿用两种读数。可证窗口落在 2020 年 6 月末至 2021 年 10 月的统计版本之间，正式更名文件、时间和命名动机待核。 [万全 2019 年表](https://www.xzqh.org/show/china/2019/13/130708.html) · [万全 2021 年表](https://www.xzqh.org/show/china/2021/13/130708.html) · [万全 2023 年表](https://www.xzqh.org/show/china/2023/13/130708.html)
- **番禺沙北村。** 2018、2020 年各有两个同名候选，沙湾镇 `440113118208` 与石楼镇 `440113105200`。番禺区撤镇设街通告的转载文本把沙湾北列入原辖区继续管辖的村委会，沙湾街道预算说明也记 2020 年改制。2023 年沙湾街道一处使用 `440113017208`，石楼镇一处继续使用 `440113105200`。保护名录用“沙湾北村”。 [撤镇设街通告转载](https://www.sohu.com/a/427601855_745029) · [沙湾街道部门预算第11页](https://www.panyu.gov.cn/attachment/6/6765/6765288/7412673.pdf#page=11) · [番禺 2023 年表](https://www.xzqh.org/show/china/2023/44/440113.html) · [广州市民政局沙湾北村](https://mzj.gz.gov.cn/zt/2025/gzxcdmzdd/content/post_10288830.html)
- **番禺厦滘村。** 三个统计年度均把洛浦街道代码 `440113013206` 记为“厦教村民委员会”。广州市民政局 2026 年刊本第 99 条和 2025 年规划许可均使用“厦滘村”。保护名录还追述“下滘”及 1970 年以后改写“厦”的过程。两个来源系统的读数分录。历史改字细节依现刊回溯，统计表“教”字的形成环节待核。 [《广州市地名保护名录》第一辑 PDF 第311页](https://mzj.gz.gov.cn/attachment/8/8065/8065855/10979022.pdf#page=311) · [广州市规划和自然资源局厦滘村项目](https://ghzyj.gz.gov.cn/ywpd/slgsnew/content/post_10336390.html)

三期统计快照内，村委会代码的总数为浦城 286/286/286、简阳 774/308/308、万全 171/171/171、番禺 177/177/177。单位为村委会。2023 年存续样本向前追查的设计无法覆盖所有已经退出名册的旧村委会，比例限于这批抽中的 32 条。 [P1-L 2023 年覆盖表](../../data/p1l_frame_coverage.csv)

## 从建制村名定位居民点

《浦城县志》1994 年版可为浦城入样的 8 条逐项补入驻地和所辖自然村数。7 条的驻地与 2023 年村名核心相合。古楼乡石村村的驻地为“村尾”，县志所列的 16 个自然村中无名为“石村”的条目。同卷又在水北街乡陈源村下列另一处“村尾”。濠村及渭潭各有多个与同一自然村并记的名称，词源、使用时段另待证。县志的辖属和点数限其自身时期。 [浦城 8 条县志记录](../../data/p1m_pucheng_gazette_witnesses.csv) · [县志古楼乡](https://data.fjdsfzw.org.cn/upload/Annals/2011/%E6%B5%A6%E5%9F%8E%E5%8E%BF%E5%BF%97/epub/ops/49.htm) · [县志水北街乡](https://data.fjdsfzw.org.cn/upload/Annals/2011/%E6%B5%A6%E5%9F%8E%E5%8E%BF%E5%BF%97/epub/ops/47.htm)

P1-L 的 8 条农村居民点对照中，浦城叶家山、洋溪可据县志确定为驻地。万全洗马林、宣平堡和番禺岳溪村有按不同层级列载的名形。简阳周家湾、胡家湾的 2018 年版居民点名均含“干石山村”，2018 年统计表把干石山村委会列在同合乡，2020、2023 年表列在三星镇。两处居民点的现行边界对应仍待核。番禺茭塘新村在三期番禺村委会表都未找到同名条目。这里的 2018 年地名信息库年版与 2018 年统计截止日分别引用。自然村全县分母仍缺。 [8 条居民点与建制村的关系](../../data/p1m_resident_committee_links.csv) · [2023 年四川传统村落名录 PDF 第3页](https://www.sc.gov.cn/10462/zfwjts/2023/4/19/c13403fe19a74f578e48d872240968eb/files/%E5%B7%9D%E5%BA%9C%E5%87%BD85%E5%8F%B7%E5%85%AC%E5%BC%80%E7%89%88.pdf#page=3)

## 版本审查和复算

2018 旧入口实查返回 404。村委会及其上级名称取自两个逐年固定的 modood 版本。本轮另读取 cnregion 的年度位标记，四地 2018、2020、2023 年村委会的代码集合与逐年存档全部吻合。cnregion 的代码记录将单一名称和多个年度位标记放在一起。实测 2018、2020 年的两处庙儿沟记录均会显示后来使用的“东”“西”名形，故该载体在本轮仅用于核对代码是否收录。 [cnregion 数据版本](https://github.com/issue9/cnregion/blob/780b206d5f33782d0176bd046e548cc743ea8d82/data/regions.db) · [数据字段说明](https://github.com/issue9/cnregion/blob/780b206d5f33782d0176bd046e548cc743ea8d82/db.go)

将下列四份输入按表中名称放在同一目录。在仓库根目录运行 `python3 -B scripts/audit_p1m_name_links.py <输入目录>`，可用既有的 32 条样本重算 64 条对照记录。

| 文件 | 本次读取的 SHA-256 |
| --- | --- |
| [villages-2018.csv](https://raw.githubusercontent.com/modood/Administrative-divisions-of-China/31aaa3c31dc767a01f8f5e724c795f02f4540437/dist/villages.csv) | `e80724b85776772989cc23e11c25944ad1fbe6208d4c74f6efe6029f692c66fb` |
| [streets-2018.csv](https://raw.githubusercontent.com/modood/Administrative-divisions-of-China/31aaa3c31dc767a01f8f5e724c795f02f4540437/dist/streets.csv) | `8fb6b42d7607427817b20f6b449a8014867671e21aa5553f6b83ac77fed9ff2a` |
| [villages-2020.csv](https://raw.githubusercontent.com/modood/Administrative-divisions-of-China/78b6f36127ff8dc8e6ca3d82e43ab10619b553d2/dist/villages.csv) | `88496171ba04ff48715695738bbaccd801412520a35c601f6aa0f55265e387dd` |
| [streets-2020.csv](https://cdn.jsdelivr.net/gh/modood/Administrative-divisions-of-China@78b6f36127ff8dc8e6ca3d82e43ab10619b553d2/dist/streets.csv) | `aca57484eb5ae08c218e906d890f3f5bdea660a406f1090087f2cde13c0ca3a4` |

2023 年全表与 P1-L 的固定版本相合，摘要为 `31a824829aeef7b472fced6a3f9f8321cbd9fb26661052be98904f9763ec88ce`。cnregion 数据压缩文件摘要为 `3b95b8d2ee5d14db7d0012299f4ff81a760feeab7b6e1d15dcc0c9ca6a64bfb1`。仓库发布研究摘录、方法和定位，完整输入沿各来源链接取得。 [2023 年镜像 CSV](https://raw.githubusercontent.com/modood/Administrative-divisions-of-China/c49d495b40ac73eb1a66f6eeae5f8fd10696f035/dist/villages.csv) · [复算程序](../../scripts/audit_p1m_name_links.py)
