
-- CHENNAI URBAN MOBILITY INTELLIGENCE SYSTEM
-- DAY 4: SQL ANALYSIS

-- 1. Metro monthly ridership by year
SELECT
    strftime('%Y', Month) AS Year,
    ROUND(AVG("Total Passenger Flow"), 0) AS Average_Monthly_Ridership,
    SUM("Total Passenger Flow") AS Total_Ridership
FROM metro_ridership
GROUP BY strftime('%Y', Month)
ORDER BY Year;


-- 2. Top 10 months by metro ridership
SELECT
    Month,
    "Total Passenger Flow" AS Ridership
FROM metro_ridership
ORDER BY Ridership DESC
LIMIT 10;


-- 3. Metro ticket channel totals
SELECT
    SUM("Closed Loop (Ridership)") AS Closed_Loop_Total,
    SUM("QR Tickets (Ridership)") AS QR_Total,
    SUM("NCMC (Ridership)") AS NCMC_Total
FROM metro_ridership;


-- 4. MTC fleet growth
SELECT
    Financial_Year,
    Value AS Total_Fleet
FROM mtc_performance
WHERE Item = 'TOTAL FLEET'
ORDER BY Financial_Year;


-- 5. MTC passenger demand
SELECT
    Financial_Year,
    Value AS Passengers_Per_Day_Lakhs
FROM mtc_performance
WHERE Item = 'PASSENGER/DAY (IN LAKHS)'
ORDER BY Financial_Year;


-- 6. MTC fleet utilization
SELECT
    Financial_Year,
    Value AS Fleet_Utilization
FROM mtc_performance
WHERE Item = '% OF FLEET UTILIZATION'
ORDER BY Financial_Year;


-- 7. Road accident yearly trend
SELECT
    "Year",
    Total_Accidents,
    Fatal_Accidents,
    Fatal_Killed
FROM road_crashes
ORDER BY "Year";


-- 8. Top 5 years by total accidents
SELECT
    "Year",
    Total_Accidents
FROM road_crashes
ORDER BY Total_Accidents DESC
LIMIT 5;


-- 9. Road safety data validation
SELECT
    "Year",
    Total_Accidents,
    Fatal_Accidents,
    Grievous_Injury_Accidents,
    Minor_Injury_Accidents,
    Non_Injury_Accidents,
    Total_Persons_Involved,
    Fatal_Killed,
    Grievous_Injury_Injured,
    Minor_Injury_Injured
FROM road_crashes
WHERE
    Total_Accidents != (
        Fatal_Accidents +
        Grievous_Injury_Accidents +
        Minor_Injury_Accidents +
        Non_Injury_Accidents
    )
    OR Total_Persons_Involved != (
        Fatal_Killed +
        Grievous_Injury_Injured +
        Minor_Injury_Injured
    )
ORDER BY "Year";

