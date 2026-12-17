"""
第 8 课 Geo 地理位置 —— 存经纬度,算距离、找附近
运行: uv run python redis/08_geo.py
"""
import redis

r = redis.Redis(host="localhost", port=6379, decode_responses=True)
r.delete("shops")  # 清理本课键,保证可重复运行

# GEOADD = 添加地点。注意顺序:先经度(-180~180),再纬度(-85~85),最后名字
r.geoadd("shops", (116.397, 39.908, "王府井店"))  # 北京
r.geoadd("shops", (116.487, 39.921, "国贸店"))
r.geoadd("shops", (121.473, 31.230, "上海店"))

# GEODIST = 两点距离,可指定单位 m(米)/km(千米)/mi(英里)/ft(英尺)
print("王府井->国贸距离:", r.geodist("shops", "王府井店", "国贸店", unit="km"), "km")

# GEOPOS = 取坐标; GEOHASH = 取地理编码字符串
print("王府井坐标:", r.geopos("shops", "王府井店"))

# GEOSEARCH = 搜附近的点。以某成员为圆心,半径 10km 内的店
near = r.geosearch("shops", member="王府井店", radius=10, unit="km")
print("王府井 10km 内:", near)

# ==================== 用在哪(场景讲透) ====================
# 场景:附近的人、附近的门店、打车找附近司机、外卖配送范围。
#   问题:要在几万个地点里快速找出「我附近 3 公里内的」。
#   解法:Geo 内部其实用 ZSet 实现(把位置编码成分数),查找极快。
#   怎么做:
#     geoadd('shops', 经度, 纬度, '店名')          -> 存地点
#     geosearch('shops', member='我', radius=3, unit='km') -> 找我附近 3km 的
#     geodist('shops', 'A', 'B', unit='km')         -> 算两点距离
#   坑:经纬度顺序别写反!是「经度在前、纬度在后」,
#       北京大约是 经度116、纬度39,中国经度都在 73~135 之间。
#   注意:Geo 没有删除命令,因为它底层是 ZSet,用 zrem('shops','店名') 删。

print("\n词根: GEO=Geographic地理  ADD=添加  DIST=Distance距离  POS=Position位置  SEARCH=搜索")
