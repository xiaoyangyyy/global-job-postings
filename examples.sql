-- DuckDB. Run in the data root after "python download.py all".
-- 1. How many distinct postings from each of the 14 ATS platforms have usable dates?
SELECT ats14 AS platform,
       count(*) AS postings,
       count(posted_date) AS with_date,
       count(*) FILTER (WHERE posted_date_basis = 'reported') AS with_reported_date
FROM read_parquet('postings/ats/*/*.parquet')
GROUP BY ats14
ORDER BY postings DESC, platform;

-- 2. Count by country using only source-provided country fields.
-- Restrict to source-reported dates, keeping the year separate.
SELECT country_code, year(posted_date) AS posting_year, count(*) AS postings
FROM read_parquet('postings/**/*.parquet')
WHERE country_basis = 'source_fields'
  AND posted_date_basis = 'reported'
  AND posted_date >= DATE '2020-01-01'
GROUP BY country_code, posting_year
ORDER BY postings DESC, country_code, posting_year
LIMIT 20;

-- 3. Verify the number of observed days for 10 Greenhouse postings.
-- This example needs only "ats --source greenhouse" and "daily --source greenhouse".
WITH sample AS (
    SELECT job_key, company, title, ats_observed_days
    FROM read_parquet('postings/ats/greenhouse/*.parquet')
    WHERE ats_observed_days IS NOT NULL
    ORDER BY job_key
    LIMIT 10
)
SELECT s.job_key, s.company, s.title, s.ats_observed_days,
       count(DISTINCT d.observed_on) AS observed_days,
       min(d.observed_on) AS first_observed,
       max(d.observed_on) AS last_observed
FROM sample s
LEFT JOIN read_parquet('ats_daily/**/*.parquet') d ON d.job_key = s.job_key
GROUP BY s.job_key, s.company, s.title, s.ats_observed_days
ORDER BY s.job_key;

-- 4. Historical link evidence has its own key, independent of job_key.
SELECT pattern, count(*) AS links, min(first_observed) AS earliest, max(last_observed) AS latest
FROM read_parquet('archive_links/*.parquet')
GROUP BY pattern
ORDER BY links DESC, pattern
LIMIT 15;
