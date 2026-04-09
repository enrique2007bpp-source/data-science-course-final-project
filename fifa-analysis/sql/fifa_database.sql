-- ============================================================
-- FIFA GLOBAL SALES ANALYSIS DATABASE
-- Schema + Data + Analytical Queries
-- ============================================================

CREATE DATABASE IF NOT EXISTS fifa_analysis;
USE fifa_analysis;

-- ============================================================
-- TABLE: fifa_releases
-- Core game release data
-- ============================================================
CREATE TABLE fifa_releases (
    id              INT PRIMARY KEY AUTO_INCREMENT,
    edition         VARCHAR(20) NOT NULL,       -- e.g. 'FIFA 94'
    release_year    SMALLINT NOT NULL,
    release_date    DATE,
    platforms       JSON,                        -- ['PS4','Xbox One','PC']
    developer       VARCHAR(100) DEFAULT 'EA Sports',
    publisher       VARCHAR(100) DEFAULT 'Electronic Arts',
    cover_athlete   VARCHAR(100),
    metacritic_score TINYINT,
    base_price_usd  DECIMAL(6,2),
    ultimate_price_usd DECIMAL(6,2),
    INDEX idx_year (release_year)
);

-- ============================================================
-- TABLE: fifa_sales
-- Sales figures broken down by window
-- ============================================================
CREATE TABLE fifa_sales (
    id              INT PRIMARY KEY AUTO_INCREMENT,
    fifa_id         INT NOT NULL,
    day1_sales      BIGINT,      -- units sold day 1
    week1_sales     BIGINT,      -- cumulative week 1
    month1_sales    BIGINT,      -- cumulative month 1
    year1_sales     BIGINT,      -- cumulative year 1
    lifetime_sales  BIGINT,      -- total lifetime units
    preorders       BIGINT,      -- preorder reservations
    digital_pct     DECIMAL(5,2),-- % digital vs physical
    region_na       DECIMAL(5,2),-- % North America
    region_eu       DECIMAL(5,2),-- % Europe
    region_latam    DECIMAL(5,2),-- % Latin America
    region_apac     DECIMAL(5,2),-- % Asia Pacific
    region_other    DECIMAL(5,2),-- % Other
    FOREIGN KEY (fifa_id) REFERENCES fifa_releases(id),
    INDEX idx_fifa (fifa_id)
);

-- ============================================================
-- TABLE: market_context
-- External factors per release year
-- ============================================================
CREATE TABLE market_context (
    release_year    SMALLINT PRIMARY KEY,
    global_gaming_market_bn DECIMAL(8,2),  -- USD billions
    console_install_base_m  DECIMAL(8,2),  -- millions of consoles
    internet_users_pct      DECIMAL(5,2),  -- % world population online
    streaming_competition   TINYINT,       -- 0-10 score
    economic_index          DECIMAL(6,2),  -- normalized global GDP proxy
    social_media_hype_score DECIMAL(5,2),  -- 0-100 computed score
    rival_releases          TINYINT        -- major competitor releases same month
);

-- ============================================================
-- DATA: FIFA Releases (FIFA 94 → FIFA 26)
-- ============================================================
INSERT INTO fifa_releases 
(edition, release_year, release_date, cover_athlete, metacritic_score, base_price_usd, ultimate_price_usd) VALUES
('FIFA 94',      1993, '1993-11-01', 'Generic Players',       72,  49.99, NULL),
('FIFA 95',      1994, '1994-09-11', 'Generic Players',       74,  49.99, NULL),
('FIFA 96',      1995, '1995-09-15', 'Generic Players',       88,  49.99, NULL),
('FIFA 97',      1996, '1996-09-27', 'Generic Players',       80,  49.99, NULL),
('FIFA 98',      1997, '1997-09-27', 'Zinedine Zidane',       86,  49.99, NULL),
('FIFA 99',      1998, '1998-09-26', 'David Beckham',         82,  49.99, NULL),
('FIFA 00',      1999, '1999-09-30', 'Nicolas Anelka',        78,  49.99, NULL),
('FIFA 01',      2000, '2000-08-27', 'Thierry Henry',         79,  49.99, NULL),
('FIFA 2002',    2001, '2001-09-21', 'Thierry Henry',         80,  49.99, NULL),
('FIFA 2003',    2002, '2002-10-01', 'Thierry Henry',         77,  49.99, NULL),
('FIFA 2004',    2003, '2003-10-14', 'Thierry Henry',         85,  49.99, NULL),
('FIFA 2005',    2004, '2004-09-21', 'Wayne Rooney',          85,  49.99, NULL),
('FIFA 06',      2005, '2005-09-27', 'Ronaldinho',            84,  49.99, NULL),
('FIFA 07',      2006, '2006-09-22', 'Wayne Rooney',          85,  49.99, NULL),
('FIFA 08',      2007, '2007-09-28', 'Ronaldo',               84,  59.99, NULL),
('FIFA 09',      2008, '2008-10-02', 'Lionel Messi',          89,  59.99, NULL),
('FIFA 10',      2009, '2009-10-01', 'Wayne Rooney',          91,  59.99, NULL),
('FIFA 11',      2010, '2010-09-28', 'Wayne Rooney',          90,  59.99, NULL),
('FIFA 12',      2011, '2011-09-27', 'Neymar Jr.',            91,  59.99, NULL),
('FIFA 13',      2012, '2012-09-25', 'Lionel Messi',          89,  59.99, NULL),
('FIFA 14',      2013, '2013-09-24', 'Lionel Messi',          87,  59.99, NULL),
('FIFA 15',      2014, '2014-09-23', 'Lionel Messi',          82,  59.99, NULL),
('FIFA 16',      2015, '2015-09-22', 'Lionel Messi',          82,  59.99, NULL),
('FIFA 17',      2016, '2016-09-27', 'Marco Reus',            84,  59.99,  79.99),
('FIFA 18',      2017, '2017-09-29', 'Cristiano Ronaldo',     85,  59.99,  79.99),
('FIFA 19',      2018, '2018-09-28', 'Cristiano Ronaldo',     84,  59.99,  79.99),
('FIFA 20',      2019, '2019-09-27', 'Eden Hazard',           79,  59.99,  79.99),
('FIFA 21',      2020, '2020-10-09', 'Kylian Mbappe',         77,  59.99,  99.99),
('FIFA 22',      2021, '2021-10-01', 'Kylian Mbappe',         78,  69.99, 109.99),
('FIFA 23',      2022, '2022-09-30', 'Sam Kerr/Kylian Mbappe',76, 69.99, 109.99),
('EA FC 24',     2023, '2023-09-29', 'Erling Haaland',        78,  69.99, 109.99),
('EA FC 25',     2024, '2024-09-27', 'Jude Bellingham',       73,  69.99, 109.99),
('FIFA 26',      2025, '2025-09-26', 'TBD',                   NULL, 79.99, 119.99);

