Select
    count(*) as total,
    sum(amount) as totalAmount,
    avg(amount) as average,
    min(amount) as minimum,
    max(amount) as maximum
from transactions;


select
    category,
    count(*) as total,
    sum(amount) as totalAmount,
    avg(amount) as average
from transactions
group by category
order by category;


select
    type,
    count(*) as total,
    sum(amount) as totalAmount,
    avg(amount) as average
from transactions
group by type
order by type;

Select 
    category,
    count(*) as total,
    sum(amount) as totalAmount
from transactions
where type = 'Expense'
group by category
order by totalAmount DESC;


select
    category,
    count(*) as total,
    avg(amount) as average
from transactions
where type = 'Expense'
group by category
order by average DESC;


select
    category,
    sum(amount) as totalAmount
from transactions
where type = 'Expense'
group by category
order by totalAmount DESC
fetch first 3 rows only;

select
    date, category,amount,type
from transactions
where type = 'Expense' AND amount > (
    select avg(amount)
    from transactions
    where type = 'Expense'
)
order by amount DESC;

SELECT
    EXTRACT(YEAR FROM date) AS year,
    EXTRACT(MONTH FROM date) AS month,
    COUNT(*) AS total_transactions,
    SUM(amount) AS total_expenses
FROM transactions
WHERE type = 'Expense'
GROUP BY
    EXTRACT(YEAR FROM date),
    EXTRACT(MONTH FROM date)
ORDER BY
    year ASC,
    month ASC;


select 
    extract(year from date) as year,
    extract(month from date) as month,
    count(*) as total,
    sum(amount) as totalAmount
from transactions
where type = 'Expense'
group by
    extract(year from date),
    extract(month from date)
order by year ASC, month ASC;


select category,
    max(amount) as maximum,
    count(*) as total
from transactions
where type = 'Expense'
group by category
order by maximum DESC;

select category,
    min(amount) as minimum,
    count(*) as total
from transactions
where type = 'Expense'
group by category
order by minimum ASC;

select
    count(anomaly_v1) as total
from transactions
where anomaly_v1 = -1;


SELECT COUNT(*) AS total
FROM transactions
WHERE anomaly_v2 = -1;


SELECT COUNT(*) AS total
FROM transactions
WHERE anomaly_v3 = -1;


select category,
    count(*) as total,
    sum(amount) as totalAmount
from transactions
where anomaly_v3 = -1 and type = 'Expense'
group by category
order by total DESC;


SELECT
    SUM(CASE WHEN anomaly_v1 = -1 THEN 1 ELSE 0 END) AS v1_anomalies,
    SUM(CASE WHEN anomaly_v2 = -1 THEN 1 ELSE 0 END) AS v2_anomalies,
    SUM(CASE WHEN anomaly_v3 = -1 THEN 1 ELSE 0 END) AS v3_anomalies
FROM transactions;


select 
    category,
    sum(amount) as total,
    round(
        sum(amount)*100.0/(
            select sum(amount)
            from transactions
            where type = 'Expense'
        ),2
    )as percentage
from transactions
where type = 'Expense'
group by category
order by percentage DESC;


select 
    date,category,amount,anomaly_status
from transactions
where type = 'Expense'
order by amount DESC
limit 3;


with category_spending as(
    select category,
        sum(amount) as total
    from transactions
    where type = 'Expense'
    group by category
)
select category,
    total
from category_spending
where total>150000
order by total DESC;

--monthly spending
with monthly_spending as(
    select sum(amount) as total_expense,
    extract(year from date) as year,
    extract(month from date) as month
    from transactions
    where type = 'Expense'
    group by
        extract(year from date),
        extract(month from date)
)
select year, month, total_expense
from monthly_spending
where total_expense > 20000
order by total_expense DESC;


--category spending 
with category_spending as(
    select category,
        sum(amount) as total_expense
    from transactions
    where type = 'Expense'
    group by category
)
select category,total_expense
from category_spending
where total_expense>150000
order by total_expense DESC;

