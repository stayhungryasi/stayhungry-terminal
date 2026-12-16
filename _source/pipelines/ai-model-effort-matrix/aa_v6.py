"""AA Intelligence Index v5.0.2 rows, fetched 2026-12-16 from artificialanalysis.ai model pages
(/models/<slug>), every row cross-checked against the leaderboard page (/leaderboards/models): exact match.
fable51 / opus5 are deprecated on AA (not on the leaderboard); their rows come from their model pages only.
bench keys: ii brief auto gdppdf fc tb4 tbsci crit omni hled ; plus cost($/task) out(k tokens) reas(k reasoning tokens) speed(tok/s) e2e(unused) time(s)
tb4 = Terminal-Bench 4.1 (v5.0.2 replaced 4.0; key name kept for compatibility)."""
K = ["ii","brief","auto","gdppdf","fc","tb4","tbsci","crit","omni","hled"]
def mn(x):  # "6.5min" -> seconds
    if isinstance(x, str) and x.endswith("min"): return round(float(x[:-3]) * 60, 1)
    if isinstance(x, str) and x.endswith("s"): return float(x[:-1])
    return x
def R(**kw):
    kw["time"] = mn(kw.get("time"))
    return kw

ROWS = {
 "fable52": {"low": R(ii=54, brief=1559, auto=68.0, gdppdf=26.8, fc=38.4, tb4=54.5, tbsci=53.8, crit=60.0, omni=63, hled=60.8, cost=3.1, out=35.9, reas=16.5, speed=108, e2e=None, time=332.4),
             "medium": R(ii=56, brief=1617, auto=68.8, gdppdf=23.8, fc=41.3, tb4=54.5, tbsci=60.5, crit=61.5, omni=64, hled=66.3, cost=3.8, out=43.1, reas=20.7, speed=107, e2e=None, time=402.4),
             "high": R(ii=62, brief=1672, auto=71.4, gdppdf=21.8, fc=49.1, tb4=60.1, tbsci=70.0, crit=73.0, omni=64, hled=73.8, cost=9.08, out=97.8, reas=58.2, speed=105, e2e=None, time=928.3),
             "xhigh": R(ii=62, brief=1731, auto=74.2, gdppdf=21.4, fc=47.6, tb4=61.6, tbsci=67.6, crit=73.5, omni=65, hled=75.8, cost=14.83, out=161.9, reas=106.4, speed=107, e2e=None, time=1516.2),
             "max": R(ii=65, brief=1776, auto=76.4, gdppdf=24.2, fc=48.8, tb4=61.6, tbsci=73.3, crit=76.5, omni=67, hled=80.2, cost=26.54, out=273.8, reas=192.7, speed=108, e2e=None, time=2545.8)},
 "opus55": {"low": R(ii=35, brief=1276, auto=52.9, gdppdf=25.6, fc=15.8, tb4=31.3, tbsci=24.3, crit=36.0, omni=39, hled=41.7, cost=0.98, out=19.1, reas=6.9, speed=108, e2e=None, time=176.8),
            "medium": R(ii=48, brief=1612, auto=61.2, gdppdf=25.6, fc=33.1, tb4=53.0, tbsci=43.3, crit=54.0, omni=40, hled=51.4, cost=2.45, out=43.8, reas=20.7, speed=106, e2e=None, time=413.9),
            "high": R(ii=52, brief=1675, auto=63.2, gdppdf=28.8, fc=35.9, tb4=56.1, tbsci=49.0, crit=59.5, omni=42, hled=55.6, cost=3.46, out=60.1, reas=31.6, speed=111, e2e=None, time=539.9),
            "xhigh": R(ii=58, brief=1753, auto=65.0, gdppdf=26.6, fc=44.2, tb4=59.6, tbsci=61.9, crit=67.5, omni=43, hled=64.0, cost=6.05, out=103.4, reas=63.8, speed=112, e2e=None, time=921.7),
            "max": R(ii=59, brief=1790, auto=69.5, gdppdf=26.2, fc=46.9, tb4=59.1, tbsci=59.0, crit=68.0, omni=48, hled=67.9, cost=10.04, out=173.3, reas=120.5, speed=112, e2e=None, time=1546.7)},
 "sonnet55": {"low": R(ii=26, brief=1268, auto=49.4, gdppdf=16.0, fc=7.1, tb4=20.2, tbsci=10.5, crit=26.0, omni=20, hled=20.6, cost=0.51, out=20.9, reas=8.6, speed=137, e2e=None, time=151.9),
              "medium": R(ii=31, brief=1433, auto=54.9, gdppdf=20.2, fc=11.0, tb4=30.3, tbsci=16.2, crit=33.5, omni=19, hled=23.8, cost=0.78, out=30.7, reas=14.4, speed=142, e2e=None, time=216.0),
              "high": R(ii=41, brief=1628, auto=59.4, gdppdf=25.2, fc=25.5, tb4=43.9, tbsci=34.3, crit=51.5, omni=19, hled=33.8, cost=1.64, out=58.4, reas=31.7, speed=148, e2e=None, time=394.5),
              "xhigh": R(ii=50, brief=1730, auto=65.5, gdppdf=24.6, fc=35.6, tb4=56.6, tbsci=52.4, crit=57.5, omni=21, hled=44.1, cost=4.09, out=122.2, reas=79.0, speed=145, e2e=None, time=844.6),
              "max": R(ii=55, brief=1804, auto=71.8, gdppdf=25.8, fc=41.9, tb4=65.2, tbsci=53.3, crit=59.0, omni=30, hled=53.3, cost=10.02, out=285.4, reas=206.4, speed=149, e2e=None, time=1912.2)},
 "haiku55": {"low": R(ii=19, brief=1109, auto=22.9, gdppdf=11.2, fc=8.0, tb4=12.6, tbsci=1.9, crit=21.5, omni=2, hled=14.1, cost=0.12, out=28.2, reas=15.3, speed=225, e2e=None, time=125.1),
             "medium": R(ii=25, brief=1361, auto=28.6, gdppdf=15.2, fc=16.1, tb4=15.2, tbsci=7.1, crit=30.5, omni=4, hled=16.8, cost=0.34, out=53.3, reas=32.1, speed=225, e2e=None, time=237.3),
             "high": R(ii=30, brief=1434, auto=33.7, gdppdf=17.2, fc=23.2, tb4=22.7, tbsci=10.0, crit=45.0, omni=5, hled=23.7, cost=0.66, out=88.1, reas=57.5, speed=234, e2e=None, time=376.2),
             "xhigh": R(ii=35, brief=1516, auto=36.0, gdppdf=18.2, fc=29.9, tb4=28.8, tbsci=18.1, crit=47.5, omni=8, hled=28.8, cost=1.09, out=136.2, reas=97.3, speed=241, e2e=None, time=564.4),
             "max": R(ii=37, brief=1567, auto=35.4, gdppdf=20.8, fc=34.9, tb4=33.3, tbsci=20.0, crit=43.5, omni=12, hled=29.6, cost=1.87, out=226.0, reas=172.8, speed=255, e2e=None, time=887.2)},
 "fable51": {"low": R(ii=39, brief=1475, auto=52.2, gdppdf=28.0, fc=22.8, tb4=40.4, tbsci=21.4, crit=49.5, omni=34, hled=37.4, cost=4.47, out=37.8, reas=15.5, speed=89, e2e=None, time=423.9),
             "medium": R(ii=43, brief=1520, auto=54.7, gdppdf=26.8, fc=28.8, tb4=45.5, tbsci=29.0, crit=58.5, omni=36, hled=45.0, cost=5.56, out=48.5, reas=22.4, speed=90, e2e=None, time=539.6),
             "high": R(ii=47, brief=1574, auto=55.3, gdppdf=26.8, fc=30.3, tb4=52.0, tbsci=39.5, crit=62.0, omni=40, hled=50.4, cost=7.54, out=66.0, reas=34.0, speed=89, e2e=None, time=741.1),
             "xhigh": R(ii=50, brief=1644, auto=57.8, gdppdf=26.2, fc=35.5, tb4=55.6, tbsci=40.5, crit=60.0, omni=44, hled=58.8, cost=10.85, out=97.1, reas=55.9, speed=89, e2e=None, time=1093.7),
             "max": R(ii=49, brief=1664, auto=59.4, gdppdf=26.2, fc=31.4, tb4=53.5, tbsci=43.3, crit=52.5, omni=46, hled=60.1, cost=12.99, out=117.9, reas=71.4, speed=88, e2e=None, time=1336.6)},
 "opus5": {"max": R(ii=44, brief=1649, auto=56.6, gdppdf=21.6, fc=31.2, tb4=49.0, tbsci=28.6, crit=50.0, omni=38, hled=44.8, cost=11.82, out=118.1, reas=72.8, speed=81, e2e=None, time=1454.3)},
 "neon": {"low": R(ii=44, brief=1292, auto=76.0, gdppdf=31.4, fc=26.9, tb4=32.8, tbsci=27.1, crit=62.0, omni=48, hled=54.2, cost=0.88, out=21.7, reas=8.9, speed=127, e2e=None, time=171.7),
          "medium": R(ii=55, brief=1517, auto=77.8, gdppdf=32.8, fc=36.9, tb4=55.1, tbsci=54.8, crit=61.5, omni=51, hled=63.6, cost=1.9, out=50.0, reas=23.9, speed=131, e2e=None, time=381.7),
          "high": R(ii=60, brief=1627, auto=79.2, gdppdf=33.4, fc=43.3, tb4=63.6, tbsci=65.7, crit=59.0, omni=54, hled=68.4, cost=3.74, out=90.2, reas=46.3, speed=128, e2e=None, time=704.9),
          "xhigh": R(ii=62, brief=1691, auto=79.3, gdppdf=28.0, fc=44.4, tb4=65.2, tbsci=70.0, crit=60.5, omni=55, hled=71.3, cost=6.44, out=141.6, reas=80.5, speed=112, e2e=None, time=1262.6)},
 "carbon": {"low": R(ii=54, brief=1567, auto=63.5, gdppdf=28.6, fc=29.6, tb4=62.1, tbsci=61.9, crit=65.0, omni=39, hled=61.9, cost=7.19, out=86.2, reas=32.4, speed=78, e2e=None, time=1107.7),
            "medium": R(ii=58, brief=1602, auto=77.6, gdppdf=29.6, fc=39.5, tb4=61.6, tbsci=62.4, crit=69.0, omni=47, hled=67.4, cost=6.59, out=103.0, reas=56.2, speed=83, e2e=None, time=1241.6),
            "high": R(ii=60, brief=1611, auto=77.8, gdppdf=28.4, fc=40.6, tb4=66.2, tbsci=64.8, crit=69.0, omni=54, hled=69.1, cost=7.76, out=122.8, reas=72.2, speed=77, e2e=None, time=1602.7)},
 "hydrogen": {"low": R(ii=27, brief=947, auto=60.5, gdppdf=28.2, fc=9.3, tb4=6.6, tbsci=2.4, crit=48.0, omni=36, hled=32.2, cost=0.37, out=14.1, reas=6.1, speed=179, e2e=None, time=78.6),
              "medium": R(ii=41, brief=1295, auto=72.0, gdppdf=32.8, fc=31.5, tb4=28.3, tbsci=15.2, crit=61.0, omni=42, hled=47.7, cost=0.8, out=39.4, reas=20.6, speed=188, e2e=None, time=209.1),
              "high": R(ii=51, brief=1496, auto=74.4, gdppdf=30.0, fc=36.3, tb4=56.1, tbsci=41.4, crit=61.5, omni=44, hled=54.9, cost=1.87, out=85.0, reas=47.5, speed=194, e2e=None, time=438.3),
              "xhigh": R(ii=54, brief=1563, auto=76.1, gdppdf=27.6, fc=39.0, tb4=55.1, tbsci=49.5, crit=66.0, omni=46, hled=58.8, cost=3.16, out=154.4, reas=96.9, speed=200, e2e=None, time=773.9)},
 "argon": {"medium": R(ii=48, brief=1464, auto=75.8, gdppdf=25.6, fc=25.0, tb4=56.1, tbsci=48.6, crit=53.5, omni=41, hled=42.5, cost=8.63, out=100.4, reas=55.1, speed=66, e2e=None, time=1531.3),
           "high": R(ii=51, brief=1481, auto=77.5, gdppdf=21.8, fc=25.7, tb4=58.1, tbsci=52.9, crit=52.5, omni=46, hled=56.7, cost=7.06, out=116.4, reas=68.3, speed=68, e2e=None, time=1701.4)},
 "musefull": {"max": R(ii=50, brief=1729, auto=71.3, gdppdf=32.6, fc=37.8, tb4=55.6, tbsci=37.1, crit=56.5, omni=31, hled=48.5, cost=None, out=88.5, reas=54.7, speed=None, e2e=None, time=None)},
 "muse": {"high": R(ii=41, brief=1606, auto=67.2, gdppdf=29.2, fc=26.6, tb4=38.4, tbsci=21.9, crit=51.0, omni=24, hled=34.5, cost=4.56, out=67.9, reas=38.7, speed=122, e2e=None, time=558.1),
          "max": R(ii=44, brief=1659, auto=68.1, gdppdf=30.6, fc=27.9, tb4=53.5, tbsci=25.7, crit=50.5, omni=25, hled=39.0, cost=6.95, out=96.1, reas=58.6, speed=126, e2e=None, time=764.3)},
 "ember11": {"max": R(ii=41, brief=1568, auto=71.6, gdppdf=27.4, fc=29.7, tb4=54.0, tbsci=27.1, crit=46.5, omni=7, hled=29.0, cost=0.08, out=95.9, reas=66.8, speed=164, e2e=None, time=586.2)},
 "kimi": {"max": R(ii=47, brief=1664, auto=73.3, gdppdf=31.4, fc=25.5, tb4=68.2, tbsci=34.3, crit=49.5, omni=30, hled=37.3, cost=3.68, out=72.2, reas=44.2, speed=31, e2e=None, time=2341.0)},
 "minimax4": {"low": R(ii=40, brief=1500, auto=67.1, gdppdf=26.2, fc=22.4, tb4=49.5, tbsci=46.7, crit=41.5, omni=-1, hled=29.2, cost=1.32, out=109.0, reas=77.1, speed=78, e2e=None, time=1391.0),
              "medium": R(ii=41, brief=1548, auto=67.3, gdppdf=28.2, fc=28.1, tb4=48.5, tbsci=41.4, crit=42.5, omni=4, hled=31.2, cost=1.43, out=124.1, reas=88.9, speed=77, e2e=None, time=1602.5),
              "high": R(ii=40, brief=1576, auto=69.6, gdppdf=27.0, fc=28.1, tb4=41.9, tbsci=41.0, crit=38.5, omni=4, hled=29.4, cost=1.57, out=132.5, reas=94.1, speed=80, e2e=None, time=1655.1),
              "xhigh": R(ii=42, brief=1587, auto=69.9, gdppdf=27.0, fc=30.1, tb4=44.9, tbsci=41.0, crit=42.5, omni=4, hled=32.5, cost=1.81, out=145.5, reas=104.1, speed=75, e2e=None, time=1950.9),
              "max": R(ii=47, brief=1627, auto=70.6, gdppdf=27.4, fc=32.9, tb4=56.1, tbsci=43.3, crit=49.0, omni=16, hled=43.7, cost=1.74, out=148.7, reas=103.4, speed=79, e2e=None, time=1878.3)},
 "qwen4": {"max": R(ii=43, brief=1679, auto=72.6, gdppdf=26.2, fc=26.5, tb4=47.5, tbsci=23.3, crit=43.0, omni=28, hled=44.9, cost=3.27, out=104.9, reas=68.9, speed=92, e2e=None, time=1145.0)},
 "glm54": {"low": R(ii=31, brief=1482, auto=58.4, gdppdf=14.8, fc=16.2, tb4=33.8, tbsci=15.7, crit=49.0, omni=-5, hled=14.3, cost=2.71, out=44.3, reas=26.5, speed=89, e2e=None, time=500.2),
           "high": R(ii=36, brief=1620, auto=63.0, gdppdf=20.4, fc=24.3, tb4=37.4, tbsci=19.5, crit=45.5, omni=1, hled=25.0, cost=3.3, out=56.2, reas=32.1, speed=92, e2e=None, time=609.1),
           "max": R(ii=42, brief=1652, auto=69.4, gdppdf=21.6, fc=28.2, tb4=46.5, tbsci=24.8, crit=52.0, omni=17, hled=36.9, cost=5.08, out=79.4, reas=47.3, speed=100, e2e=None, time=793.3)},
 "deepseek": {"max": R(ii=41, brief=1636, auto=73.4, gdppdf=22.8, fc=28.4, tb4=53.0, tbsci=30.5, crit=42.0, omni=-1, hled=33.1, cost=0.86, out=207.9, reas=145.9, speed=235, e2e=None, time=884.9)},
 "step5": {"max": R(ii=40, brief=1475, auto=65.5, gdppdf=17.8, fc=25.1, tb4=44.4, tbsci=22.9, crit=47.0, omni=32, hled=43.5, cost=1.48, out=53.2, reas=29.7, speed=127, e2e=None, time=417.4)},
 "ergo": {"max": R(ii=38, brief=1630, auto=69.0, gdppdf=16.2, fc=28.8, tb4=49.0, tbsci=19.5, crit=38.0, omni=19, hled=20.5, cost=1.67, out=141.1, reas=84.1, speed=333, e2e=None, time=423.8)},
 "grok": {"low": R(ii=31, brief=1489, auto=56.7, gdppdf=21.4, fc=21.8, tb4=16.2, tbsci=4.8, crit=43.5, omni=27, hled=18.5, cost=3.72, out=42.7, reas=21.7, speed=99, e2e=None, time=430.3),
          "high": R(ii=35, brief=1625, auto=63.5, gdppdf=23.2, fc=27.5, tb4=24.7, tbsci=9.5, crit=37.0, omni=30, hled=23.6, cost=9.39, out=89.1, reas=58.2, speed=97, e2e=None, time=915.4),
          "xhigh": R(ii=35, brief=1630, auto=65.6, gdppdf=20.0, fc=28.9, tb4=24.2, tbsci=11.4, crit=33.5, omni=31, hled=23.2, cost=12.43, out=104.5, reas=69.4, speed=100, e2e=None, time=1042.1)},
 "hy4": {"max": R(ii=35, brief=1443, auto=65.6, gdppdf=21.6, fc=31.2, tb4=37.9, tbsci=12.9, crit=39.0, omni=5, hled=32.7, cost=1.03, out=78.1, reas=54.6, speed=95, e2e=None, time=820.5)},
 "inkling": {"max": R(ii=31, brief=1527, auto=45.6, gdppdf=25.2, fc=25.4, tb4=13.6, tbsci=5.7, crit=35.0, omni=16, hled=28.7, cost=1.18, out=149.8, reas=88.3, speed=135, e2e=None, time=1110.9)},
 "mimo": {"max": R(ii=30, brief=1508, auto=58.6, gdppdf=19.2, fc=24.0, tb4=35.4, tbsci=5.7, crit=34.0, omni=-4, hled=15.2, cost=0.26, out=121.1, reas=86.3, speed=44, e2e=None, time=2723.8)},
 "minimax": {"max": R(ii=29, brief=1472, auto=72.5, gdppdf=20.8, fc=20.8, tb4=25.8, tbsci=3.3, crit=32.5, omni=-6, hled=28.1, cost=0.49, out=138.4, reas=103.1, speed=136, e2e=None, time=1020.2)},
 "mistral": {"medium": R(ii=23, brief=1186, auto=52.8, gdppdf=16.8, fc=13.3, tb4=22.7, tbsci=3.3, crit=22.5, omni=3, hled=13.9, cost=1.41, out=56.3, reas=35.8, speed=94, e2e=None, time=602.0),
             "high": R(ii=26, brief=1344, auto=57.8, gdppdf=17.6, fc=15.0, tb4=24.7, tbsci=4.3, crit=27.0, omni=5, hled=17.3, cost=2.06, out=82.0, reas=54.5, speed=93, e2e=None, time=883.0)},
}
# leaderboard-only variants (II, cost, time-min) where no per-bench detail was fetched
LB_ONLY = {}
