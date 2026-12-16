"""OpenAI rows, AA v5.0.2, fetched 2026-12-16 (model pages, cross-checked with the leaderboard)."""
from aa_v6 import R
GROWS = {
 "astra63": {"low": R(ii=43, brief=1168, auto=64.8, gdppdf=33.4, fc=23.3, tb4=48.5, tbsci=41.9, crit=58.0, omni=38, hled=45.9, cost=0.39, out=3.1, reas=0.2, speed=56, e2e=None, time=55.7),
             "medium": R(ii=57, brief=1486, auto=72.3, gdppdf=32.4, fc=44.8, tb4=60.6, tbsci=73.3, crit=66.5, omni=41, hled=56.2, cost=1.01, out=7.9, reas=1.2, speed=59, e2e=None, time=133.8),
             "high": R(ii=61, brief=1644, auto=74.1, gdppdf=32.0, fc=45.0, tb4=64.1, tbsci=78.1, crit=70.5, omni=43, hled=66.0, cost=1.95, out=14.0, reas=3.7, speed=59, e2e=None, time=236.9),
             "xhigh": R(ii=62, brief=1689, auto=74.7, gdppdf=33.2, fc=44.6, tb4=66.7, tbsci=79.0, crit=71.0, omni=45, hled=69.1, cost=2.74, out=20.2, reas=7.3, speed=61, e2e=None, time=329.9),
             "max": R(ii=64, brief=1752, auto=76.2, gdppdf=31.6, fc=48.4, tb4=66.2, tbsci=82.9, crit=72.0, omni=43, hled=73.9, cost=6.13, out=44.6, reas=24.6, speed=61, e2e=None, time=727.5)},
 "sol62": {"low": R(ii=41, brief=1230, auto=63.2, gdppdf=28.6, fc=31.4, tb4=37.9, tbsci=37.1, crit=58.0, omni=25, hled=34.5, cost=0.18, out=6.0, reas=1.3, speed=63, e2e=None, time=94.9),
           "medium": R(ii=52, brief=1492, auto=70.3, gdppdf=29.2, fc=41.4, tb4=53.5, tbsci=60.5, crit=64.0, omni=34, hled=50.7, cost=0.41, out=13.7, reas=4.4, speed=66, e2e=None, time=206.5),
           "high": R(ii=55, brief=1536, auto=69.9, gdppdf=28.8, fc=40.2, tb4=58.1, tbsci=67.6, crit=61.5, omni=38, hled=58.3, cost=0.56, out=20.2, reas=8.1, speed=66, e2e=None, time=305.0),
           "xhigh": R(ii=56, brief=1571, auto=70.6, gdppdf=28.4, fc=42.8, tb4=55.1, tbsci=66.7, crit=62.5, omni=39, hled=61.8, cost=0.65, out=24.3, reas=11.1, speed=67, e2e=None, time=364.8),
           "max": R(ii=57, brief=1608, auto=71.3, gdppdf=30.0, fc=44.4, tb4=60.1, tbsci=67.6, crit=62.5, omni=40, hled=64.0, cost=1.01, out=40.4, reas=22.8, speed=67, e2e=None, time=601.6)},
 "terra61": {"low": R(ii=29, brief=1032, auto=56.2, gdppdf=25.6, fc=24.5, tb4=15.2, tbsci=7.6, crit=50.5, omni=23, hled=24.9, cost=0.07, out=4.4, reas=1.0, speed=61, e2e=None, time=72.7),
             "medium": R(ii=38, brief=1193, auto=57.8, gdppdf=28.4, fc=34.5, tb4=31.8, tbsci=24.8, crit=56.5, omni=27, hled=31.3, cost=0.17, out=10.9, reas=4.1, speed=63, e2e=None, time=173.6),
             "high": R(ii=43, brief=1264, auto=58.5, gdppdf=28.0, fc=37.5, tb4=42.9, tbsci=33.3, crit=61.5, omni=28, hled=35.4, cost=0.26, out=16.7, reas=7.6, speed=65, e2e=None, time=258.8),
             "xhigh": R(ii=45, brief=1332, auto=59.9, gdppdf=26.6, fc=36.9, tb4=46.5, tbsci=41.9, crit=60.5, omni=29, hled=42.3, cost=0.4, out=26.2, reas=14.2, speed=62, e2e=None, time=423.7),
             "max": R(ii=51, brief=1396, auto=60.2, gdppdf=28.6, fc=42.1, tb4=56.6, tbsci=57.6, crit=68.0, omni=30, hled=47.3, cost=0.96, out=59.9, reas=39.4, speed=66, e2e=None, time=913.9)},
 "luna": {"low": R(ii=10, brief=744, auto=12.0, gdppdf=9.0, fc=2.2, tb4=0, tbsci=1.0, crit=9.5, omni=-18, hled=10.2, cost=0.01, out=3.3, reas=0.7, speed=126, e2e=None, time=26.2),
          "medium": R(ii=18, brief=1096, auto=40.5, gdppdf=13.8, fc=12.8, tb4=2.5, tbsci=1.4, crit=27.5, omni=-14, hled=15.1, cost=0.05, out=19.8, reas=11.0, speed=133, e2e=None, time=148.8),
          "high": R(ii=21, brief=1183, auto=47.8, gdppdf=18.2, fc=18.6, tb4=5.1, tbsci=2.9, crit=31.0, omni=-13, hled=15.6, cost=0.08, out=32.8, reas=21.6, speed=139, e2e=None, time=237.1),
          "xhigh": R(ii=23, brief=1233, auto=47.8, gdppdf=18.6, fc=18.4, tb4=8.1, tbsci=5.2, crit=37.0, omni=-13, hled=18.9, cost=0.14, out=43.9, reas=30.0, speed=143, e2e=None, time=307.5),
          "max": R(ii=28, brief=1335, auto=53.2, gdppdf=22.8, fc=25.2, tb4=12.6, tbsci=8.6, crit=42.5, omni=-8, hled=22.2, cost=0.2, out=75.3, reas=57.6, speed=151, e2e=None, time=498.8)},
}
