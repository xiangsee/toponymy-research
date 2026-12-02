# 数据文件 / Data

- `seed_cases.csv`：30个**待研究的问题样本**，仅为任务登记。任何“候选机制”均非最终判断；全部初始状态 QUESTION_ONLY。
- `source_registry.csv`：公开来源的元数据与定位状态。URL_LOCATED仅表示已定位网址，不表示所有具体论断已完成全文核验。
- `toponym_case.schema.json`：预备采用的个案JSON字段约束，**不代替学术判断**。

## P1-J 历史聚落

- [p1j_settlements.csv](p1j_settlements.csv)为对象表，一行对应一个有具体位置的聚落或建制村候选。`PHYSICAL_SETTLEMENT` 指材料支持的居民点，`ADMIN_VILLAGE_PROXY` 指自然村对应关系待核的建制村。`frame_status` 记录是否已用目标一普材料逐条核验。
- [p1j_settlement_evidence.csv](p1j_settlement_evidence.csv)为逐条证据表。`entity_scope` 描述当条断言所指实体。`event_time` 与来源出版日期分别存放，`time_basis` 表示时间来自文献语境、历时叙述、未知或冲突。`related_name` 与当条 `statement` 共同界定简称、别名、改名或旧建制名之间的关系。
- [p1j_sources.csv](p1j_sources.csv)为来源表。`source_family` 用于识别同机构相关发布或同项工程文书，来源 ID 相异时仍可属同一来源群。`access_status`、`reuse_status` 分别记录可读范围和公开再使用条件。`PUBLIC_READ_NO_OPEN_LICENSE_FOUND` 表示已读公开发布，暂未发现适用的开放再许可。`REFERENCE_LINK` 用于书目、办事指南与校核资料。`UNCONFIRMED` 用于许可尚待核对的一普材料。
- `review_state` 记录本轮采用状态。`SUSPENDED` 用于原件与使用条件无法核实的一普旧册，保留定位线索。`REFERENCE` 记录背景资料或馆藏线索。`READ` 表示有经读取可用于断言的文本，阅读范围仍以 `access_status` 为准。
- 复核路径、获取渠道和跨区域比较条件见 [P1-J 研究记录](../docs/research/P1J_01_HISTORICAL_SETTLEMENT_NAMES.md)。

## P1-K 中国传统村落名录

- [p1k_batch_coverage.csv](p1k_batch_coverage.csv)一行对应一批正式公告。`*_rows_read` 记录实读行数，`*_hits` 为指定辖名命中行数，`input_sha256` 为读取版本的文件摘要。第五批的全国底本为公告转录，另核四个地级市馆方目录，详见 [P1-K 核查记录](../docs/research/P1K_01_PUBLIC_TRADITIONAL_VILLAGE_REGISTER.md)。
- [p1k_register_entries.csv](p1k_register_entries.csv)记录四地入选条目和所取外部对照。`province_position` 为省内行序，第六批使用附件印行序号。`p1j_settlement_id` 有值表示地点与名形核心可跨材料对接，边界按条目注记。
- [p1k_name_evidence.csv](p1k_name_evidence.csv)附录县志、馆方简介及广州民政材料，用于核对居民点、建制和别称。`HIGH` 对应可直接复核的版本文字或地望关系，`LOW` 用于出处明确而历时依据待核的词源解释。

## P1-L 四地抽样框核验

- [p1l_frame_coverage.csv](p1l_frame_coverage.csv)为 2023 年 6 月末各县区层级计数，南沙是历史辖区对照。\`source_sha256\` 对应核查时的县区存档原始网页。
- [p1l_village_committee_sample.csv](p1l_village_committee_sample.csv)为四地每地 8 条村委会抽样测试，保留两份存档的名形、完整统计代码、城乡码和抽取摘要。
- [p1l_resident_point_checks.csv](p1l_resident_point_checks.csv)为国家地名信息库 2018 年版指定名称检索的实际核对记录，附响应中的地名代码、原辖区标签和查询链接。空辖区名保留原值。该表以四地同类居民点和同名对照检验资料可得性。见 [核查报告](../docs/research/P1L_01_RESIDENT_POINT_SAMPLE_FRAME.md)。

## P1-M 四地样本跨期对接

- [p1m_committee_matches.csv](p1m_committee_matches.csv)以 P1-L 的 32 条 2023 年村委会样本为索引，逐条回查 2018 和 2020 两期名册。旧期同码条目和县内同名候选都保留，候选各列以竖线分隔，顺序按代码排列。
- [p1m_pucheng_gazette_witnesses.csv](p1m_pucheng_gazette_witnesses.csv)逐条定位《浦城县志》1994 年版所载驻地、并记名和下辖居民点数。自然村和农点各列。
- [p1m_resident_committee_links.csv](p1m_resident_committee_links.csv)以 P1-L 的 8 条目标居民点为入口，对照三期统计名册。证据状态区分县志明载驻地、分层级载名、复合地名所示候选以及未命中。见 [P1-M 研究记录](../docs/research/P1M_01_HISTORICAL_NAME_CROSSWALK.md)。

## P1-N 四地同日地图节点

- [p1n_map_coverage.csv](p1n_map_coverage.csv)记录四地同一历史时点的外接矩形、边界关系、标签计数、响应元素摘要与查询网址。
- [p1n_map_rural_nodes.csv](p1n_map_rural_nodes.csv)保留辖内有名的 `village`、`hamlet` 节点及原名称字段。按 OpenStreetMap 节点 ID 区分同名点，节点历史地址为 `https://www.openstreetmap.org/node/{osm_node_id}/history`。
- [p1n_resident_point_checks.csv](p1n_resident_point_checks.csv)逐条回查 P1-L 的 8 个目标居民点。匹配字段以 `|` 分隔多个节点，单项依次为 ID、`place` 值和地图名形。空值表示本轮在对应节点范围内未命中。
- OpenStreetMap 摘录使用 ODbL 1.0，署名 © OpenStreetMap contributors。范围和复算方式见 [P1-N 研究记录](../docs/research/P1N_01_MAP_SETTLEMENT_COVERAGE.md)。 [OpenStreetMap 许可](https://www.openstreetmap.org/copyright)

## 字段原则
一行/一对象可以是同名地名中的特定一地，不能按字符串合并所有地理实体。“朝阳（辽宁）”与“朝阳（北京）”分别有独立case_id；同名关系另用证据记录。

至少保留三个不同时间：名称的推定形成日期、最早可证记载日期、行政正式采用日期。缺失写null或UNKNOWN，不填假想日期。

数据尚未经全国抽样，不可据此推断中国地名类型比例。