--use multiple CTEs
--identify categories where spending is higher than the average category spending
with category_spending as(
    select category,
        sum(amount) as total_spending
    from transactions
    where type = 'Expense'
    group by category
), average_spending as(
    select avg(total_spending) as average
    from category_spending
)
select category,
    total_spending
from category_spending
where total_spending > (
    select average
    from average_spending
)
order by total_spending DESC;

with monthly_spending as(
    select sum(amount) as total_expense,
        extract(year from date) as year,
        extract(month from date) as month
    from transactions
    where type = 'Expense'
    group by
        extract(year from date),
        extract(month from date)
), average_monthly_spending as(
    select avg(total_expense) as average
    from monthly_spending
)
select year,month,total_expense
from monthly_spending
where total_expense>(
    select average
    from average_monthly_spending
)
order by total_expense DESC;


--window function
-- over()
SELECT
    transaction_id,
    date,
    category,
    amount,
    AVG(amount) OVER() AS overall_average
FROM transactions
WHERE type = 'Expense'
LIMIT 10;

--partition by
SELECT
    transaction_id,
    date,
    category,
    amount,
    AVG(amount) OVER(
        PARTITION BY category
    ) AS category_average
FROM transactions
WHERE type = 'Expense'
LIMIT 20;

--row_number() -> assigns a unique sequentioal number to each row
--rank transactions within each category
select
    transaction_id,
    category,
    amount,
    row_number() over(
        partition by category
        order by amount DESC
    )as row_num
from transactions
where type = 'Expense';

--find top 3 transactions in each category
with ranked_transactions as(
    select 
        transaction_id,date,category,amount,
        row_number() over(
            partition by category
            order by amount DESC
        ) as row_num
    from transactions
    where type = 'Expense'
)
select transaction_id,date,category,amount
from ranked_transactions
where row_num<=3
order by category, amount DESC;

with ranked_transactions as(
    select transaction_id, date, category, amount,
        row_number() over(
            partition by category
            order by amount DESC
        ) as row_num
    from transactions
    where type = 'Expense'
)
select transaction_id, date, category, amount, row_num
from ranked_transactions
where row_num<=5
order by category, amount DESC;


SELECT
    transaction_id,
    category,
    amount,
    ROW_NUMBER() OVER(ORDER BY amount DESC) AS row_num,
    RANK() OVER(ORDER BY amount DESC) AS rank_num,
    DENSE_RANK() OVER(ORDER BY amount DESC) AS dense_rank_num
FROM transactions
WHERE type = 'Expense';


select
    transaction_id,
    category,
    amount,
    row_number() over(
        partition by category
        order by amount DESC
    )as row_num,
    rank() over(
        partition by category
        order by amount DESC
    ) as rank_num,
    dense_rank() over(
        partition by category
        order by amount DESC
    )as dense_rank_num
from transactions
where type = 'Expense';


--running total -A running total calculates the cumulative sum as you move through rows.

