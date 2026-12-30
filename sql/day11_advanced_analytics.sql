
-- ============================================================
-- CHENNAI URBAN MOBILITY INTELLIGENCE SYSTEM
-- DAY 11: ADVANCED SQL ANALYTICS & BUSINESS INTELLIGENCE
-- ============================================================


-- 1. METRO MONTHLY PERFORMANCE WITH GROWTH
DROP VIEW IF EXISTS vw_metro_monthly_growth;

CREATE VIEW vw_metro_monthly_growth AS
WITH monthly AS (
    SELECT
        Month,
        CAST(strftime('%Y', Month) AS INTEGER) AS Year,
        CAST(strftime('%m', Month) AS INTEGER) AS Month_Number,
        "Total Passenger Flow" AS Passenger_Flow,
        "Closed Loop (Ridership)" AS Closed_Loop,
        "QR Tickets (Ridership)" AS QR_Tickets,
        "NCMC (Ridership)" AS NCMC
    FROM metro_ridership
),
growth AS (
    SELECT *,
        LAG(Passenger_Flow) OVER (ORDER BY Month)
            AS Previous_Month_Flow,
        AVG(Passenger_Flow) OVER (
            ORDER BY Month
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ) AS Three_Month_Rolling_Average
    FROM monthly
)
SELECT *,
    ROUND(
        100.0 * (Passenger_Flow - Previous_Month_Flow)
        / NULLIF(Previous_Month_Flow, 0), 2
    ) AS Monthly_Growth_Percent
FROM growth;


-- 2. METRO TICKET CHANNEL CONTRIBUTION
DROP VIEW IF EXISTS vw_metro_channel_contribution;

CREATE VIEW vw_metro_channel_contribution AS
WITH channel_totals AS (
    SELECT
        SUM("Closed Loop (Ridership)") AS Closed_Loop_Total,
        SUM("QR Tickets (Ridership)") AS QR_Total,
        SUM("NCMC (Ridership)") AS NCMC_Total
    FROM metro_ridership
),
channels AS (
    SELECT 'Closed Loop' AS Channel,
           Closed_Loop_Total AS Passengers
    FROM channel_totals

    UNION ALL

    SELECT 'QR Tickets', QR_Total FROM channel_totals

    UNION ALL

    SELECT 'NCMC', NCMC_Total FROM channel_totals
)
SELECT
    Channel,
    Passengers,
    ROUND(
        100.0 * Passengers / NULLIF(SUM(Passengers) OVER (), 0), 2
    ) AS Contribution_Percent
FROM channels;


-- 3. METRO YEARLY PERFORMANCE
DROP VIEW IF EXISTS vw_metro_yearly_performance;

CREATE VIEW vw_metro_yearly_performance AS
WITH yearly AS (
    SELECT
        CAST(strftime('%Y', Month) AS INTEGER) AS Year,
        COUNT(*) AS Recorded_Months,
        ROUND(AVG("Total Passenger Flow"), 0)
            AS Average_Monthly_Flow,
        SUM("Total Passenger Flow") AS Total_Passenger_Flow
    FROM metro_ridership
    GROUP BY strftime('%Y', Month)
),
comparison AS (
    SELECT *,
        LAG(Average_Monthly_Flow) OVER (ORDER BY Year)
            AS Previous_Year_Average
    FROM yearly
)
SELECT *,
    ROUND(
        100.0 * (Average_Monthly_Flow - Previous_Year_Average)
        / NULLIF(Previous_Year_Average, 0), 2
    ) AS Yearly_Growth_Percent
FROM comparison;


-- 4. MTC OPERATIONAL PERFORMANCE PIVOT
DROP VIEW IF EXISTS vw_mtc_operational_performance;

CREATE VIEW vw_mtc_operational_performance AS
SELECT
    Financial_Year,

    MAX(CASE WHEN Item = 'TOTAL FLEET'
        THEN Value END) AS Total_Fleet,

    MAX(CASE WHEN Item = 'PASSENGER/DAY (IN LAKHS)'
        THEN Value END) AS Passengers_Per_Day_Lakhs,

    MAX(CASE WHEN Item = '% OF FLEET UTILIZATION'
        THEN Value END) AS Fleet_Utilization_Percent,

    MAX(CASE WHEN Item = '% OF OCCUPANCY'
        THEN Value END) AS Occupancy_Percent,

    MAX(CASE WHEN Item = 'KM EFFICIENCY %'
        THEN Value END) AS KM_Efficiency_Percent,

    MAX(CASE WHEN Item = 'AVERAGE AGE OF BUS'
        THEN Value END) AS Average_Bus_Age,

    MAX(CASE WHEN Item = 'BREAKDOWNS'
        THEN Value END) AS Breakdowns,

    MAX(CASE WHEN Item = 'NEW BUSES PUT ON ROAD'
        THEN Value END) AS New_Buses

FROM mtc_performance
GROUP BY Financial_Year;


-- 5. MTC YEAR-OVER-YEAR FLEET AND DEMAND ANALYSIS
DROP VIEW IF EXISTS vw_mtc_yearly_comparison;