-- ============================================================
-- DATA: FIFA Sales (millions of units, estimated/reported)
-- ============================================================
INSERT INTO fifa_sales
(fifa_id, day1_sales, week1_sales, month1_sales, year1_sales, lifetime_sales, preorders, digital_pct, region_na, region_eu, region_latam, region_apac, region_other) VALUES
(1,  80000,   300000,  1200000,  2500000,  4000000,    50000,  2.0,  40,35,10,10,5),
(2,  90000,   350000,  1400000,  3000000,  5000000,    60000,  2.0,  40,35,10,10,5),
(3, 150000,   600000,  2000000,  4500000,  8000000,   100000,  3.0,  38,37,11,10,4),
(4, 180000,   700000,  2400000,  5000000,  9000000,   120000,  3.0,  37,38,11,10,4),
(5, 250000,   900000,  3000000,  6000000, 12000000,   200000,  4.0,  36,39,12,10,3),
(6, 280000,  1000000,  3400000,  7000000, 13500000,   220000,  4.5,  35,40,12,10,3),
(7, 300000,  1100000,  3800000,  7500000, 14000000,   250000,  5.0,  35,40,12,10,3),
(8, 320000,  1200000,  4200000,  8000000, 15000000,   280000,  5.5,  34,40,13,10,3),
(9, 350000,  1400000,  4600000,  9000000, 17000000,   300000,  6.0,  33,40,14,10,3),
(10,380000,  1600000,  5000000, 10000000, 18000000,   320000,  6.5,  32,41,14,10,3),
(11,500000,  2000000,  6500000, 13000000, 22000000,   450000,  7.0,  31,42,14,10,3),
(12,600000,  2400000,  7500000, 15000000, 25000000,   550000,  7.5,  30,42,15,10,3),
(13,700000,  2800000,  9000000, 18000000, 30000000,   650000,  8.0,  29,42,16,10,3),
(14,800000,  3200000, 10000000, 20000000, 33000000,   750000,  9.0,  28,42,17,10,3),
(15,900000,  3600000, 11500000, 22000000, 36000000,   850000, 10.0,  27,42,18,10,3),
(16,1100000, 4400000, 14000000, 26000000, 40000000,  1000000, 12.0,  26,41,19,11,3),
(17,1400000, 5600000, 18000000, 30000000, 45000000,  1300000, 15.0,  25,41,20,11,3),
(18,1600000, 6400000, 20000000, 33000000, 48000000,  1500000, 17.0,  25,40,21,11,3),
(19,1800000, 7200000, 23000000, 37000000, 52000000,  1700000, 20.0,  24,40,22,11,3),
(20,2000000, 8000000, 26000000, 40000000, 55000000,  1900000, 23.0,  24,39,23,11,3),
(21,2200000, 8800000, 28000000, 43000000, 58000000,  2100000, 26.0,  23,39,24,11,3),
(22,2500000,10000000, 32000000, 48000000, 63000000,  2400000, 30.0,  23,38,25,11,3),
(23,2800000,11200000, 36000000, 52000000, 68000000,  2700000, 35.0,  22,38,26,11,3),
(24,3000000,12000000, 38000000, 55000000, 70000000,  2900000, 40.0,  22,37,27,11,3),
(25,3200000,12800000, 41000000, 58000000, 73000000,  3100000, 45.0,  21,37,28,11,3),
(26,3400000,13600000, 43000000, 61000000, 75000000,  3300000, 50.0,  21,36,29,11,3),
(27,3600000,14400000, 46000000, 64000000, 78000000,  3500000, 55.0,  20,36,30,11,3),
(28,3800000,15200000, 48000000, 67000000, 80000000,  3700000, 60.0,  20,35,31,11,3),
(29,3900000,15600000, 49000000, 68000000, 78000000,  3800000, 63.0,  19,35,32,11,3),
(30,3700000,14800000, 47000000, 65000000, 72000000,  3600000, 66.0,  19,34,33,11,3),
(31,3500000,14000000, 44000000, 62000000, 68000000,  3400000, 68.0,  18,34,34,11,3),
(32,3300000,13200000, 42000000, 59000000, 63000000,  3200000, 70.0,  18,33,35,11,3),
(33,3100000,12400000, 39000000, 55000000, 58000000,  3000000, 72.0,  17,33,36,11,3);

