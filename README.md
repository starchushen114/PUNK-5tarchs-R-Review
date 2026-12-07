# Punklorde 资源镜像（自建） 感谢zrurf大佬的付出 仅限学习交流 仅限学习交流 仅限学习交流

Punklorde（朋克洛德）的**自建资源源**，静态 JSON，托管在 GitHub 上通过免费 CDN 分发。

上游仓库 [zrurf/PunklordeAssets](https://github.com/zrurf/PunklordeAssets) 已于 2026-12-04 将
`data/MotionProfile/index.json`、`data/VirtualPath/index.json` 替换为「停止服务」占位，
本仓库的数据取自其上一个提交（`576d5e1bb6`），并补充了 `data/Calendar`，
可作为完整替代源使用。

> 数据版权归原作者所有（[zrurf/PunklordeAssets](https://github.com/zrurf/PunklordeAssets)，作者 Silver Wolf）。
> 本仓库仅作个人学习/离线镜像，**不提供任何担保**，请自行遵守所在地法律法规与学校规定。

## 目录结构

```
data/
├── Calendar/                 # 校历（可选，用于课表/日程）
│   ├── index.json
│   ├── cqupt/*.semester.json
│   └── cuc/*.semester.json
├── MotionProfile/            # 运动预设（"配置"里选的条目）
│   ├── index.json
│   ├── catalog.json
│   └── cqupt/<场地>/<名称>.motion.json
└── VirtualPath/              # 虚拟路径（轨迹点）
    ├── index.json
    ├── catalog.json
    └── cqupt/<场地>/<名称>.path.json
schema/                       # 上游 JSON Schema，供编辑时参考
tools/validate.py             # 提交前校验脚本
```

## 在 Punklorde 里怎么用

**我的 → 通用 → 资源源 → +**

| 字段 | 值 |
|---|---|
| ID | `mirror` |
| URL | `https://cdn.jsdelivr.net/gh/starchushen114/PUNK-5tarchs-R-Review@main` |
| 优先级 | `-1` |
| 启用 | 开 |

> ⚠️ URL **不要以 `/` 结尾**。App 内部是 `'${baseUrl}/data/MotionProfile/index.json'` 直接拼接。
> ⚠️ 优先级填 `-1`：数字越小越优先，确保排在上游那个已停服的默认源前面。

然后 **我的 → 通用 → 下载缓存**，删掉 `data/MotionProfile/index.json` 和
`data/VirtualPath/index.json` 两条旧缓存，再进「重邮智慧体育 → 配置 → 运动预设」即可看到条目。

### 可用的 CDN 镜像

`cdn.jsdelivr.net` 在国内偶有波动，可以**同时添加多条源**（App 会按优先级逐个尝试，
第一个成功的就返回），互为备份：

| baseUrl | 说明 |
|---|---|
| `https://cdn.jsdelivr.net/gh/starchushen114/PUNK-5tarchs-R-Review@main` | 官方 |
| `https://fastly.jsdelivr.net/gh/starchushen114/PUNK-5tarchs-R-Review@main` | Fastly 节点 |
| `https://gcore.jsdelivr.net/gh/starchushen114/PUNK-5tarchs-R-Review@main` | Gcore 节点 |
| `https://testingcf.jsdelivr.net/gh/starchushen114/PUNK-5tarchs-R-Review@main` | Cloudflare 节点 |
| `https://raw.githack.com/starchushen114/PUNK-5tarchs-R-Review/main` | githack |
| `https://cdn.statically.io/gh/starchushen114/PUNK-5tarchs-R-Review/main` | statically |

### 更新数据后怎么让 CDN 立刻生效

`@main` 分支的缓存较长（数十小时）。改完数据有两种办法：

1. 把 URL 里的 `@main` 换成 **commit SHA**（如 `@a1b2c3d`），永久不变、必然是最新的；
2. 访问一次刷新接口：
   `https://purge.jsdelivr.net/gh/starchushen114/PUNK-5tarchs-R-Review@main/data/MotionProfile/index.json`

App 端还要配合**下载缓存**页删除对应 key，或者等 `index.json` 的 1 天 / 轨迹本的 7 天过期。

## 已有数据

| 场地 | 轨迹 | 点数 | 长度 | 单圈 @3.1 m/s | placeCode |
|---|---|---|---|---|---|
| 风华运动场 | 跑道1 | 146 | 413.4 m | ≈2.2 min | `T1001` |
| 风华运动场 | 虚拟路线1 | 144 | 490.5 m | ≈2.6 min | `T1001` |
| 太极运动场 | 跑道2 | 151 | 419.0 m | ≈2.3 min | `T1005` |

三条轨迹均首尾重合（闭合环）。

## 新增一条轨迹

1. 用**高德/腾讯地图**（不要用百度地图，坐标系不同）沿跑道取点，导出经纬度；
2. 写成 `data/VirtualPath/<学校>/<场地>/<名称>.path.json`：

   ```json
   {
     "id": "cqupt:fenghua@myrun",
     "name": "风华运动场:我的路线",
     "description": "",
     "version": 1,
     "coordinate_type": "GCJ02",
     "points": [
       { "lat": 29.532296549479, "lng": 106.607971733941 }
     ]
   }
   ```

3. 在 `data/VirtualPath/index.json` 的 `map` 里登记 `{id, name, path}`；
4. 新建或复用 `data/MotionProfile/<学校>/<场地>/<名称>.motion.json`，在 `data.paths` 里引用上面的 id：

   ```json
   {
     "id": "cqupt:fenghua@myrun",
     "name": "风华运动场:我的路线",
     "version": 1,
     "data": {
       "paths": ["cqupt:fenghua@myrun"],
       "ext": { "placeName": "风华运动场", "placeCode": "T1001" }
     }
   }
   ```

5. 在 `data/MotionProfile/index.json` 与两个 `catalog.json` 里登记；
6. 跑 `python tools/validate.py` 确认没有报错，再提交。

### 必须遵守的三条硬约束

1. **坐标系必须是 GCJ02**。App 的定位是 `CoordinateType.GCJ02`，上传给学校服务端的也是 GCJ02；
   用 WGS84/BD09 取点会整体偏移几百米。
2. **`lat`/`lng` 必须带小数点**（`29.0` 而不是 `29`）。Punklorde 里是
   `json['lat'] as double`，整数会直接抛 `TypeError`。
3. **首尾点要重合**。循环模式下 `points[0]` 和 `points[-1]` 不重合会在接缝处跳变一次。

**文件不能带 UTF-8 BOM**，`tools/validate.py` 会检查。

## 校验

```bash
python tools/validate.py
```

会检查：BOM、JSON 合法性、字段类型、id 一致性、`paths` 引用、`placeCode`、
经纬度范围、整数坐标、闭合性、`catalog.json` 引用越界、校历当前学期是否存在。