CREATE VIEW vw_mtc_yearly_comparison AS
WITH performance AS (
    SELECT
        Financial_Year,
        CAST(SUBSTR(Financial_Year, 1, 4) AS INTEGER)
            AS Start_Year,

        MAX(CASE WHEN Item = 'TOTAL FLEET'
            THEN Value END) AS Total_Fleet,

        MAX(CASE WHEN Item = 'PASSENGER/DAY (IN LAKHS)'
            THEN Value END) AS Passenger_Demand,

        MAX(CASE WHEN Item = '% OF FLEET UTILIZATION'
            THEN Value END) AS Fleet_Utilization,

        MAX(CASE WHEN Item = '% OF OCCUPANCY'
            THEN Value END) AS Occupancy

    FROM mtc_performance
    GROUP BY Financial_Year
),
comparison AS (
    SELECT *,
        LAG(Total_Fleet) OVER (ORDER BY Start_Year)
            AS Previous_Fleet,

        LAG(Passenger_Demand) OVER (ORDER BY Start_Year)
            AS Previous_Passenger_Demand

    FROM performance
)
SELECT *,
    ROUND(
        100.0 * (Total_Fleet - Previous_Fleet)
        / NULLIF(Previous_Fleet, 0), 2
    ) AS Fleet_Growth_Percent,

    ROUND(
        100.0 * (Passenger_Demand - Previous_Passenger_Demand)
        / NULLIF(Previous_Passenger_Demand, 0), 2
    ) AS Passenger_Demand_Growth_Percent

FROM comparison;


-- 6. ROAD SAFETY YEARLY TREND AND FATALITY RATE
DROP VIEW IF EXISTS vw_road_safety_trends;

CREATE VIEW vw_road_safety_trends AS
WITH yearly AS (
    SELECT
        Year,
        Total_Accidents,
        Fatal_Accidents,
        Fatal_Killed,
        Grievous_Injury_Accidents,
        Minor_Injury_Accidents,
        Non_Injury_Accidents,
        Total_Persons_Involved,

        LAG(Total_Accidents) OVER (ORDER BY Year)
            AS Previous_Year_Accidents

    FROM road_crashes
)
SELECT *,
    ROUND(
        100.0 * (Total_Accidents - Previous_Year_Accidents)
        / NULLIF(Previous_Year_Accidents, 0), 2
    ) AS Accident_Growth_Percent,

    ROUND(
        100.0 * Fatal_Accidents / NULLIF(Total_Accidents, 0), 2
    ) AS Fatal_Accident_Share_Percent,

    ROUND(
        100.0 * Fatal_Killed / NULLIF(Total_Accidents, 0), 2
    ) AS Fatalities_Per_100_Accidents

FROM yearly;


-- 7. ROAD SAFETY SEVERITY DISTRIBUTION
DROP VIEW IF EXISTS vw_road_safety_severity;

CREATE VIEW vw_road_safety_severity AS
WITH severity AS (
    SELECT
        'Fatal' AS Severity,
        SUM(Fatal_Accidents) AS Accident_Count
    FROM road_crashes

    UNION ALL

    SELECT
        'Grievous Injury',
        SUM(Grievous_Injury_Accidents)
    FROM road_crashes

    UNION ALL

    SELECT
        'Minor Injury',
        SUM(Minor_Injury_Accidents)
    FROM road_crashes

    UNION ALL

    SELECT
        'Non Injury',
        SUM(Non_Injury_Accidents)
    FROM road_crashes
)
SELECT
    Severity,
    Accident_Count,
    ROUND(
        100.0 * Accident_Count / NULLIF(SUM(Accident_Count) OVER (), 0), 2
    ) AS Severity_Share_Percent
FROM severity;


-- 8. ROAD SAFETY DATA QUALITY CHECK
DROP VIEW IF EXISTS vw_road_safety_data_quality;

CREATE VIEW vw_road_safety_data_quality AS
SELECT
    Year,

    Fatal_Accidents + Grievous_Injury_Accidents
        + Minor_Injury_Accidents + Non_Injury_Accidents
        AS Calculated_Accidents,

    Total_Accidents,

    Fatal_Killed + Grievous_Injury_Injured
        + Minor_Injury_Injured
        AS Calculated_Persons_Involved,

    Total_Persons_Involved,

    (Fatal_Accidents + Grievous_Injury_Accidents
        + Minor_Injury_Accidents + Non_Injury_Accidents)
        - Total_Accidents AS Accident_Difference,

    (Fatal_Killed + Grievous_Injury_Injured
        + Minor_Injury_Injured)
        - Total_Persons_Involved AS Persons_Difference

FROM road_crashes
WHERE
    (Fatal_Accidents + Grievous_Injury_Accidents
        + Minor_Injury_Accidents + Non_Injury_Accidents)
        != Total_Accidents

    OR

    (Fatal_Killed + Grievous_Injury_Injured
        + Minor_Injury_Injured)
        != Total_Persons_Involved;
