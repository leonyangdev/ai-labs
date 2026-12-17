# Redis 学习 Demo（9 大核心类型）

一套最短、能直接跑的 Redis 入门示例。每个文件约 30 行：**代码 + 一行讲命令 + 结尾讲场景**。

## 怎么跑

Redis 服务用 Docker 起（本机已有一个在 6379 端口跑着）：

```bash
docker run -d -p 6379:6379 --name redis redis:8
```

然后用项目环境运行任意一个文件：

```bash
uv run python redis/01_string.py
```

> 每个文件开头都清理了自己用的键，可以反复运行，结果一样。

## 学习顺序

按顺序看，前 5 个是基础，后 4 个是特殊场景类型。

| 文件 | 类型 | 一句话理解 | 典型场景 |
|------|------|-----------|---------|
| 00_basics.py | 通用命令 | 所有类型都能用的操作 | 过期、找键 |
| 01_string.py | String 字符串 | 一个 key 存一个值 | 缓存、计数器、分布式锁 |
| 02_hash.py | Hash 哈希 | 一个 key 存一张表 | 用户信息、购物车 |
| 03_list.py | List 列表 | 两头进出的有序队列 | 消息队列、最新动态 |
| 04_set.py | Set 集合 | 自动去重、能算交并差 | 共同好友、抽奖、标签 |
| 05_zset.py | ZSet 有序集合 | 每个成员带分数,按分排序 | 排行榜、延迟队列 |
| 06_bitmap.py | Bitmap 位图 | 用 1 个 bit 记是/否 | 签到、活跃统计 |
| 07_hyperloglog.py | HyperLogLog | 海量数据去重计数,固定12KB | UV、日活统计 |
| 08_geo.py | Geo 地理位置 | 存经纬度,算距离找附近 | 附近的人、门店 |
| 09_stream.py | Stream 流 | 不丢消息、能确认的队列 | 订单异步处理 |

## 命令词根速查（看懂单词就不用死记）

Redis 命令基本是英文单词拼的,拆开就懂：

| 词根 | 含义 | 出现在 |
|------|------|--------|
| M | Multiple 多个 | MSET/MGET/HMGET |
| H | Hash 哈希 | HSET/HGET/HGETALL |
| L / R | Left 左 / Right 右 | LPUSH/RPUSH/LPOP/RPOP |
| B | Blocking 阻塞 | BLPOP/XREADGROUP 的 BLOCK |
| S | Set 集合 | SADD/SMEMBERS |
| Z | ZSet 有序集合 | ZADD/ZRANGE |
| CARD | Cardinality 基数(元素个数) | SCARD/ZCARD |
| NX / XX | Not eXists 不存在才设 / eXists 存在才设 | SET NX |
| EX / TTL | EXpire 过期 / Time To Live 剩余寿命 | SETEX/TTL |
| INCR / DECR | INCrement 加 / DECrement 减 | INCR/DECRBY |
| BY | 按多少幅度 | INCRBY/ZINCRBY |
| INTER / UNION / DIFF | 交集 / 并集 / 差集 | SINTER/SUNION/SDIFF |
| BIT | 位(0 或 1) | SETBIT/BITCOUNT |
| PF | 发明者 Flajolet 姓氏缩写 | PFADD/PFCOUNT |
| GEO | Geographic 地理 | GEOADD/GEODIST |
| X | Stream 命令前缀 | XADD/XREAD/XACK |
| ACK | acknowledge 确认 | XACK |
| PENDING | 待处理(没确认) | XPENDING |