SELECT
    date,
    transaction_id,
    amount,
    SUM(amount) OVER(
        ORDER BY date, transaction_id
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS running_total
FROM transactions
WHERE type = 'Expense'
ORDER BY date, transaction_id;

SELECT
    date,
    transaction_id,
    category,
    amount,
    SUM(amount) OVER(
        partition by category
        ORDER BY date, transaction_id
        ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
    ) AS running_total
FROM transactions
WHERE type = 'Expense'
ORDER BY category, date, transaction_id ;


--lag() - retrieve value from a previous row
--lead() - retrieve values from a following row

SELECT
    date,
    amount,
    LAG(amount) OVER(
        ORDER BY date
    ) AS previous_amount,
    LEAD(amount) OVER(
        ORDER BY date
    ) AS next_amount
FROM transactions
WHERE type = 'Expense'
ORDER BY date
LIMIT 10;


SELECT
    transaction_id,
    date,
    category,
    amount,
    LAG(amount) OVER(
        ORDER BY date, transaction_id
    ) AS previous_amount,
    amount - LAG(amount) over(
        order by date, transaction_id
    ) As amount_difference
FROM transactions
WHERE type = 'Expense'
ORDER BY date, transaction_id;


--compare transactios within the same category
select 
    transaction_id, date, category, amount,
    Lag(amount) over(
        partition by category
        order by date, transaction_id
    ) as previous_amount,
    amount - Lag(amount) over(
        partition by category
        order by date, transaction_id
    ) as amount_difference
from transactions
where type = 'Expense'
order by category, date, transaction_id

--calculate the percentage difference between the current transaction and the previous transaction within the same category
WITH transaction_comparison AS (
    SELECT
        transaction_id,
        date,
        category,
        amount,
        LAG(amount) OVER(
            PARTITION BY category
            ORDER BY date, transaction_id
        ) AS previous_amount
    FROM transactions
    WHERE type = 'Expense'
)
SELECT
    transaction_id,
    date,
    category,
    amount,
    previous_amount,
    ROUND(
        (
            (amount - previous_amount)
            / NULLIF(previous_amount, 0)
        ) * 100,
        2
    ) AS percentage_change
FROM transaction_comparison
ORDER BY category, date, transaction_id;


--month over month analysis - compare monthly values
WITH monthly_spending AS (
    SELECT
        DATE_TRUNC('month', date)::DATE AS month,
        COUNT(*) AS transaction_count,
        SUM(amount) AS total_expense
    FROM transactions
    WHERE type = 'Expense'
    GROUP BY DATE_TRUNC('month', date)
),
monthly_comparison AS (
    SELECT
        month,
        total_expense,
        LAG(total_expense) OVER(
            ORDER BY month
        ) AS previous_month_expense
    FROM monthly_spending
)
SELECT
    month,
    total_expense,
    previous_month_expense,
    total_expense - previous_month_expense AS difference,
    ROUND(
        (
            (total_expense - previous_month_expense)
            / NULLIF(previous_month_expense, 0)
        ) * 100,
        2
    ) AS percentage_change
FROM monthly_comparison
ORDER BY month;


--display months where expenses increased by more than 10%
WITH monthly_spending AS (
    SELECT
        DATE_TRUNC('month', date)::DATE AS month,
        SUM(amount) AS total_expense
    FROM transactions
    WHERE type = 'Expense'
    GROUP BY DATE_TRUNC('month', date)
),
monthly_comparison AS (
    SELECT
        month,
        total_expense,
        LAG(total_expense) OVER(
            ORDER BY month
        ) AS previous_month_expense
    FROM monthly_spending
),
monthly_changes AS (
    SELECT
        month,
        total_expense,
        previous_month_expense,
        ROUND(
            (
                (total_expense - previous_month_expense)
                / NULLIF(previous_month_expense, 0)
            ) * 100,
            2
        ) AS percentage_change
    FROM monthly_comparison
)
SELECT *
FROM monthly_changes
WHERE percentage_change > 10
ORDER BY percentage_change DESC;

-- display months where expenses decreased compared with the previous available month
WITH monthly_spending AS (
    SELECT
        DATE_TRUNC('month', date)::DATE AS month,
        SUM(amount) AS total_expense
    FROM transactions
    WHERE type = 'Expense'
    GROUP BY DATE_TRUNC('month', date)
),
monthly_comparison AS (
    SELECT
        month,
        total_expense,
        LAG(total_expense) OVER(
            ORDER BY month
        ) AS previous_month_expense
    FROM monthly_spending
)
SELECT
    month,
    total_expense,
    previous_month_expense,
    total_expense - previous_month_expense AS difference
FROM monthly_comparison
WHERE total_expense < previous_month_expense
ORDER BY month;

