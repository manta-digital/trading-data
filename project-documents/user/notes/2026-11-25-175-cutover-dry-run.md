# Slice 175 coverage parity cutover 2026-11-25T06:25:13-07:00

Checkout b375d6d4f64ffb58093c01c2d4c927d00bca9cdf; dry run; PASS.

Coverage freshness reads stale while a repair holds the jobs paused.

## Steps

- guards: PASS; both checkout URLs name production database trading
- rollup: PASS; minute_4hour_ohlcv at parity
- before: PASS; minute: exit 1 (at least one window PENDING); daily: exit 1 (at least one window PENDING)
- repair: PASS; minute: repaired (dry run); daily: repaired (dry run)

## Before

- minute: exit 1 (at least one window PENDING): minute_coverage: 21 of 22 windows DONE
  - 2024-12-02 .. 2025-12-01: shortfall 390,100,152
- daily: exit 1 (at least one window PENDING): daily_coverage: 0 of 99 windows DONE
  - 1927-12-26 .. 1928-12-24: shortfall 246
  - 1928-12-24 .. 1929-12-23: shortfall 248
  - 1929-12-23 .. 1930-12-22: shortfall 250
  - 1930-12-22 .. 1931-12-21: shortfall 251
  - 1931-12-21 .. 1932-12-19: shortfall 249
  - 1932-12-19 .. 1933-12-18: shortfall 242
  - 1933-12-18 .. 1934-12-17: shortfall 248
  - 1934-12-17 .. 1935-12-16: shortfall 249
  - 1935-12-16 .. 1936-12-14: shortfall 251
  - 1936-12-14 .. 1937-12-13: shortfall 248
  - 1937-12-13 .. 1938-12-12: shortfall 251
  - 1938-12-12 .. 1939-12-11: shortfall 249
  - 1939-12-11 .. 1940-12-09: shortfall 249
  - 1940-12-09 .. 1941-12-08: shortfall 249
  - 1941-12-08 .. 1942-12-07: shortfall 250
  - 1942-12-07 .. 1943-12-06: shortfall 248
  - 1943-12-06 .. 1944-12-04: shortfall 252
  - 1944-12-04 .. 1945-12-03: shortfall 246
  - 1945-12-03 .. 1946-12-02: shortfall 248
  - 1946-12-02 .. 1947-12-01: shortfall 249
  - 1947-12-01 .. 1948-11-29: shortfall 248
  - 1948-11-29 .. 1949-11-28: shortfall 251
  - 1949-11-28 .. 1950-11-27: shortfall 512
  - 1950-11-27 .. 1951-11-26: shortfall 541
  - 1951-11-26 .. 1952-11-24: shortfall 535
  - 1952-11-24 .. 1953-11-23: shortfall 510
  - 1953-11-23 .. 1954-11-22: shortfall 511
  - 1954-11-22 .. 1955-11-21: shortfall 512
  - 1955-11-21 .. 1956-11-19: shortfall 511
  - 1956-11-19 .. 1957-11-18: shortfall 510
  - 1957-11-18 .. 1958-11-17: shortfall 512
  - 1958-11-17 .. 1959-11-16: shortfall 511
  - 1959-11-16 .. 1960-11-14: shortfall 736
  - 1960-11-14 .. 1961-11-13: shortfall 770
  - 1961-11-13 .. 1962-11-12: shortfall 989
  - 1962-11-12 .. 1963-11-11: shortfall 1,022
  - 1963-11-11 .. 1964-11-09: shortfall 1,020
  - 1964-11-09 .. 1965-11-08: shortfall 1,022
  - 1965-11-08 .. 1966-11-07: shortfall 1,247
  - 1966-11-07 .. 1967-11-06: shortfall 1,282
  - 1967-11-06 .. 1968-11-04: shortfall 1,238
  - 1968-11-04 .. 1969-11-03: shortfall 1,265
  - 1969-11-03 .. 1970-11-02: shortfall 1,497
  - 1970-11-02 .. 1971-11-01: shortfall 1,931
  - 1971-11-01 .. 1972-10-30: shortfall 2,251
  - 1972-10-30 .. 1973-10-29: shortfall 3,167
  - 1973-10-29 .. 1974-10-28: shortfall 3,551
  - 1974-10-28 .. 1975-10-27: shortfall 3,551
  - 1975-10-27 .. 1976-10-25: shortfall 3,870
  - 1976-10-25 .. 1977-10-24: shortfall 4,441
  - 1977-10-24 .. 1978-10-23: shortfall 4,551
  - 1978-10-23 .. 1979-10-22: shortfall 4,549
  - 1979-10-22 .. 1980-10-20: shortfall 6,671
  - 1980-10-20 .. 1981-10-19: shortfall 8,861
  - 1981-10-19 .. 1982-10-18: shortfall 9,595
  - 1982-10-18 .. 1983-10-17: shortfall 10,189
  - 1983-10-17 .. 1984-10-15: shortfall 11,499
  - 1984-10-15 .. 1985-10-14: shortfall 5,490
  - 1985-10-14 .. 1986-10-13: shortfall 5,609
  - 1986-10-13 .. 1987-10-12: shortfall 6,847
  - 1987-10-12 .. 1988-10-10: shortfall 8,578
  - 1988-10-10 .. 1989-10-09: shortfall 9,496
  - 1989-10-09 .. 1990-10-08: shortfall 13,484
  - 1990-10-08 .. 1991-10-07: shortfall 20,389
  - 1991-10-07 .. 1992-10-05: shortfall 23,131
  - 1992-10-05 .. 1993-10-04: shortfall 25,317
  - 1993-10-04 .. 1994-10-03: shortfall 29,349
  - 1994-10-03 .. 1995-10-02: shortfall 32,700
  - 1995-10-02 .. 1996-09-30: shortfall 34,169
  - 1996-09-30 .. 1997-09-29: shortfall 35,278
  - 1997-09-29 .. 1998-09-28: shortfall 35,818
  - 1998-09-28 .. 1999-09-27: shortfall 37,903
  - 1999-09-27 .. 2000-09-25: shortfall 53,114
  - 2000-09-25 .. 2001-09-24: shortfall 62,238
  - 2001-09-24 .. 2002-09-23: shortfall 69,320
  - 2002-09-23 .. 2003-09-22: shortfall 71,037
  - 2003-09-22 .. 2004-09-20: shortfall 70,565
  - 2004-09-20 .. 2005-09-19: shortfall 96,728
  - 2005-09-19 .. 2006-09-18: shortfall 128,644
  - 2006-09-18 .. 2007-09-17: shortfall 133,398
  - 2007-09-17 .. 2008-09-15: shortfall 140,310
  - 2008-09-15 .. 2009-09-14: shortfall 148,150
  - 2009-09-14 .. 2010-09-13: shortfall 156,756
  - 2010-09-13 .. 2011-09-12: shortfall 169,130
  - 2011-09-12 .. 2012-09-10: shortfall 195,852
  - 2012-09-10 .. 2013-09-09: shortfall 197,746
  - 2013-09-09 .. 2014-09-08: shortfall 199,116
  - 2014-09-08 .. 2015-09-07: shortfall 200,648
  - 2015-09-07 .. 2016-09-05: shortfall 200,493
  - 2016-09-05 .. 2017-09-04: shortfall 200,393
  - 2017-09-04 .. 2018-09-03: shortfall 202,580
  - 2018-09-03 .. 2019-09-02: shortfall 204,384
  - 2019-09-02 .. 2020-08-31: shortfall 206,358
  - 2020-08-31 .. 2021-08-30: shortfall 217,161
  - 2021-08-30 .. 2022-08-29: shortfall 221,351
  - 2022-08-29 .. 2023-08-28: shortfall 226,967
  - 2023-08-28 .. 2024-08-26: shortfall 230,700
  - 2024-08-26 .. 2025-08-25: shortfall 232,909
  - 2025-08-25 .. 2025-12-01: shortfall 59,795

## After


## Jobs