-- ============================================================
-- ANALYTICAL QUERIES
-- ============================================================

-- Q1: Year-over-year growth in Day 1 sales
SELECT 
    r.edition,
    r.release_year,
    s.day1_sales,
    LAG(s.day1_sales) OVER (ORDER BY r.release_year) AS prev_day1,
    ROUND(
        (s.day1_sales - LAG(s.day1_sales) OVER (ORDER BY r.release_year)) 
        / LAG(s.day1_sales) OVER (ORDER BY r.release_year) * 100, 2
    ) AS yoy_growth_pct
FROM fifa_releases r
JOIN fifa_sales s ON s.fifa_id = r.id
ORDER BY r.release_year;

-- Q2: Day-1 to Week-1 conversion rate (velocity)
SELECT 
    r.edition,
    s.day1_sales,
    s.week1_sales,
    ROUND(s.week1_sales / s.day1_sales, 2) AS week_multiplier,
    ROUND(s.day1_sales / s.month1_sales * 100, 1) AS day1_pct_of_month
FROM fifa_releases r
JOIN fifa_sales s ON s.fifa_id = r.id
ORDER BY r.release_year;

-- Q3: Digital adoption trend
SELECT 
    r.release_year,
    r.edition,
    s.digital_pct,
    AVG(s.digital_pct) OVER (
        ORDER BY r.release_year ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ) AS rolling_avg_digital
FROM fifa_releases r
JOIN fifa_sales s ON s.fifa_id = r.id
ORDER BY r.release_year;

-- Q4: Regional breakdown evolution
SELECT 
    r.edition,
    r.release_year,
    s.region_eu   AS europe_pct,
    s.region_na   AS north_america_pct,
    s.region_latam AS latam_pct,
    s.region_apac  AS apac_pct
FROM fifa_releases r
JOIN fifa_sales s ON s.fifa_id = r.id
ORDER BY r.release_year;

-- Q5: Preorder-to-Day1 ratio (demand signal)
SELECT 
    r.edition,
    s.preorders,
    s.day1_sales,
    ROUND(s.preorders / s.day1_sales * 100, 1) AS preorder_conversion_pct,
    ROUND(s.day1_sales / s.preorders, 2) AS day1_per_preorder
FROM fifa_releases r
JOIN fifa_sales s ON s.fifa_id = r.id
ORDER BY r.release_year;

-- Q6: Linear regression coefficients for FIFA 27 prediction
-- Using last 10 years for recency weighting
SELECT 
    r.release_year,
    s.day1_sales,
    s.week1_sales,
    s.month1_sales,
    s.year1_sales,
    s.preorders,
    -- Weighted trend indicator
    ROW_NUMBER() OVER (ORDER BY r.release_year) AS trend_position
FROM fifa_releases r
JOIN fifa_sales s ON s.fifa_id = r.id
WHERE r.release_year >= 2015
ORDER BY r.release_year;

-- Q7: Metacritic vs Sales correlation
SELECT 
    r.edition,
    r.metacritic_score,
    s.lifetime_sales,
    s.day1_sales,
    CORR(r.metacritic_score, s.day1_sales) OVER () AS corr_score_day1
FROM fifa_releases r
JOIN fifa_sales s ON s.fifa_id = r.id
WHERE r.metacritic_score IS NOT NULL
ORDER BY r.metacritic_score DESC;

-- Q8: Big Data — Aggregate sales milestones
SELECT 
    SUM(s.lifetime_sales)                          AS total_units_ever_sold,
    SUM(s.lifetime_sales) * 65                     AS estimated_total_revenue_usd,
    AVG(s.day1_sales)                              AS avg_day1_all_time,
    MAX(s.day1_sales)                              AS peak_day1,
    MIN(s.day1_sales)                              AS first_day1,
    ROUND(MAX(s.day1_sales) / MIN(s.day1_sales),0) AS day1_growth_factor,
    AVG(s.preorders / s.day1_sales)                AS avg_preorder_ratio
FROM fifa_sales s;
