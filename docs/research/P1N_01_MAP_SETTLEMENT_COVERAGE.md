# P1-N 四地公开地图的居民点收录检验

核查日期 2026-12-01。接续 [P1-L 的同版名录核查](P1L_01_RESIDENT_POINT_SAMPLE_FRAME.md)与 [P1-M 的跨期对接](P1M_01_HISTORICAL_NAME_CROSSWALK.md)。四部一普原册继续沿用 P1-J 的悬置记录。 [一普原册悬置记录](P1J_01_HISTORICAL_SETTLEMENT_NAMES.md#一普原册悬置记录)

四地同一时点的 OpenStreetMap 数据可复算 **368 个有名称的村庄或小聚落节点**。用 2018 年版国家地名信息库的 8 个农村居民点作对照，只有浦城“洋溪”在这两类节点中原名命中。四地地图标签的分布、同名对象及行政层级差异仍需逐地核对。现有数据可比较地图收录情况，自然村名册的完整分母仍缺。 [地图节点名录](../../data/p1n_map_rural_nodes.csv) · [8 条对照](../../data/p1n_resident_point_checks.csv)

## 四地同一时点的读数

通过 Overpass 的历史查询固定 `2023-06-30T23:59:59Z`，即北京时间 7 月 1 日 07:59:59。对四地分别取得 `admin_level=6` 的县区边界关系及外接矩形内全部 `place` 节点，以同一时点的边界裁切。`village`、`hamlet` 为 OpenStreetMap 的聚落标签。名称取 `name`、`name:zh`、`name:zh-Hans` 中实际存在的值，三字段均空的点列入标签总数。按节点 ID 计数，保留同名点。 [Overpass 历史查询说明](https://wiki.openstreetmap.org/wiki/Overpass_API/Overpass_QL#Date) · [village 标签](https://wiki.openstreetmap.org/wiki/Tag:place=village) · [hamlet 标签](https://wiki.openstreetmap.org/wiki/Tag:place=hamlet)

| 县区 | 辖内全部 `place` 节点 | `village` 总数／有名 | `hamlet` 总数／有名 | 两类有名节点 | 官方对照原名命中 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 浦城 | 123 | 73／73 | 26／26 | 99 | 1／2 |
| 简阳 | 94 | 35／34 | 0／0 | 34 | 0／2 |
| 万全 | 210 | 180／180 | 8／8 | 188 | 0／2 |
| 番禺 | 243 | 0／0 | 47／47 | 47 | 0／2 |
| 合计 | 670 | 288／287 | 81／81 | 368 | 1／8 |

四条边界均取得可闭合的几何。浦城、简阳和番禺的地图 `division_code` 与 P1-L 同码，万全地图仍标旧县码 `130729`，2023 年统计码为 `130708`。简阳多边形内可核东部新区的三岔、石板凳、草池、玉成、芦葭等镇街节点。15 个代管镇街的界线尚未逐一与统计辖域套合。 [四地边界与查询](../../data/p1n_map_coverage.csv) · [成都东部新区 15 镇街的机构改革记录](https://ns.cdswbb.gov.cn/html/1/151/161/7314.html) · [2023 年统计辖域说明](P1L_01_RESIDENT_POINT_SAMPLE_FRAME.md#2023-年-6-月末建制村抽样)

## 逐条核查

以 P1-L 实读的地名代码和原名为入口。原名比对限于三个名称字段，另查已知关联名、复合名的末段和带“村”后缀的候选。8 条是指定对照，2018 年版地名库与地图快照相隔数年。命中率只用于复核这 8 条，未命中可以来自名称、对象类别、辖域、时间或收录差异。 [2018 年版原条目和查询状态](../../data/p1l_resident_point_checks.csv)

| 2018 年版农村居民点 | 2023 年地图核查结果 |
| --- | --- |
| 浦城叶家山 | 辖内候选为 `village` 叶山村。县志载叶山村驻叶家山，两份材料的具体地点仍待坐标对照。 [地图节点](https://www.openstreetmap.org/node/9311938750/history) · [县志条目对照](P1M_01_HISTORICAL_NAME_CROSSWALK.md#从建制村名定位居民点) |
| 浦城洋溪 | 县内原名命中一个 `village` 节点。P1-J 另有 1994 年县志村落条目及其回溯词源，地图证据只补足 2023 年的名形。 [地图节点](https://www.openstreetmap.org/node/8237117217/history) · [县志证据 PJ-E014 至 PJ-E017](../../data/p1j_settlement_evidence.csv) |
| 简阳干石山村周家湾、干石山村胡家湾 | 在县界内，两处全名及“周家湾”“胡家湾”均未命中。外接矩形有一个“胡家湾”节点，按县界裁切后排除。 [矩形内的同名节点](https://www.openstreetmap.org/node/5143270186/history) |
| 万全洗马林、宣平堡 | 各有一个加“村”后缀的 `village` 节点。洗马林镇、宣平堡乡的 `town` 节点又分别把“洗马林”“宣平堡”列为别称。需用村落位置校对 2018 年版居民点。 [洗马林村](https://www.openstreetmap.org/node/5102654316/history) · [宣平堡村](https://www.openstreetmap.org/node/5025991948/history) · [洗马林镇](https://www.openstreetmap.org/node/5102654315/history) · [宣平堡乡](https://www.openstreetmap.org/node/5025991949/history) |
| 番禺岳溪村 | `place` 节点未命中。另查同名要素，取得两个 `highway=bus_stop` 节点。“岳溪村”亦见广州规划部门对石楼镇用地的文件。 [公交站点一](https://www.openstreetmap.org/node/8510655114/history) · [公交站点二](https://www.openstreetmap.org/node/8510655115/history) · [广州用地文件](https://ghzyj.gz.gov.cn/ywpd/cxgh/ghxkgsgb/phgbnew/xmysxz/2025/content/post_10810949.html) |
| 番禺茭塘新村 | 只取得 `quarter` 节点“茭塘”“茭塘村”，以及包含这两个节点的 `type=site` 关系“茭塘村”。“茭塘村”见于 2023 年的石楼镇建设公示，新村的具体所指仍待核。 [茭塘](https://www.openstreetmap.org/node/8442108274/history) · [茭塘村](https://www.openstreetmap.org/node/9414358085/history) · [地图关系](https://www.openstreetmap.org/relation/13667418/history) · [2023 年建设公示](https://ghzyj.gz.gov.cn/ywpd/cxgh/ghxkgsgb/xjxxxghnew/content/post_8956277.html) |

万全 `village` 节点中，“西湾村”“庙儿沟村”“刘家沟村”各有两个同名点。同时期统计名册在北新屯乡和洗马林镇分别列“东庙儿沟村”和“西庙儿沟村”。两个地图节点各自对应哪个村委会仍待核。按字串去重会丢失地图中原本可定位的节点。 [庙儿沟节点一](https://www.openstreetmap.org/node/5102694083/history) · [庙儿沟节点二](https://www.openstreetmap.org/node/5106898578/history) · [P1-M 跨期对照](P1M_01_HISTORICAL_NAME_CROSSWALK.md)

## 获取、许可与复算

- 全国地理信息资源目录的 **1∶25 万公众版** 页面可读。目录称整体现势性为 2015 年，列有居民地 `RESP` 与居民地地名 `AGNP` 点图层。自然资源部的 2020 年版平台公告也列有 1∶25 万分幅下载服务。本次直接读取目录所链接的分幅入口返回 HTTP 418，图幅文件、版次对应和具体再使用条款仍待核。对 2018 年版地名库另重试六个 P1-L 原查询网址，均返回 HTTP 403，本轮沿用 P1-L 实读见证。 [1∶25 万目录](https://www.webmap.cn/commres.do?method=result25W) · [分幅入口](https://www.webmap.cn/mapDataAction.do?method=forw&resType=5&storeId=2&fileId=1A5CEBDB34C04A29AAB7E673930498E7) · [自然资源部公告](https://files.ngcc.cn/xwzx/bnyw/202401/t20240110_2108.html)
- 地图输入由公开 Overpass 实例取得，响应记载版本为 `0.7.62.4 2390de5a`。表中 OpenStreetMap 摘录使用 ODbL 1.0，署名 © OpenStreetMap contributors。`.csv` 中保留点 ID、标签、原名称字段、时点、边界关系 ID 和查询网址。查询输出按元素类型及 ID 排序，再以排序键、无多余空白的 UTF-8 JSON 对 `elements` 计算 SHA-256，服务端另附的更新时间不进入摘要。 [公开实例表](https://wiki.openstreetmap.org/wiki/Overpass_API#Public_Overpass_API_instances) · [OpenStreetMap 许可](https://www.openstreetmap.org/copyright) · [复算程序](../../scripts/audit_p1n_map_coverage.py)

在仓库根目录执行以下命令，可按八个固定检索式依次下载原响应并生成三个 CSV。已有输入文件时可省略 `--fetch`。各输入以四地代码和 `-boundary.json` 或 `-nodes.json` 命名。服务忙时，本轮个别请求出现超时，重新请求后取得完整响应。另以整数坐标独立复核四地裁切计数，未发现落在边界边线上的输入节点。补查番禺同名要素用 `nwr["name"~"^(岳溪村|岳溪|茭塘新村|茭塘村|茭塘)$"](22.8604,113.2439,23.0826,113.5701);out center qt;`，沿用同一历史时点。

```sh
python3 scripts/audit_p1n_map_coverage.py /tmp/p1n-input /tmp/p1n-audit --fetch
```
